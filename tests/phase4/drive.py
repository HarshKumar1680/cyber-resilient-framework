"""A small synthetic drive, so the detection can be tested without a CARLA server."""
import math
import sys
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import numpy as np

try:
    import carla  # noqa: F401
except ImportError:
    sys.modules["carla"] = MagicMock()  # only needed for type names

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "phase4_resilient_framework"))

import config  # noqa: E402
from resilience_engine import ResilienceEngine  # noqa: E402
from sensors.camera_spoofer import CameraSpoofer  # noqa: E402
from sensors.gps_spoofer import GPSSpoofer  # noqa: E402
from sensors.lidar_spoofer import LIDARSpoofer  # noqa: E402

DT = 0.05
_AZ, _EL = np.meshgrid(np.radians(np.arange(0, 360, 2.3)),
                       np.radians(np.linspace(config.LIDAR_LOWER_FOV, config.LIDAR_UPPER_FOV, 32)))
RAYS = np.stack([np.cos(_EL) * np.cos(_AZ), np.cos(_EL) * np.sin(_AZ), np.sin(_EL)], axis=-1).reshape(-1, 3)


@lru_cache(maxsize=None)
def scan(car_distance=None):
    """LiDAR hits on flat ground, two walls 12 m to the sides and, optionally, a car ahead."""
    with np.errstate(divide="ignore", invalid="ignore"):
        ground = np.where(RAYS[:, 2] < 0, -config.LIDAR_TRANSFORM_Z / RAYS[:, 2], np.inf)
        wall = np.where(RAYS[:, 1] != 0, 12.0 / np.abs(RAYS[:, 1]), np.inf)
        reach = np.minimum(ground, wall)
        if car_distance is not None:
            hit = np.where(RAYS[:, 0] > 0, car_distance / RAYS[:, 0], np.inf)
            side, height = hit * RAYS[:, 1], hit * RAYS[:, 2] + config.LIDAR_TRANSFORM_Z
            reach = np.where((np.abs(side) < 1) & (height > 0.2) & (height < 1.5), np.minimum(reach, hit), reach)
    seen = reach < config.LIDAR_RANGE
    return (RAYS[seen] * reach[seen, None]).astype(np.float32)


class Drive:
    """Feeds the engine sensor readings, with whatever attacks are switched on in config."""

    def __init__(self, car_distance=None):
        self.engine = ResilienceEngine()
        self.gps, self.lidar, self.camera = GPSSpoofer(), LIDARSpoofer(), CameraSpoofer()
        self.car_distance = car_distance
        self.time, self.frame = 0.0, 0
        self.north = self.east = self.heading = 0.0
        self.speed = 8.0
        # A smooth but irregular scene that slides past as the car moves
        self.scene = (110 + 60 * np.sin(np.arange(4000) / 17.0) + 30 * np.sin(np.arange(4000) / 5.3)).astype(np.uint8)
        self.travelled = 0.0

    def tick(self, speed=8.0, turn=0.0):
        self.time += DT
        self.frame += 1
        self.speed += float(np.clip(speed - self.speed, -4 * DT, 3 * DT))
        self.heading += turn * DT
        self.north += self.speed * DT * math.cos(self.heading)
        self.east += self.speed * DT * math.sin(self.heading)
        antenna_n = self.north + config.GNSS_TRANSFORM_X * math.cos(self.heading)
        antenna_e = self.east + config.GNSS_TRANSFORM_X * math.sin(self.heading)

        fix = SimpleNamespace(latitude_deg=antenna_n / 111_320.0, longitude_deg=antenna_e / 111_320.0,
                              altitude_m=0.0, timestamp_s=self.time)
        points = scan(self.car_distance)
        lidar = SimpleNamespace(points=points, point_count=len(points), timestamp_s=self.time)
        self.travelled += self.speed * DT
        offset = int(self.travelled * 20) % 3500
        image = np.ascontiguousarray(np.broadcast_to(self.scene[None, offset:offset + 400, None], (300, 400, 4)))
        camera = SimpleNamespace(image_data=image, frame_number=self.frame)
        radar = SimpleNamespace(
            closest_distance_m=None if self.car_distance is None else self.car_distance - config.RADAR_TRANSFORM_X)

        return self.engine.process_fusion(
            self.gps.process(fix), self.lidar.process(lidar), self.camera.process(camera),
            SimpleNamespace(compass=self.heading), radar, self.speed)

    def run(self, seconds, **motion):
        for _ in range(round(seconds / DT)):
            self.tick(**motion)
        return self.engine.detected
