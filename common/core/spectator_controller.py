"""
spectator_controller.py
-----------------------
Moves the CARLA spectator camera to follow the ego vehicle every tick.

Kept as a separate class so main.py stays clean and this can be
disabled via config.ENABLE_SPECTATOR_FOLLOW without any other changes.

Camera position:
    - SPECTATOR_DISTANCE metres behind the vehicle (along its forward axis)
    - SPECTATOR_HEIGHT metres above the vehicle
    - Pitch angle is computed from those two distances so it always looks
      directly at the vehicle, regardless of height/distance settings.
"""

import math
from typing import Optional

import carla

import config

class SpectatorController:

    def __init__(self, world: carla.World) -> None:
        self._spectator: carla.Actor = world.get_spectator()

    def update(self, vehicle: carla.Actor) -> None:
        """
        Call once per simulation tick to keep the camera behind the vehicle.

        Uses the vehicle's current yaw to compute a position directly
        behind it, then elevates by SPECTATOR_HEIGHT.
        """
        if not config.ENABLE_SPECTATOR_FOLLOW:
            return

        transform = vehicle.get_transform()
        loc       = transform.location
        yaw_rad   = math.radians(transform.rotation.yaw)

        # Unit vector pointing backward (opposite of forward direction).
        # forward = (cos(yaw), sin(yaw))  =>  backward = (-cos, -sin)
        back_x = -math.cos(yaw_rad) * config.SPECTATOR_DISTANCE
        back_y = -math.sin(yaw_rad) * config.SPECTATOR_DISTANCE

        cam_location = carla.Location(
            x = loc.x + back_x,
            y = loc.y + back_y,
            z = loc.z + config.SPECTATOR_HEIGHT,
        )

        # Pitch: angle to look down at vehicle from camera position.
        # pitch = -arctan(height / distance) in degrees.
        pitch = -math.degrees(
            math.atan2(config.SPECTATOR_HEIGHT, config.SPECTATOR_DISTANCE)
        )

        cam_rotation = carla.Rotation(
            pitch = pitch,
            yaw   = transform.rotation.yaw,   # same yaw as vehicle
            roll  = 0.0,
        )

        self._spectator.set_transform(
            carla.Transform(cam_location, cam_rotation)
        )
