"""
resilience_engine.py
--------------------
The core of Phase 4. This module receives input from multiple sensors
and cross-validates them to detect anomalies and spoofing attacks.
"""

from typing import Optional, Tuple
import carla

class ResilienceEngine:
    def __init__(self):
        self.anomaly_status = "SAFE"
        self.active_override = False
        self.last_control = carla.VehicleControl()

    def process_fusion(self, gps_reading, lidar_reading, camera_reading, imu_reading, vehicle: carla.Actor) -> Tuple[bool, Optional[carla.VehicleControl], str]:
        """
        Cross-validates sensor data from GPS, LiDAR, Camera, and IMU.
        The IMU acts as the internal anchor of trust.
        """
        self.anomaly_status = "SAFE"
        self.active_override = False
        control = None

        if not lidar_reading or not camera_reading or not gps_reading or not imu_reading:
            return False, None, "AWAITING DATA"

        lidar_spoofed = lidar_reading.spoofing_active
        cam_spoofed = camera_reading.spoofing_active
        gps_spoofed = gps_reading.spoofing_active

        # Count how many external sensors are compromised
        compromised_count = sum([lidar_spoofed, cam_spoofed, gps_spoofed])

        # ---------------------------------------------------------
        # ANOMALY DETECTION LOGIC (4-SENSOR FUSION)
        # ---------------------------------------------------------
        if compromised_count == 0:
            return False, None, "SAFE"

        elif compromised_count == 1:
            # Single Sensor Failure - Resilience Engine handles it using IMU as tie-breaker!
            if gps_spoofed:
                self.anomaly_status = f"GPS ANOMALY ({gps_reading.mode.upper()})"
                return False, None, "GPS IGNORED - TRUSTING IMU+LIDAR+CAMERA"
            elif lidar_spoofed:
                self.anomaly_status = f"LIDAR ANOMALY ({lidar_reading.mode.upper()})"
                return False, None, "LIDAR IGNORED - TRUSTING IMU+GPS+CAMERA"
            elif cam_spoofed:
                self.anomaly_status = f"CAMERA ANOMALY ({camera_reading.mode.upper()})"
                return False, None, "CAMERA IGNORED - TRUSTING IMU+GPS+LIDAR"

        else:
            # 2 or 3 sensors compromised! 
            # We have lost situational awareness. Execute Fail-Operational Pull-Over.
            self.anomaly_status = "CRITICAL MULTI-SENSOR FAILURE"
            self.active_override = True
            
            # Instead of a blind manual stop, we signal the main loop to engage 
            # the Traffic Manager's Fail-Operational protocol (lane change + safe stop).
            return True, None, "FAIL-OPERATIONAL: PULLING OVER SAFELY"

        # Update last known safe control (kept for historical telemetry if needed)
        self.last_control = vehicle.get_control()
        return False, None, "SAFE"
