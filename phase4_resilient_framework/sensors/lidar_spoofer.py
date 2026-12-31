"""
lidar_spoofer.py
----------------
LIDAR spoofing logic. Zero CARLA dependency for the core logic, though it
processes CARLA LidarMeasurement data.

Three attack modes (controlled by config.LIDAR_SPOOF_MODE):
  "shift" - Translates the entire point cloud by a fixed offset.
  "ghost" - Adds fake points in front of the vehicle.
  "blind" - Removes a random share of the points.
"""

from dataclasses import dataclass

import numpy as np

import config
from sensors.lidar_sensor import LIDARReading

@dataclass
class SpoofedLIDARReading:
    original:        LIDARReading
    original_points: int
    spoofed_points:  int         # number of points after the attack
    points:          np.ndarray  # the points that consumers receive
    spoofing_active: bool
    mode:            str

class LIDARSpoofer:
    def __init__(self) -> None:
        pass

    def reset(self) -> None:
        pass

    def process(self, reading: LIDARReading) -> SpoofedLIDARReading:
        if not config.ENABLE_LIDAR_SPOOFING:
            return SpoofedLIDARReading(
                original        = reading,
                original_points = reading.point_count,
                spoofed_points  = reading.point_count,
                points          = reading.points,
                spoofing_active = False,
                mode            = "none",
            )

        mode = config.LIDAR_SPOOF_MODE.lower().strip()

        if mode == "shift":
            return self._apply_shift(reading)
        elif mode == "ghost":
            return self._apply_ghost(reading)
        elif mode == "blind":
            return self._apply_blind(reading)
        else:
            return self._apply_shift(reading)

    @staticmethod
    def _result(reading: LIDARReading, points: np.ndarray, mode: str) -> SpoofedLIDARReading:
        return SpoofedLIDARReading(
            original        = reading,
            original_points = reading.point_count,
            spoofed_points  = len(points),
            points          = points,
            spoofing_active = True,
            mode            = mode,
        )

    def _apply_shift(self, reading: LIDARReading) -> SpoofedLIDARReading:
        # Move every point by the same amount.
        scale = config.LIDAR_SPOOF_INTENSITY / 50.0
        offset = np.array([config.LIDAR_SHIFT_X, config.LIDAR_SHIFT_Y, 0.0], dtype=np.float32) * scale
        return self._result(reading, reading.points + offset, "shift")

    def _apply_ghost(self, reading: LIDARReading) -> SpoofedLIDARReading:
        # Add a car-sized cluster of fake points in front of the vehicle.
        count = int(500 * config.LIDAR_SPOOF_INTENSITY / 50.0)
        ground = -config.LIDAR_TRANSFORM_Z
        low  = [config.LIDAR_GHOST_DISTANCE,       -1.0, ground + 0.3]
        high = [config.LIDAR_GHOST_DISTANCE + 1.0,  1.0, ground + 1.6]
        ghost = np.random.uniform(low, high, (count, 3)).astype(np.float32)
        return self._result(reading, np.concatenate([reading.points, ghost]), "ghost")

    def _apply_blind(self, reading: LIDARReading) -> SpoofedLIDARReading:
        # Remove points at random. Intensity 100 = 99% blind.
        keep = max(0.01, 1.0 - config.LIDAR_SPOOF_INTENSITY / 100.0)
        return self._result(reading, reading.points[np.random.random(len(reading.points)) < keep], "blind")
