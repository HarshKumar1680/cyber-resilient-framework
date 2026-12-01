"""
imu_sensor.py
-------------
Responsible for attaching an IMU (Inertial Measurement Unit) to the vehicle.
The IMU acts as the "Anchor of Trust" in the framework because it is purely internal
and extremely difficult to spoof remotely.
"""

import threading
import datetime
from dataclasses import dataclass
from typing import Callable, Optional

import carla
import config

@dataclass
class IMUReading:
    timestamp_s:    float
    accelerometer:  tuple # (x, y, z) in m/s^2
    gyroscope:      tuple # (x, y, z) in rad/s
    compass:        float # orientation in radians

class IMUSensor:
    def __init__(self, world: carla.World, vehicle: carla.Actor) -> None:
        self._world = world
        self._vehicle = vehicle
        self._sensor = None
        self._latest_reading = None
        self._lock = threading.Lock()
        self._on_reading = None

    def start(self, on_reading: Optional[Callable[[IMUReading], None]] = None) -> None:
        self._on_reading = on_reading

        bp_library = self._world.get_blueprint_library()
        imu_bp = bp_library.find("sensor.other.imu")

        if imu_bp is None:
            raise RuntimeError("IMU blueprint not found.")

        imu_bp.set_attribute("sensor_tick", str(config.IMU_SENSOR_TICK))

        # Attach at vehicle center
        sensor_transform = carla.Transform(carla.Location(x=0, y=0, z=0))

        self._sensor = self._world.spawn_actor(
            imu_bp,
            sensor_transform,
            attach_to=self._vehicle,
            attachment_type=carla.AttachmentType.Rigid,
        )

        self._sensor.listen(self._on_imu_event)
        print(f"[IMUSensor] Started listening. Actor ID: {self._sensor.id}")

    def destroy(self) -> None:
        if self._sensor is not None and self._sensor.is_alive:
            self._sensor.stop()
            self._sensor.destroy()
            self._sensor = None
            print("[IMUSensor] Destroyed.")

    @property
    def latest_reading(self) -> Optional[IMUReading]:
        with self._lock:
            return self._latest_reading

    def _on_imu_event(self, measurement: carla.IMUMeasurement) -> None:
        reading = IMUReading(
            timestamp_s=measurement.timestamp,
            accelerometer=(measurement.accelerometer.x, measurement.accelerometer.y, measurement.accelerometer.z),
            gyroscope=(measurement.gyroscope.x, measurement.gyroscope.y, measurement.gyroscope.z),
            compass=measurement.compass,
        )

        with self._lock:
            self._latest_reading = reading

        if self._on_reading is not None:
            self._on_reading(reading)
