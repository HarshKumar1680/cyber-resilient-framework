"""
lidar_sensor.py
---------------
Responsible for attaching a LIDAR sensor to the ego vehicle and making
its point cloud data available.
"""

import threading
import datetime
from dataclasses import dataclass
from typing import Callable, Optional

import carla
import numpy as np

import config

@dataclass
class LIDARReading:
    """
    Immutable snapshot of a single LIDAR measurement.
    """
    timestamp_s:    float
    wall_clock_utc: datetime.datetime
    raw_data:       carla.LidarMeasurement
    point_count:    int
    points:         np.ndarray  # (N, 3): x forward, y right, z up, from the sensor

    def __str__(self) -> str:
        return (
            f"[t={self.timestamp_s:10.3f}s | UTC={self.wall_clock_utc.strftime('%H:%M:%S.%f')[:-3]}] "
            f"Points: {self.point_count}"
        )

class LIDARSensor:
    def __init__(self, world: carla.World, vehicle: carla.Actor) -> None:
        self._world: carla.World   = world
        self._vehicle: carla.Actor = vehicle
        self._sensor: carla.Actor | None = None
        self._latest_reading: Optional[LIDARReading] = None
        self._lock: threading.Lock = threading.Lock()
        self._on_reading: Optional[Callable[[LIDARReading], None]] = None

    def start(self, on_reading: Optional[Callable[[LIDARReading], None]] = None) -> None:
        self._on_reading = on_reading
        bp_library = self._world.get_blueprint_library()
        lidar_bp = bp_library.find("sensor.lidar.ray_cast")

        if lidar_bp is None:
            raise RuntimeError("[LIDARSensor] 'sensor.lidar.ray_cast' blueprint not found.")

        lidar_bp.set_attribute("sensor_tick", str(config.LIDAR_SENSOR_TICK))
        lidar_bp.set_attribute("channels", str(config.LIDAR_CHANNELS))
        lidar_bp.set_attribute("range", str(config.LIDAR_RANGE))
        lidar_bp.set_attribute("points_per_second", str(config.LIDAR_POINTS_PER_SECOND))
        lidar_bp.set_attribute("rotation_frequency", str(config.LIDAR_ROTATION_FREQUENCY))
        lidar_bp.set_attribute("upper_fov", str(config.LIDAR_UPPER_FOV))
        lidar_bp.set_attribute("lower_fov", str(config.LIDAR_LOWER_FOV))

        print(f"[LIDARSensor] Blueprint configured.")

        sensor_transform = carla.Transform(
            carla.Location(
                x=config.LIDAR_TRANSFORM_X,
                y=config.LIDAR_TRANSFORM_Y,
                z=config.LIDAR_TRANSFORM_Z,
            )
        )

        self._sensor = self._world.spawn_actor(
            lidar_bp,
            sensor_transform,
            attach_to=self._vehicle,
            attachment_type=carla.AttachmentType.Rigid,
        )

        print(f"[LIDARSensor] Sensor spawned. Actor ID: {self._sensor.id}")
        self._sensor.listen(self._on_lidar_event)
        print("[LIDARSensor] Listening for LIDAR data ...")

    def destroy(self) -> None:
        if self._sensor is not None and self._sensor.is_alive:
            print(f"[LIDARSensor] Stopping sensor (ID: {self._sensor.id}) ...")
            self._sensor.stop()
            self._sensor.destroy()
            self._sensor = None
            print("[LIDARSensor] Sensor destroyed.")
        else:
            print("[LIDARSensor] No active sensor to destroy.")

    @property
    def latest_reading(self) -> Optional[LIDARReading]:
        with self._lock:
            return self._latest_reading

    def _on_lidar_event(self, measurement: carla.LidarMeasurement) -> None:
        # In CARLA, LidarMeasurement acts like an array of points.
        # len(measurement) gives the number of points in this packet.
        reading = LIDARReading(
            timestamp_s=measurement.timestamp,
            wall_clock_utc=datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None),
            raw_data=measurement,
            point_count=len(measurement),
            points=np.frombuffer(measurement.raw_data, dtype=np.float32).reshape(-1, 4)[:, :3].copy(),
        )

        with self._lock:
            self._latest_reading = reading

        if self._on_reading is not None:
            self._on_reading(reading)
