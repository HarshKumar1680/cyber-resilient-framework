"""
obstacle_sensor.py
------------------
Front bumper ultrasonic sensor. Un-spoofable in our threat model.
Triggers a warning if an object gets within 5 meters.
"""

import threading
from dataclasses import dataclass
from typing import Callable, Optional

import carla

@dataclass
class ObstacleReading:
    timestamp_s: float
    distance_m: float
    actor_id: int

class ObstacleSensor:
    def __init__(self, world: carla.World, vehicle: carla.Actor) -> None:
        self._world = world
        self._vehicle = vehicle
        self._sensor = None
        self._latest_reading = None
        self._lock = threading.Lock()
        self._on_reading = None

    def start(self, on_reading: Optional[Callable[[ObstacleReading], None]] = None) -> None:
        self._on_reading = on_reading

        bp_library = self._world.get_blueprint_library()
        obs_bp = bp_library.find("sensor.other.obstacle")

        if obs_bp is None:
            raise RuntimeError("Obstacle sensor blueprint not found.")

        obs_bp.set_attribute("distance", "5") # 5 meters range
        obs_bp.set_attribute("hit_radius", "1.0") # 1 meter wide detection
        obs_bp.set_attribute("only_dynamics", "True") # Only alert on dynamic objects like cars/pedestrams
        obs_bp.set_attribute("sensor_tick", "0.1")

        # Attach to front bumper
        sensor_transform = carla.Transform(carla.Location(x=2.5, y=0, z=0.5))

        self._sensor = self._world.spawn_actor(
            obs_bp,
            sensor_transform,
            attach_to=self._vehicle,
            attachment_type=carla.AttachmentType.Rigid,
        )

        self._sensor.listen(self._on_obstacle_event)
        print(f"[ObstacleSensor] Started listening. Actor ID: {self._sensor.id}")

    def destroy(self) -> None:
        if self._sensor is not None and self._sensor.is_alive:
            self._sensor.stop()
            self._sensor.destroy()
            self._sensor = None
            print("[ObstacleSensor] Destroyed.")

    @property
    def latest_reading(self) -> Optional[ObstacleReading]:
        with self._lock:
            # We want to automatically clear the reading if nothing is detected
            return self._latest_reading

    def _on_obstacle_event(self, measurement: carla.ObstacleDetectionEvent) -> None:
        reading = ObstacleReading(
            timestamp_s=measurement.timestamp,
            distance_m=measurement.distance,
            actor_id=measurement.other_actor.id if measurement.other_actor else -1
        )

        with self._lock:
            self._latest_reading = reading

        if self._on_reading is not None:
            self._on_reading(reading)
            
    def clear_reading(self):
        # Called from main loop every tick to reset if no event fired
        with self._lock:
            self._latest_reading = None
