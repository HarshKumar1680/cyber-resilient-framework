"""
resilience_engine.py
--------------------
The core of Phase 4. Decides from sensor data alone whether GPS, LiDAR or the
camera is being spoofed.

The engine never reads the spoofers' `spoofing_active` or `mode` fields. Those
are the ground truth of the experiment, and a real car would not have them.

Each sensor is checked against something an outside attacker cannot change:

  GPS     Movement between fixes against dead reckoning from the car's own
          speed and the IMU compass heading.
  LiDAR   - Ghost obstacle: LiDAR sees an obstacle ahead that radar does not.
          - Shift: points at angles the sensor's beams cannot reach.
          - Blinding: a sudden loss of points.
  Camera  - Blinding: a large fully white area.
          - Noise: strong differences between neighbouring pixels.
          - Freeze: identical new frames while the car is moving.

Known limits: a GPS drift slower than about 1.5 m per second, a LiDAR ghost
beside the car's path, and an attack that also fools the radar are not detected.
"""

import math
from collections import deque
from statistics import median
from typing import Optional, Tuple

import numpy as np

import config

_METERS_PER_DEGREE = 111_320.0


class _Alarm:
    """Turns on after `trip` bad readings in a row and off after `clear` good ones."""

    def __init__(self, trip: int, clear: int) -> None:
        self._trip, self._clear = trip, clear
        self._bad = self._good = 0
        self.reason: Optional[str] = None

    def update(self, reason: Optional[str]) -> None:
        if reason:
            self._bad, self._good = self._bad + 1, 0
            if self._bad >= self._trip:
                self.reason = reason
        else:
            self._bad, self._good = 0, self._good + 1
            if self._good >= self._clear:
                self.reason = None


class GPSCheck:
    def __init__(self) -> None:
        self.alarm = _Alarm(trip=3, clear=20)
        self._origin: Optional[Tuple[float, float]] = None
        self._restart()

    def _restart(self) -> None:
        self._time: Optional[float] = None
        self._position = np.zeros(2)   # best estimate, (north, east) in metres
        self._travelled = np.zeros(2)  # total movement by dead reckoning
        self._trusted_time = 0.0
        self._window: deque = deque()  # (time, fix, travelled) of the last second

    def update(self, lat: float, lon: float, time_s: float, speed_mps: float, compass_rad: float) -> None:
        if self._origin is None:
            self._origin = (lat, lon)
        heading = np.array([math.cos(compass_rad), math.sin(compass_rad)])
        fix = np.array([
            (lat - self._origin[0]) * _METERS_PER_DEGREE,
            (lon - self._origin[1]) * _METERS_PER_DEGREE * math.cos(math.radians(self._origin[0])),
        ]) - config.GNSS_TRANSFORM_X * heading  # antenna position -> vehicle centre

        if self._time is None:
            self._time = self._trusted_time = time_s
            self._position = fix
            self._window.append((time_s, fix, self._travelled.copy()))
            return
        dt = time_s - self._time
        if dt <= 0:
            return  # the same reading again
        self._time = time_s

        step = speed_mps * dt * heading
        self._position = self._position + step
        self._travelled = self._travelled + step
        self._window.append((time_s, fix, self._travelled.copy()))
        while time_s - self._window[0][0] > 1.0:
            self._window.popleft()

        _, old_fix, old_travelled = self._window[0]
        movement_error = np.linalg.norm((fix - old_fix) - (self._travelled - old_travelled))
        # Dead reckoning slowly drifts, so allow more error the longer GPS is ignored.
        allowed = min(config.GPS_MAX_ERROR_M + 0.2 * (time_s - self._trusted_time), 8.0)
        position_error = np.linalg.norm(fix - self._position)

        bad = movement_error > config.GPS_MAX_ERROR_M or position_error > allowed
        self.alarm.update("POSITION DOES NOT MATCH MOTION" if bad else None)
        if not bad and not self.alarm.reason:
            self._position = fix
            self._trusted_time = time_s


class LidarCheck:
    def __init__(self) -> None:
        self.alarm = _Alarm(trip=4, clear=20)
        self._time: Optional[float] = None
        self._counts: deque = deque(maxlen=40)

    def update(self, points: np.ndarray, time_s: float, radar) -> None:
        if self._time is not None and time_s <= self._time:
            return
        self._time = time_s
        reason = self._find_problem(points, radar)
        self.alarm.update(reason)
        if not reason and not self.alarm.reason:
            self._counts.append(len(points))

    def _find_problem(self, points: np.ndarray, radar) -> Optional[str]:
        if len(self._counts) >= 10 and len(points) < config.LIDAR_MIN_POINT_RATIO * median(self._counts):
            return "POINTS MISSING"
        if len(points) == 0:
            return None
        x, y, z = points[:, 0], points[:, 1], points[:, 2]

        elevation = np.degrees(np.arctan2(z, np.hypot(x, y)))
        margin = 1.5
        impossible = (elevation < config.LIDAR_LOWER_FOV - margin) | (elevation > config.LIDAR_UPPER_FOV + margin)
        if impossible.mean() > config.LIDAR_MAX_IMPOSSIBLE_RATIO:
            return "IMPOSSIBLE BEAM ANGLES"

        if radar is not None:
            height = z + config.LIDAR_TRANSFORM_Z
            ahead = x[(x > 3.5) & (x < 20.0) & (np.abs(y) < 0.8) & (height > 0.4) & (height < 1.3)]
            if len(ahead) >= 5:
                lidar_distance = np.percentile(ahead, 10) - config.RADAR_TRANSFORM_X
                radar_distance = radar.closest_distance_m
                if radar_distance is None or radar_distance > lidar_distance + config.GHOST_MIN_GAP_M:
                    return "OBSTACLE NOT SEEN BY RADAR"
        return None


class CameraCheck:
    def __init__(self) -> None:
        self.alarm = _Alarm(trip=3, clear=20)
        self._frame: Optional[int] = None
        self._previous: Optional[np.ndarray] = None

    def update(self, image: np.ndarray, frame: int, speed_mps: float) -> None:
        if frame == self._frame:
            return
        self._frame = frame
        rows = image[::4]
        small = rows[:, ::4].copy()
        # A moving camera changes far more than 0.1% of the pixels between frames
        same_as_before = self._previous is not None and (small != self._previous).any(axis=2).mean() < 0.001
        self._previous = small

        green = rows[:, :, 1].astype(np.int16)
        reason = None
        if (small.min(axis=2) >= 250).mean() > config.CAMERA_MAX_WHITE_RATIO:
            reason = "BLINDED"
        elif np.median(np.abs(np.diff(green, axis=1))) > config.CAMERA_MAX_PIXEL_NOISE:
            reason = "NOISE"
        elif same_as_before and speed_mps > 1.0:
            reason = "FROZEN IMAGE"
        # A stopped car cannot show whether a frozen image has recovered.
        elif same_as_before and self.alarm.reason:
            return
        self.alarm.update(reason)


class ResilienceEngine:
    def __init__(self) -> None:
        self.anomaly_status = "SAFE"
        self.active_override = False
        self._gps, self._lidar, self._camera = GPSCheck(), LidarCheck(), CameraCheck()

    @property
    def detected(self) -> dict:
        """Why each sensor is distrusted, or None if it is trusted."""
        return {
            "gps": self._gps.alarm.reason,
            "lidar": self._lidar.alarm.reason,
            "camera": self._camera.alarm.reason,
        }

    def process_fusion(self, gps_reading, lidar_reading, camera_reading, imu_reading,
                       radar_reading, speed_mps: float) -> Tuple[bool, str]:
        """
        Check the external sensors and choose the response.

        Args:
            radar_reading: latest RadarReading, or None if radar has not reported yet.
            speed_mps:     forward speed from the car's own speedometer.

        Returns:
            (pull_over, message)
        """
        self.anomaly_status = "SAFE"
        self.active_override = False
        if not lidar_reading or not camera_reading or not gps_reading or not imu_reading:
            return False, "AWAITING DATA"

        self._gps.update(gps_reading.spoofed_lat, gps_reading.spoofed_lon,
                         gps_reading.original.timestamp_s, speed_mps, imu_reading.compass)
        self._lidar.update(lidar_reading.points, lidar_reading.original.timestamp_s, radar_reading)
        self._camera.update(camera_reading.spoofed_image, camera_reading.original.frame_number, speed_mps)

        distrusted = [(name.upper(), reason) for name, reason in self.detected.items() if reason]
        if not distrusted:
            return False, "SAFE"
        if len(distrusted) == 1:
            name, reason = distrusted[0]
            others = "+".join(s for s in ("GPS", "LIDAR", "CAMERA") if s != name)
            self.anomaly_status = f"{name} ANOMALY ({reason})"
            return False, f"{name} IGNORED - TRUSTING IMU+{others}"

        # Two or three sensors are compromised: situational awareness is lost, so the
        # main loop starts the Minimum Risk Maneuver (lane change + safe stop).
        self.anomaly_status = "CRITICAL MULTI-SENSOR FAILURE"
        self.active_override = True
        return True, "FAIL-OPERATIONAL: PULLING OVER SAFELY"
