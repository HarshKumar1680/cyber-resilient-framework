"""
main.py
-------
Entry point — Phase 2 extended with:
  - Robust vehicle spawning (auto-iterates spawn points)
  - Autopilot via Traffic Manager (Sync mode + hybrid physics fixes)
  - Following spectator camera
  - GPS spoofing pipeline (configurable attacks)
  - Extended CSV logging
  - Live Demo Layer: rich terminal dashboard & visual CARLA markers
"""

import sys
import signal
import os
import time
import platform

import carla
from rich.live import Live
from rich.table import Table

import config
from common.core.carla_client         import CarlaClient
from common.core.vehicle_manager      import VehicleManager
from common.core.spectator_controller import SpectatorController
from sensors.gnss_sensor       import GNSSSensor
from sensors.gps_spoofer       import GPSSpoofer, SpoofedReading
from common.data_logging.gps_logger  import DataLogger


# ---------------------------------------------------------------------------
# KEYBOARD POLLER (Stdlib only)
# ---------------------------------------------------------------------------
class KeyboardPoller:
    """Non-blocking keyboard polling across Windows and Unix."""
    def __init__(self) -> None:
        self.os = platform.system()
        if self.os == 'Windows':
            import msvcrt
            self.msvcrt = msvcrt
        else:
            import tty
            import termios
            import select
            self.tty = tty
            self.termios = termios
            self.select = select
            self.fd = sys.stdin.fileno()
            self.old_settings = self.termios.tcgetattr(self.fd)
            self.tty.setcbreak(self.fd)

    def poll(self) -> str | None:
        if self.os == 'Windows':
            if self.msvcrt.kbhit():
                return self.msvcrt.getch().decode('utf-8', 'ignore').lower()
            return None
        else:
            dr, dw, de = self.select.select([sys.stdin], [], [], 0)
            if dr:
                return sys.stdin.read(1).lower()
            return None

    def restore(self) -> None:
        if self.os != 'Windows':
            self.termios.tcsetattr(self.fd, self.termios.TCSADRAIN, self.old_settings)


# ---------------------------------------------------------------------------
# UI GENERATOR
# ---------------------------------------------------------------------------
def generate_dashboard(tick_count: int, sim_time: float, real_lat: float, real_lon: float,
                       spoof_lat: float, spoof_lon: float, delta_m: float,
                       spoof_active: bool, spoof_mode: str, intensity_mult: float) -> Table:
    table = Table(
        title="Cyber-Resilient Framework: Live GPS Demo",
        style="cyan", title_style="bold magenta", expand=True
    )
    table.add_column("Tick", justify="right", style="cyan", no_wrap=True)
    table.add_column("Sim Time", justify="right", style="magenta")
    table.add_column("Real Lat", justify="right", style="green")
    table.add_column("Real Lon", justify="right", style="green")
    table.add_column("Spoofed Lat", justify="right", style="red" if spoof_active else "green")
    table.add_column("Spoofed Lon", justify="right", style="red" if spoof_active else "green")
    table.add_column("Delta (m)", justify="right", style="bold red" if delta_m > 0.5 else "white")
    table.add_column("Status", justify="center", style="bold red" if spoof_active else "bold green")
    table.add_column("Mode", justify="center", style="white")
    table.add_column("Intensity", justify="right", style="yellow")

    status = "ATTACK ACTIVE" if spoof_active else "SAFE"
    mode_str = spoof_mode.upper() if spoof_active else "NONE"
    
    table.add_row(
        str(tick_count),
        f"{sim_time:.2f}s",
        f"{real_lat:.7f}",
        f"{real_lon:.7f}",
        f"{spoof_lat:.7f}",
        f"{spoof_lon:.7f}",
        f"{delta_m:.1f}",
        status,
        mode_str,
        f"{intensity_mult:.1f}x"
    )
    return table


# ---------------------------------------------------------------------------
# RUNTIME CONSTANTS
# ---------------------------------------------------------------------------
MAX_TICKS: int | None = None   # None = run until Ctrl+C
_shutdown_requested: bool = False

def _handle_sigint(signum: int, frame) -> None:
    global _shutdown_requested
    _shutdown_requested = True


def run_simulation() -> None:
    signal.signal(signal.SIGINT, _handle_sigint)

    carla_client                           = CarlaClient()
    vehicle_manager: VehicleManager | None = None
    gnss_sensor:     GNSSSensor | None     = None
    data_logger                            = DataLogger()
    spoofer                                = GPSSpoofer()
    kb_poller: KeyboardPoller | None       = None

    world_ready   = False
    vehicle_ready = False
    sensor_ready  = False
    logger_ready  = False

    # latest holds the most recent SpoofedReading so the main loop can print it.
    latest: list[SpoofedReading] = []

    def on_gnss_reading(reading) -> None:
        """GNSS callback — runs in CARLA background thread every GPS tick."""
        result = spoofer.process(reading)
        latest.clear()
        latest.append(result)
        data_logger.write(result)

    try:
        print("=" * 65)
        print("  Cyber-Resilient Framework — Phase 1: GPS Foundation (Live Demo)")
        print("  CARLA 0.9.16 | Python 3.12")
        print("=" * 65)

        # Stage 1 — Connect to CARLA
        world = carla_client.connect()
        world_ready = True

        # Stage 2 — Open CSV log file
        data_logger.open()
        logger_ready = True

        # Stage 3 — Spawn vehicle (pass the SAME client instance used for the world)
        vehicle_manager = VehicleManager(world, carla_client.client)
        vehicle = vehicle_manager.spawn()
        vehicle_ready = True

        # Stage 4 — Position spectator camera behind the vehicle
        spectator_ctrl = SpectatorController(world)
        spectator_ctrl.update(vehicle)

        # Stage 5 — Attach GNSS sensor
        gnss_sensor = GNSSSensor(world, vehicle)
        gnss_sensor.start(on_reading=on_gnss_reading)
        sensor_ready = True

        # Warmup tick — lets sensor and TM initialise
        world.tick()

        spoof_status     = f"ON ({config.GPS_SPOOF_MODE})" if config.ENABLE_GPS_SPOOFING else "OFF"
        autopilot_status = "ON" if config.ENABLE_AUTOPILOT else "OFF"

        print("\n" + "=" * 65)
        print(f"  Logging to : {data_logger.filepath}")
        print(f"  Autopilot  : {autopilot_status}  ({config.TARGET_SPEED:.0f} km/h)")
        print(f"  Spoofing   : {spoof_status}")
        print(f"  Rate       : {1 / config.FIXED_DELTA_SECONDS:.0f} Hz")
        print(f"  Hotkeys    : '{config.HOTKEY_TOGGLE_SPOOFING}' toggle | '{config.HOTKEY_CYCLE_MODE}' mode | '{config.HOTKEY_INC_INTENSITY}' / '{config.HOTKEY_DEC_INTENSITY}' scale attack")
        print("  Press Ctrl+C to stop.")
        print("=" * 65 + "\n")

        # ── Demo Setup ────────────────────────────────────────────────
        kb_poller = KeyboardPoller()
        carla_map = world.get_map()
        
        last_dashboard_update = 0.0
        dashboard_interval = 1.0 / config.DASHBOARD_REFRESH_HZ
        tick_count = 0
        intensity_mult = 1.0

        # Start live rich dashboard
        with Live(generate_dashboard(0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, False, "none", 1.0), refresh_per_second=config.DASHBOARD_REFRESH_HZ) as live_ui:
            
            while not _shutdown_requested:
                
                # Check for keyboard commands
                key = kb_poller.poll()
                if key:
                    if key == config.HOTKEY_TOGGLE_SPOOFING:
                        config.ENABLE_GPS_SPOOFING = not config.ENABLE_GPS_SPOOFING
                        # (Console print removed to prevent dashboard spam)
                    elif key == config.HOTKEY_CYCLE_MODE:
                        modes = ["offset", "drift", "noise"]
                        idx = modes.index(config.GPS_SPOOF_MODE) if config.GPS_SPOOF_MODE in modes else 0
                        config.GPS_SPOOF_MODE = modes[(idx + 1) % len(modes)]
                        spoofer.reset()
                    elif key == config.HOTKEY_INC_INTENSITY:
                        if intensity_mult < 100.0:
                            intensity_mult *= 1.5
                            config.LATITUDE_OFFSET *= 1.5
                            config.LONGITUDE_OFFSET *= 1.5
                            config.DRIFT_PER_TICK *= 1.5
                            config.NOISE_STDDEV *= 1.5
                            spoofer.scale_drift(1.5)
                    elif key == config.HOTKEY_DEC_INTENSITY:
                        if intensity_mult > 0.1:
                            intensity_mult /= 1.5
                            config.LATITUDE_OFFSET /= 1.5
                            config.LONGITUDE_OFFSET /= 1.5
                            config.DRIFT_PER_TICK /= 1.5
                            config.NOISE_STDDEV /= 1.5
                            spoofer.scale_drift(1.0 / 1.5)

                # Advance simulation physics and traffic manager
                tick_start_time = time.time()
                world.tick()
                tick_count += 1
                
                # Update spectator camera
                spectator_ctrl.update(vehicle)

                if latest:
                    r = latest[0]
                    
                    # Convert coords to display markers
                    real_geo = carla.GeoLocation(r.original.latitude_deg, r.original.longitude_deg, r.original.altitude_m)
                    spoofed_geo = carla.GeoLocation(r.spoofed_lat, r.spoofed_lon, r.spoofed_alt)
                    
                    real_loc = carla_map.geolocation_to_transform(real_geo)
                    spoofed_loc = carla_map.geolocation_to_transform(spoofed_geo)
                    delta_m = real_loc.distance(spoofed_loc)
                    
                    # Raise the markers by 2.0 meters so they float clearly above the car/road
                    real_loc.z += 2.0
                    spoofed_loc.z += 2.0

                    # 1) Ground truth marker (always blue)
                    world.debug.draw_point(
                        real_loc, 
                        size=0.1, 
                        color=carla.Color(*config.MARKER_COLOR_REAL), 
                        life_time=config.MARKER_LIFETIME_SECONDS
                    )
                    
                    # 2) Spoofed marker (always red, visible only if attack is active)
                    if config.ENABLE_GPS_SPOOFING:
                        world.debug.draw_point(
                            spoofed_loc, 
                            size=0.1, 
                            color=carla.Color(*config.MARKER_COLOR_SPOOFED), 
                            life_time=config.MARKER_LIFETIME_SECONDS
                        )
                    
                    # Throttle dashboard updates to avoid burning CPU & console bandwidth
                    now = time.time()
                    if now - last_dashboard_update >= dashboard_interval:
                        table = generate_dashboard(
                            tick_count, r.original.timestamp_s,
                            r.original.latitude_deg, r.original.longitude_deg,
                            r.spoofed_lat, r.spoofed_lon, delta_m,
                            config.ENABLE_GPS_SPOOFING, config.GPS_SPOOF_MODE, intensity_mult
                        )
                        live_ui.update(table)
                        last_dashboard_update = now

                if MAX_TICKS is not None and tick_count >= MAX_TICKS:
                    print(f"\n[Main] MAX_TICKS ({MAX_TICKS}) reached. Stopping.")
                    break
                
                # Throttle the loop to real-time for the Live Demo!
                # (Without this, synchronous mode runs thousands of ticks per second)
                elapsed_real_time = time.time() - tick_start_time
                if elapsed_real_time < config.FIXED_DELTA_SECONDS:
                    time.sleep(config.FIXED_DELTA_SECONDS - elapsed_real_time)

        # Summary printed outside the Live block
        print("\n" + "=" * 65)
        print(f"  Ticks logged : {tick_count}")
        print(f"  GPS rows     : {data_logger.row_count}")
        print(f"  Output file  : {data_logger.filepath}")
        print("=" * 65)

    except RuntimeError as exc:
        print(f"\n[Main] RuntimeError: {exc}", file=sys.stderr)

    except Exception as exc:
        print(f"\n[Main] Unexpected error: {type(exc).__name__}: {exc}", file=sys.stderr)

    finally:
        print("\n[Main] Tearing down ...")
        
        if kb_poller is not None:
            kb_poller.restore()

        if sensor_ready and gnss_sensor is not None:
            gnss_sensor.destroy()

        if vehicle_ready and vehicle_manager is not None:
            vehicle_manager.destroy()

        if logger_ready:
            data_logger.close()

        if world_ready:
            carla_client.restore_settings()

        print("[Main] Done.")

if __name__ == "__main__":
    run_simulation()
