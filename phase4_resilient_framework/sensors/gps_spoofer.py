"""
gps_spoofer.py
--------------
Pure GPS spoofing logic. Zero CARLA dependency.

This module receives a genuine GNSSReading and returns a spoofed one.
It never touches the CARLA sensor — spoofing is applied in software
after the real reading arrives, which is exactly how a man-in-the-middle
GPS spoofing attack works in the real world.

Three attack modes (controlled by config.GPS_SPOOF_MODE):

  "offset"
      Adds a constant (LATITUDE_OFFSET, LONGITUDE_OFFSET) to every
      reading. Simulates an attacker who has pre-positioned a false
      signal that displaces the receiver's reported location by a
      fixed amount (e.g. into a lake or off a cliff).

  "drift"
      Accumulates DRIFT_PER_TICK each tick. The vehicle's reported
      location slowly wanders away from reality. This models a
      gradual spoofing attack that is harder to detect because the
      change per reading is small.

  "noise"
      Adds independent Gaussian noise (stddev = NOISE_STDDEV) to
      lat and lon. Models a GPS jammer that degrades signal quality
      rather than injecting a specific false position.

The class exposes both the original and spoofed reading so that
detection algorithms can compare them side-by-side.
"""

import random
import math
from dataclasses import dataclass
from typing import Optional

import config
from sensors.gnss_sensor import GNSSReading

@dataclass
class SpoofedReading:
    """
    Holds both the genuine and the (possibly modified) GPS values.

    If spoofing is disabled, spoofed_* values are identical to original_*.
    This ensures the logger always has the same schema regardless of mode.
    """
    original:        GNSSReading  # untouched sensor output
    spoofed_lat:     float        # final latitude  sent to consumers
    spoofed_lon:     float        # final longitude sent to consumers
    spoofed_alt:     float        # final altitude  sent to consumers
    spoofing_active: bool         # True when an attack was applied
    mode:            str          # which mode was used ("offset"/"drift"/"noise"/"none")

class GPSSpoofer:
    """
    Applies the configured spoofing attack to each incoming GNSSReading.

    Usage:
        spoofer = GPSSpoofer()
        ...
        result = spoofer.process(genuine_reading)
        # result.original     -> real GPS
        # result.spoofed_lat  -> what an attacker would inject
    """

    def __init__(self) -> None:
        # Accumulated drift — only used in "drift" mode.
        # Grows by DRIFT_PER_TICK every call to process().
        self._cumulative_drift: float = 0.0

    def reset(self) -> None:
        """Reset internal state (e.g. accumulated drift) between runs."""
        self._cumulative_drift = 0.0

    def scale_drift(self, factor: float) -> None:
        """Scale the currently accumulated drift by the given factor."""
        self._cumulative_drift *= factor

    def process(self, reading: GNSSReading) -> SpoofedReading:
        """
        Apply spoofing to a genuine GNSSReading.

        Returns a SpoofedReading containing both the original and
        the spoofed values. If ENABLE_GPS_SPOOFING is False, the
        spoofed values are identical to the originals.

        Args:
            reading: Genuine GNSSReading from the CARLA sensor callback.

        Returns:
            SpoofedReading with original + spoofed fields populated.
        """
        if not config.ENABLE_GPS_SPOOFING:
            return SpoofedReading(
                original        = reading,
                spoofed_lat     = reading.latitude_deg,
                spoofed_lon     = reading.longitude_deg,
                spoofed_alt     = reading.altitude_m,
                spoofing_active = False,
                mode            = "none",
            )

        mode = config.GPS_SPOOF_MODE.lower().strip()

        if mode == "offset":
            return self._apply_offset(reading)
        elif mode == "drift":
            return self._apply_drift(reading)
        elif mode == "noise":
            return self._apply_noise(reading)
        else:
            print(
                f"[GPSSpoofer] Unknown mode '{config.GPS_SPOOF_MODE}'. "
                f"Defaulting to 'offset'."
            )
            return self._apply_offset(reading)

    # ------------------------------------------------------------------
    # PRIVATE — one method per attack mode
    # ------------------------------------------------------------------

    def _apply_offset(self, reading: GNSSReading) -> SpoofedReading:
        """
        Constant offset attack.
        Adds fixed LATITUDE_OFFSET and LONGITUDE_OFFSET to every reading, scaled by intensity.
        """
        scale_factor = config.GPS_SPOOF_INTENSITY / 50.0
        
        return SpoofedReading(
            original        = reading,
            spoofed_lat     = reading.latitude_deg  + (config.LATITUDE_OFFSET * scale_factor),
            spoofed_lon     = reading.longitude_deg + (config.LONGITUDE_OFFSET * scale_factor),
            spoofed_alt     = reading.altitude_m,
            spoofing_active = True,
            mode            = "offset",
        )

    def _apply_drift(self, reading: GNSSReading) -> SpoofedReading:
        """
        Gradual drift attack.
        Cumulative offset grows by DRIFT_PER_TICK each call, scaled by intensity.
        """
        scale_factor = config.GPS_SPOOF_INTENSITY / 50.0
        self._cumulative_drift += (config.DRIFT_PER_TICK * scale_factor)
        
        return SpoofedReading(
            original        = reading,
            spoofed_lat     = reading.latitude_deg  + self._cumulative_drift,
            spoofed_lon     = reading.longitude_deg + self._cumulative_drift,
            spoofed_alt     = reading.altitude_m,
            spoofing_active = True,
            mode            = "drift",
        )

    def _apply_noise(self, reading: GNSSReading) -> SpoofedReading:
        """
        Gaussian noise attack (Jamming).
        Adds independent zero-mean noise to lat and lon, scaled by intensity.
        """
        scale_factor = config.GPS_SPOOF_INTENSITY / 50.0
        stddev = config.NOISE_STDDEV * scale_factor
        
        lat_noise = random.gauss(0.0, stddev)
        lon_noise = random.gauss(0.0, stddev)
        return SpoofedReading(
            original        = reading,
            spoofed_lat     = reading.latitude_deg  + lat_noise,
            spoofed_lon     = reading.longitude_deg + lon_noise,
            spoofed_alt     = reading.altitude_m,
            spoofing_active = True,
            mode            = "noise",
        )
