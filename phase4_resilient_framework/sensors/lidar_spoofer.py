"""
lidar_spoofer.py
----------------
LIDAR spoofing logic. Zero CARLA dependency for the core logic, though it
processes CARLA LidarMeasurement data.

Three attack modes (controlled by config.LIDAR_SPOOF_MODE):
  "shift" - Translates the entire point cloud by a fixed offset.
  "ghost" - Adds fake points in front of the vehicle.
  "blind" - Removes points within a certain radius.
"""

from dataclasses import dataclass

import config
from sensors.lidar_sensor import LIDARReading

@dataclass
class SpoofedLIDARReading:
    original:        LIDARReading
    original_points: int
    spoofed_points:  int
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

    def _apply_shift(self, reading: LIDARReading) -> SpoofedLIDARReading:
        # In a real implementation we would iterate through reading.raw_data
        # and translate the points. For foundation, we just log the stats.
        return SpoofedLIDARReading(
            original        = reading,
            original_points = reading.point_count,
            spoofed_points  = reading.point_count,
            spoofing_active = True,
            mode            = "shift",
        )

    def _apply_ghost(self, reading: LIDARReading) -> SpoofedLIDARReading:
        # Simulate adding a cluster of fake points.
        scale_factor = config.LIDAR_SPOOF_INTENSITY / 50.0
        ghost_pts = int(500 * scale_factor)
        
        return SpoofedLIDARReading(
            original        = reading,
            original_points = reading.point_count,
            spoofed_points  = reading.point_count + ghost_pts,
            spoofing_active = True,
            mode            = "ghost",
        )

    def _apply_blind(self, reading: LIDARReading) -> SpoofedLIDARReading:
        # Simulate removing points. Intensity 100 = 99% blind.
        scale_factor = config.LIDAR_SPOOF_INTENSITY / 100.0
        remaining_ratio = max(0.01, 1.0 - scale_factor)
        blinded_pts = int(reading.point_count * remaining_ratio)
        
        return SpoofedLIDARReading(
            original        = reading,
            original_points = reading.point_count,
            spoofed_points  = blinded_pts,
            spoofing_active = True,
            mode            = "blind",
        )
