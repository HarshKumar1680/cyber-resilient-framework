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
from sensors.lidar_sensor      import LIDARSensor
from sensors.lidar_spoofer     import LIDARSpoofer, SpoofedLIDARReading
from common.data_logging.lidar_logger  import DataLogger



class KeyboardPoller:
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
def generate_dashboard(tick_count: int, sim_time: float, 
                       orig_points: int, spoofed_points: int,
                       spoof_active: bool, spoof_mode: str) -> Table:
    table = Table(
        title="Cyber-Resilient Framework: Live LIDAR Demo",
        style="cyan", title_style="bold magenta", expand=True
    )
    table.add_column("Tick", justify="right", style="cyan", no_wrap=True)
    table.add_column("Sim Time", justify="right", style="magenta")
    table.add_column("Original Points", justify="right", style="green")
    table.add_column("Spoofed Points", justify="right", style="red" if spoof_active else "green")
    table.add_column("Status", justify="center", style="bold red" if spoof_active else "bold green")
    table.add_column("Mode", justify="center", style="white")

    status = "ATTACK ACTIVE" if spoof_active else "SAFE"
    mode_str = spoof_mode.upper() if spoof_active else "NONE"
    
    table.add_row(
        str(tick_count),
        f"{sim_time:.2f}s",
        str(orig_points),
        str(spoofed_points),
        status,
        mode_str
    )
    return table


# ---------------------------------------------------------------------------
# RUNTIME CONSTANTS
# ---------------------------------------------------------------------------
MAX_TICKS: int | None = None
_shutdown_requested: bool = False

def _handle_sigint(signum: int, frame) -> None:
    global _shutdown_requested
    _shutdown_requested = True


def run_simulation() -> None:
    signal.signal(signal.SIGINT, _handle_sigint)

    carla_client                           = CarlaClient()
    vehicle_manager: VehicleManager | None = None
    lidar_sensor:    LIDARSensor | None    = None
    data_logger                            = DataLogger()
    spoofer                                = LIDARSpoofer()
    kb_poller: KeyboardPoller | None       = None

    world_ready   = False
    vehicle_ready = False
    sensor_ready  = False
    logger_ready  = False

    latest: list[SpoofedLIDARReading] = []

    def on_lidar_reading(reading) -> None:
        result = spoofer.process(reading)
        latest.clear()
        latest.append(result)
        data_logger.write(result)

    try:
        print("=" * 65)
        print("  Cyber-Resilient Framework — Phase 2: LIDAR Foundation")
        print("  CARLA 0.9.16 | Python 3.12")
        print("=" * 65)

        world = carla_client.connect()
        world_ready = True

        data_logger.open()
        logger_ready = True

        vehicle_manager = VehicleManager(world, carla_client.client)
        vehicle = vehicle_manager.spawn()
        vehicle_ready = True

        spectator_ctrl = SpectatorController(world)
        spectator_ctrl.update(vehicle)

        lidar_sensor = LIDARSensor(world, vehicle)
        lidar_sensor.start(on_reading=on_lidar_reading)
        sensor_ready = True

        world.tick()

        spoof_status     = f"ON ({config.LIDAR_SPOOF_MODE})" if config.ENABLE_LIDAR_SPOOFING else "OFF"
        autopilot_status = "ON" if config.ENABLE_AUTOPILOT else "OFF"

        print("\n" + "=" * 65)
        print(f"  Logging to : {data_logger.filepath}")
        print(f"  Autopilot  : {autopilot_status}  ({config.TARGET_SPEED:.0f} km/h)")
        print(f"  Spoofing   : {spoof_status}")
        print(f"  Rate       : {1 / config.FIXED_DELTA_SECONDS:.0f} Hz")
        print(f"  Hotkeys    : '{config.HOTKEY_TOGGLE_SPOOFING}' toggle | '{config.HOTKEY_CYCLE_MODE}' mode")
        print("  Press Ctrl+C to stop.")
        print("=" * 65 + "\n")

        kb_poller = KeyboardPoller()
        
        last_dashboard_update = 0.0
        dashboard_interval = 1.0 / config.DASHBOARD_REFRESH_HZ
        tick_count = 0

        with Live(generate_dashboard(0, 0.0, 0, 0, False, "none"), refresh_per_second=config.DASHBOARD_REFRESH_HZ) as live_ui:
            
            while not _shutdown_requested:
                
                key = kb_poller.poll()
                if key:
                    if key == config.HOTKEY_TOGGLE_SPOOFING:
                        config.ENABLE_LIDAR_SPOOFING = not config.ENABLE_LIDAR_SPOOFING
                    elif key == config.HOTKEY_CYCLE_MODE:
                        modes = ["shift", "ghost", "blind"]
                        idx = modes.index(config.LIDAR_SPOOF_MODE) if config.LIDAR_SPOOF_MODE in modes else 0
                        config.LIDAR_SPOOF_MODE = modes[(idx + 1) % len(modes)]
                        spoofer.reset()

                tick_start_time = time.time()
                world.tick()
                tick_count += 1
                
                spectator_ctrl.update(vehicle)

                if latest:
                    r = latest[0]
                    
                    # --- Simple AD Pipeline to React to Attacks ---
                    # Traffic Manager relies on ground truth. To demonstrate spoofing,
                    # we override Autopilot with a simple reaction logic.
                    if r.spoofing_active:
                        vehicle.set_autopilot(False, config.TM_PORT) # Detach Traffic Manager
                        control = carla.VehicleControl()
                        t = vehicle.get_transform()
                        forward_vec = t.get_forward_vector()
                        
                        if r.mode == "ghost":
                            # AEB: Slam on the brakes to avoid phantom obstacle!
                            control.steer = 0.0
                            control.throttle = 0.0
                            control.brake = 1.0
                            
                            # Visualize the ghost obstacle
                            ghost_location = t.location + carla.Location(x=forward_vec.x * 10, y=forward_vec.y * 10, z=0)
                            box = carla.BoundingBox(ghost_location, carla.Vector3D(1.5, 1.0, 1.0))
                            world.debug.draw_box(box, t.rotation, 0.1, carla.Color(255, 0, 0), 0.1)
                            world.debug.draw_string(ghost_location + carla.Location(z=2.0), "GHOST OBSTACLE (AEB TRIGGERED)", color=carla.Color(255, 0, 0), life_time=0.1)

                        elif r.mode == "shift":
                            # Point cloud shifted right -> Car incorrectly steers left to stay in "lane"
                            control.throttle = 0.4
                            control.steer = -0.5  # Hard left turn
                            control.brake = 0.0
                            
                            world.debug.draw_string(t.location + carla.Location(z=3.0), "CLOUD SHIFTED (VEERING LEFT)", color=carla.Color(255, 165, 0), life_time=0.1)

                        elif r.mode == "blind":
                            # LiDAR blinded -> Emergency Safe Halt
                            control.steer = 0.0
                            control.throttle = 0.0
                            control.brake = 0.6
                            
                            world.debug.draw_string(t.location + carla.Location(z=3.0), "SENSOR BLINDED (SAFE HALT)", color=carla.Color(255, 255, 255), life_time=0.1)

                        vehicle.apply_control(control)

                    else:
                        if config.ENABLE_AUTOPILOT:
                            vehicle.set_autopilot(True, config.TM_PORT)
                    
                    now = time.time()
                    if now - last_dashboard_update >= dashboard_interval:
                        table = generate_dashboard(
                            tick_count, r.original.timestamp_s,
                            r.original_points, r.spoofed_points,
                            config.ENABLE_LIDAR_SPOOFING, config.LIDAR_SPOOF_MODE
                        )
                        live_ui.update(table)
                        last_dashboard_update = now

                if MAX_TICKS is not None and tick_count >= MAX_TICKS:
                    break
                
                elapsed_real_time = time.time() - tick_start_time
                if elapsed_real_time < config.FIXED_DELTA_SECONDS:
                    time.sleep(config.FIXED_DELTA_SECONDS - elapsed_real_time)

        print("\n" + "=" * 65)
        print(f"  Ticks logged : {tick_count}")
        print(f"  LIDAR rows   : {data_logger.row_count}")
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

        if sensor_ready and lidar_sensor is not None:
            lidar_sensor.destroy()

        if vehicle_ready and vehicle_manager is not None:
            vehicle_manager.destroy()

        if logger_ready:
            data_logger.close()

        if world_ready:
            carla_client.restore_settings()

        print("[Main] Done.")

if __name__ == "__main__":
    run_simulation()
