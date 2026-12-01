"""
main.py
-------
Entry point — Phase 3: Camera Foundation and Adversarial Attacks
"""

import sys
import signal
import time
import platform
import cv2

import carla
from rich.live import Live
from rich.table import Table

import config
from common.core.carla_client         import CarlaClient
from common.core.vehicle_manager      import VehicleManager
from common.core.spectator_controller import SpectatorController
from sensors.camera_sensor      import CameraSensor
from sensors.camera_spoofer     import CameraSpoofer, SpoofedCameraReading


# ---------------------------------------------------------------------------
# KEYBOARD POLLER
# ---------------------------------------------------------------------------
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
                       frame_num: int, spoof_active: bool, spoof_mode: str) -> Table:
    table = Table(
        title="Cyber-Resilient Framework: Live CAMERA Demo",
        style="cyan", title_style="bold magenta", expand=True
    )
    table.add_column("Tick", justify="right", style="cyan", no_wrap=True)
    table.add_column("Sim Time", justify="right", style="magenta")
    table.add_column("Frame #", justify="right", style="green")
    table.add_column("Status", justify="center", style="bold red" if spoof_active else "bold green")
    table.add_column("Mode", justify="center", style="white")

    status = "ATTACK ACTIVE" if spoof_active else "SAFE"
    mode_str = spoof_mode.upper() if spoof_active else "NONE"
    
    table.add_row(
        str(tick_count),
        f"{sim_time:.2f}s",
        str(frame_num),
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
    camera_sensor:   CameraSensor | None   = None
    spoofer                                = CameraSpoofer()
    kb_poller: KeyboardPoller | None       = None

    world_ready   = False
    vehicle_ready = False
    sensor_ready  = False

    latest: list[SpoofedCameraReading] = []

    def on_camera_reading(reading) -> None:
        result = spoofer.process(reading)
        latest.clear()
        latest.append(result)

    try:
        print("=" * 65)
        print("  Cyber-Resilient Framework — Phase 3: Camera Foundation")
        print("  CARLA 0.9.16 | Python 3.12 | OpenCV 4.x")
        print("=" * 65)

        world = carla_client.connect()
        world_ready = True

        vehicle_manager = VehicleManager(world, carla_client.client)
        vehicle = vehicle_manager.spawn()
        vehicle_ready = True

        spectator_ctrl = SpectatorController(world)
        spectator_ctrl.update(vehicle)

        camera_sensor = CameraSensor(world, vehicle)
        camera_sensor.start(on_reading=on_camera_reading)
        sensor_ready = True

        world.tick()

        spoof_status     = f"ON ({config.CAMERA_SPOOF_MODE})" if config.ENABLE_CAMERA_SPOOFING else "OFF"
        autopilot_status = "ON" if config.ENABLE_AUTOPILOT else "OFF"

        print("\n" + "=" * 65)
        print(f"  Autopilot  : {autopilot_status}  ({config.TARGET_SPEED:.0f} km/h)")
        print(f"  Spoofing   : {spoof_status}")
        print(f"  Rate       : {1 / config.FIXED_DELTA_SECONDS:.0f} Hz")
        print(f"  Hotkeys    : '{config.HOTKEY_TOGGLE_SPOOFING}' toggle | '{config.HOTKEY_CYCLE_MODE}' mode")
        print("  Press Ctrl+C to stop.")
        print("=" * 65 + "\n")

        kb_poller = KeyboardPoller()
        
        last_dashboard_update = 0.0
        dashboard_interval = 0.1
        tick_count = 0
        
        # Create the OpenCV window
        cv2.namedWindow("Dashcam Feed", cv2.WINDOW_AUTOSIZE)

        with Live(generate_dashboard(0, 0.0, 0, False, "none"), refresh_per_second=10) as live_ui:
            
            while not _shutdown_requested:
                
                key = kb_poller.poll()
                if key:
                    if key == config.HOTKEY_TOGGLE_SPOOFING:
                        config.ENABLE_CAMERA_SPOOFING = not config.ENABLE_CAMERA_SPOOFING
                    elif key == config.HOTKEY_CYCLE_MODE:
                        modes = ["blinding", "noise", "freeze"]
                        idx = modes.index(config.CAMERA_SPOOF_MODE) if config.CAMERA_SPOOF_MODE in modes else 0
                        config.CAMERA_SPOOF_MODE = modes[(idx + 1) % len(modes)]
                        spoofer.reset()

                tick_start_time = time.time()
                world.tick()
                tick_count += 1
                
                spectator_ctrl.update(vehicle)

                if latest:
                    r = latest[0]
                    
                    # --- DISPLAY OpenCV VIDEO FEED ---
                    # r.spoofed_image is a BGR numpy array
                    cv2.imshow("Dashcam Feed", r.spoofed_image)
                    cv2.waitKey(1)  # Required to render the OpenCV window
                    
                    # --- AD PIPELINE REACTION ---
                    if r.spoofing_active:
                        vehicle.set_autopilot(False, config.TM_PORT)
                        control = carla.VehicleControl()
                        
                        if r.mode == "blinding":
                            # Vision lost to laser glare -> Emergency Halt
                            control.steer = 0.0
                            control.throttle = 0.0
                            control.brake = 0.8
                            
                            t = vehicle.get_transform()
                            world.debug.draw_string(t.location + carla.Location(z=3.0), "VISION BLINDED (HALT)", color=carla.Color(255, 255, 255), life_time=0.1)

                        elif r.mode == "noise":
                            # Digital noise corrupts lane detection -> Car veers off
                            control.throttle = 0.5
                            control.steer = 0.4  # Hard right turn
                            control.brake = 0.0
                            
                            t = vehicle.get_transform()
                            world.debug.draw_string(t.location + carla.Location(z=3.0), "NOISE INJECTION (VEERING)", color=carla.Color(255, 0, 255), life_time=0.1)

                        elif r.mode == "freeze":
                            # Frame frozen -> Car thinks road is straight, maintains last inputs blindly
                            control.throttle = 0.6
                            control.steer = 0.0
                            control.brake = 0.0
                            
                            t = vehicle.get_transform()
                            world.debug.draw_string(t.location + carla.Location(z=3.0), "FRAME FROZEN (BLIND DRIVE)", color=carla.Color(255, 0, 0), life_time=0.1)

                        vehicle.apply_control(control)
                    else:
                        if config.ENABLE_AUTOPILOT:
                            vehicle.set_autopilot(True, config.TM_PORT)
                    
                    now = time.time()
                    if now - last_dashboard_update >= dashboard_interval:
                        table = generate_dashboard(
                            tick_count, r.original.timestamp_s,
                            r.original.frame_number,
                            config.ENABLE_CAMERA_SPOOFING, config.CAMERA_SPOOF_MODE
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
        print("=" * 65)

    except RuntimeError as exc:
        print(f"\n[Main] RuntimeError: {exc}", file=sys.stderr)

    except Exception as exc:
        print(f"\n[Main] Unexpected error: {type(exc).__name__}: {exc}", file=sys.stderr)

    finally:
        print("\n[Main] Tearing down ...")
        
        cv2.destroyAllWindows()
        
        if kb_poller is not None:
            kb_poller.restore()

        if sensor_ready and camera_sensor is not None:
            camera_sensor.destroy()

        if vehicle_ready and vehicle_manager is not None:
            vehicle_manager.destroy()

        if world_ready:
            carla_client.restore_settings()

        print("[Main] Done.")

if __name__ == "__main__":
    run_simulation()
