"""
radar_sensor.py
---------------
Front bumper radar sensor. Un-spoofable in our threat model.
Measures distance and relative velocity of objects directly in front.
"""

import threading
import math
from dataclasses import dataclass
from typing import Callable, Optional

import carla

import config

@dataclass
class RadarReading:
    timestamp_s: float
    closest_distance_m: Optional[float]
    relative_velocity_mps: Optional[float]

class RadarSensor:
    def __init__(self, world: carla.World, vehicle: carla.Actor) -> None:
        self._world = world
        self._vehicle = vehicle
        self._sensor = None
        self._latest_reading = None
        self._lock = threading.Lock()
        self._on_reading = None

    def start(self, on_reading: Optional[Callable[[RadarReading], None]] = None) -> None:
        self._on_reading = on_reading

        bp_library = self._world.get_blueprint_library()
        radar_bp = bp_library.find("sensor.other.radar")

        if radar_bp is None:
            raise RuntimeError("Radar blueprint not found.")

        radar_bp.set_attribute("horizontal_fov", "30") # Narrow FOV for front bumper
        radar_bp.set_attribute("vertical_fov", "10")
        radar_bp.set_attribute("range", "100") # 100 meters
        radar_bp.set_attribute("sensor_tick", "0.1") # 10 Hz

        # Attach to front bumper
        sensor_transform = carla.Transform(carla.Location(x=config.RADAR_TRANSFORM_X, y=0, z=config.RADAR_TRANSFORM_Z))

        self._sensor = self._world.spawn_actor(
            radar_bp,
            sensor_transform,
            attach_to=self._vehicle,
            attachment_type=carla.AttachmentType.Rigid,
        )

        self._sensor.listen(self._on_radar_event)
        print(f"[RadarSensor] Started listening. Actor ID: {self._sensor.id}")

    def destroy(self) -> None:
        if self._sensor is not None and self._sensor.is_alive:
            self._sensor.stop()
            self._sensor.destroy()
            self._sensor = None
            print("[RadarSensor] Destroyed.")

    @property
    def latest_reading(self) -> Optional[RadarReading]:
        with self._lock:
            return self._latest_reading

    def _on_radar_event(self, measurement: carla.RadarMeasurement) -> None:
        min_dist = None
        rel_vel = None
        
        # Keep objects straight ahead (azimuth near 0) and drop echoes from the road surface
        valid_detections = [
            d for d in measurement 
            if abs(d.azimuth) < 0.1 and d.depth > 1.0 # Ignore own hood
            and config.RADAR_TRANSFORM_Z + d.depth * math.sin(d.altitude) > 0.25
        ]
        
        if valid_detections:
            closest = min(valid_detections, key=lambda d: d.depth)
            min_dist = closest.depth
            rel_vel = closest.velocity

        reading = RadarReading(
            timestamp_s=measurement.timestamp,
            closest_distance_m=min_dist,
            relative_velocity_mps=rel_vel,
        )

        with self._lock:
            self._latest_reading = reading

        if self._on_reading is not None:
            self._on_reading(reading)
