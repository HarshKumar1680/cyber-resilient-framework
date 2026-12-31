"""
validate_in_carla.py
--------------------
Measures the detection on a real CARLA drive. Start CARLA first, then run:

    python validate_in_carla.py

It drives without attacks and counts false alarms, then runs every attack once
and prints how long the engine took to notice it and to trust the sensor again.
"""

import time

import carla

import config
from common.core.vehicle_manager import VehicleManager
from resilience_engine import ResilienceEngine
from sensors.camera_sensor import CameraSensor
from sensors.camera_spoofer import CameraSpoofer
from sensors.gnss_sensor import GNSSSensor
from sensors.gps_spoofer import GPSSpoofer
from sensors.imu_sensor import IMUSensor
from sensors.lidar_sensor import LIDARSensor
from sensors.lidar_spoofer import LIDARSpoofer
from sensors.radar_sensor import RadarSensor

CLEAN_SECONDS = 60
TICK_MS = round(config.FIXED_DELTA_SECONDS * 1000)
ATTACKS = [("GPS", mode) for mode in ("offset", "drift", "noise")] \
        + [("LIDAR", mode) for mode in ("shift", "ghost", "blind")] \
        + [("CAMERA", mode) for mode in ("blinding", "noise", "freeze")]


class Drive:
    def __init__(self, world: carla.World, vehicle: carla.Actor) -> None:
        self.world, self.vehicle, self.speed = world, vehicle, 0.0
        self.engine = ResilienceEngine()
        self.gps, self.lidar, self.camera, self.imu, self.radar = self.sensors = [
            sensor(world, vehicle) for sensor in (GNSSSensor, LIDARSensor, CameraSensor, IMUSensor, RadarSensor)]
        self.spoofers = GPSSpoofer(), LIDARSpoofer(), CameraSpoofer()

    def tick(self) -> dict:
        self.world.tick()
        now = self.world.get_snapshot().timestamp.elapsed_seconds
        deadline = time.time() + 1.0
        every_tick = self.sensors[:4]  # radar reports only every second tick
        while time.time() < deadline and not all(
                s.latest_reading and s.latest_reading.timestamp_s >= now - 0.001 for s in every_tick):
            time.sleep(0.001)
        velocity, forward = self.vehicle.get_velocity(), self.vehicle.get_transform().get_forward_vector()
        self.speed = velocity.x * forward.x + velocity.y * forward.y + velocity.z * forward.z
        gps, lidar, camera = (spoofer.process(sensor.latest_reading)
                              for spoofer, sensor in zip(self.spoofers, self.sensors))
        self.engine.process_fusion(gps, lidar, camera, self.imu.latest_reading, self.radar.latest_reading, self.speed)
        return self.engine.detected


def main() -> None:
    client = carla.Client(config.CARLA_HOST, config.CARLA_PORT)
    client.set_timeout(config.CARLA_TIMEOUT)
    world = client.get_world()
    original, settings = world.get_settings(), world.get_settings()
    settings.synchronous_mode, settings.fixed_delta_seconds = True, config.FIXED_DELTA_SECONDS
    traffic = client.get_trafficmanager(config.TM_PORT)
    vehicles, drive = VehicleManager(world, client), None
    try:
        world.apply_settings(settings)
        traffic.set_synchronous_mode(True)
        drive = Drive(world, vehicles.spawn())
        vehicles.spawn_traffic(15)
        for sensor in drive.sensors:
            sensor.start()
        for _ in range(20):
            drive.tick()

        ticks = CLEAN_SECONDS * 1000 // TICK_MS
        false_alarms = sum(any(drive.tick().values()) for _ in range(ticks))
        print(f"\nNo attack: {false_alarms} of {ticks} ticks had a false alarm")

        for sensor, mode in ATTACKS:
            for _ in range(600):  # a frozen camera can only be noticed while moving
                if not any(drive.tick().values()) and drive.speed > 2:
                    break
            setattr(config, f"{sensor}_SPOOF_MODE", mode)
            setattr(config, f"ENABLE_{sensor}_SPOOFING", True)
            for spoofer in drive.spoofers:
                spoofer.reset()
            found = [drive.tick()[sensor.lower()] for _ in range(60)]
            setattr(config, f"ENABLE_{sensor}_SPOOFING", False)
            after = [drive.tick()[sensor.lower()] for _ in range(100)]
            noticed = next((f"{(i + 1) * TICK_MS} ms" for i, reason in enumerate(found) if reason), "NOT DETECTED")
            trusted = next((f"{(i + 1) * TICK_MS} ms" for i, reason in enumerate(after) if not reason), "not within 5 s")
            print(f"{sensor:6} {mode:8}  noticed: {noticed:12}  trusted again: {trusted}")
    finally:
        if drive:
            for sensor in drive.sensors:
                sensor.destroy()
        vehicles.destroy()
        traffic.set_synchronous_mode(False)
        world.apply_settings(original)


if __name__ == "__main__":
    main()
