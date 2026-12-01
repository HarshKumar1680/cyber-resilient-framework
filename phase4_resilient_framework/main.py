"""
main.py
-------
Entry point — Phase 4: Cyber-Resilient Framework (Interactive VSOC Edition)
"""

import sys
import signal
import time
import platform
import cv2
import json
import os
import threading
from flask import Flask, Response

import carla
from rich.live import Live
from rich.table import Table
from rich.console import Console

import config
from common.core.carla_client         import CarlaClient
from common.core.vehicle_manager      import VehicleManager
from common.core.spectator_controller import SpectatorController

from sensors.gnss_sensor    import GNSSSensor
from sensors.gps_spoofer    import GPSSpoofer, SpoofedReading as SpoofedGPSReading
from sensors.lidar_sensor   import LIDARSensor
from sensors.lidar_spoofer  import LIDARSpoofer, SpoofedLIDARReading
from sensors.camera_sensor  import CameraSensor
from sensors.camera_spoofer import CameraSpoofer, SpoofedCameraReading
from sensors.imu_sensor     import IMUSensor
from sensors.radar_sensor   import RadarSensor
from sensors.obstacle_sensor import ObstacleSensor
from resilience_engine      import ResilienceEngine

# ---------------------------------------------------------------------------
# MJPEG STREAMING SERVER
# ---------------------------------------------------------------------------
_latest_frame_jpeg = None
_frame_lock = threading.Lock()

stream_app = Flask(__name__)

@stream_app.route('/video_feed')
def video_feed():
    def generate():
        while True:
            with _frame_lock:
                if _latest_frame_jpeg is None:
                    time.sleep(0.05)
                    continue
                frame = _latest_frame_jpeg
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
            time.sleep(0.03) # Cap at ~30 fps
            
    return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')


# ---------------------------------------------------------------------------
# UI GENERATOR (Terminal Backup)
# ---------------------------------------------------------------------------
def generate_dashboard(tick_count: int, sim_time: float, 
                       gps_active: bool, gps_mode: str,
                       lidar_active: bool, lidar_mode: str,
                       cam_active: bool, cam_mode: str,
                       engine_msg: str, anomaly_status: str) -> Table:
    
    table = Table(
        title="[bold yellow]Phase 4: VSOC Backend Active[/bold yellow]",
        expand=True
    )
    table.add_column("Sensor", justify="center", style="cyan")
    table.add_column("Attack Status", justify="center")
    table.add_column("Attack Mode", justify="center")
    
    table.add_row("GPS", 
                  "[bold red]COMPROMISED[/bold red]" if gps_active else "[bold green]SECURE[/bold green]",
                  gps_mode.upper() if gps_active else "N/A")
                  
    table.add_row("LiDAR", 
                  "[bold red]COMPROMISED[/bold red]" if lidar_active else "[bold green]SECURE[/bold green]",
                  lidar_mode.upper() if lidar_active else "N/A")
    
    table.add_row("Camera", 
                  "[bold red]COMPROMISED[/bold red]" if cam_active else "[bold green]SECURE[/bold green]",
                  cam_mode.upper() if cam_active else "N/A")
                  
    table.add_section()
    table.add_row("[bold magenta]Resilience Engine[/bold magenta]", f"[bold]{anomaly_status}[/bold]", f"[bold green]{engine_msg}[/bold green]" if anomaly_status == "SAFE" else f"[bold yellow]{engine_msg}[/bold yellow]")
    
    return table

# ---------------------------------------------------------------------------
# MAIN SIMULATION
# ---------------------------------------------------------------------------
_shutdown_requested = False

def _handle_sigint(signum, frame):
    global _shutdown_requested
    _shutdown_requested = True

def run_simulation():
    signal.signal(signal.SIGINT, _handle_sigint)

    carla_client = CarlaClient()
    world_ready = False
    vehicle_manager = None
    gps_sensor = None
    lidar_sensor = None
    camera_sensor = None

    gps_spoofer = GPSSpoofer()
    lidar_spoofer = LIDARSpoofer()
    camera_spoofer = CameraSpoofer()
    resilience_engine = ResilienceEngine()
    
    radar_sensor = None
    obstacle_sensor = None

    latest_gps = []
    latest_lidar = []
    latest_camera = []

    def on_gps_reading(reading):
        latest_gps.clear()
        latest_gps.append(gps_spoofer.process(reading))

    def on_lidar_reading(reading):
        latest_lidar.clear()
        latest_lidar.append(lidar_spoofer.process(reading))

    def on_camera_reading(reading):
        latest_camera.clear()
        latest_camera.append(camera_spoofer.process(reading))

    # Path to web dashboard command queue
    cmd_file = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "web_dashboard", "commands.json"))
    state_file = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "web_dashboard", "state.json"))

    def process_web_commands():
        """Reads and clears commands.json"""
        if os.path.exists(cmd_file):
            try:
                with open(cmd_file, "r") as f:
                    commands = json.load(f)
                
                # Clear the file
                with open(cmd_file, "w") as f:
                    json.dump([], f)
                    
                for cmd in commands:
                    sensor = cmd.get("sensor")
                    action = cmd.get("action")
                    val = cmd.get("value")
                    
                    if sensor == "gps":
                        if action == "toggle": config.ENABLE_GPS_SPOOFING = val; gps_spoofer.reset()
                        if action == "mode": config.GPS_SPOOF_MODE = val; gps_spoofer.reset()
                        if action == "intensity": config.GPS_SPOOF_INTENSITY = int(val)
                        if action == "lat_offset": config.LATITUDE_OFFSET = float(val)
                        if action == "lon_offset": config.LONGITUDE_OFFSET = float(val)
                        if action == "drift": config.DRIFT_PER_TICK = float(val)
                        if action == "noise": config.NOISE_STDDEV = float(val)
                    elif sensor == "lidar":
                        if action == "toggle": config.ENABLE_LIDAR_SPOOFING = val; lidar_spoofer.reset()
                        if action == "mode": config.LIDAR_SPOOF_MODE = val; lidar_spoofer.reset()
                        if action == "intensity": config.LIDAR_SPOOF_INTENSITY = int(val)
                    elif sensor == "camera":
                        if action == "toggle": config.ENABLE_CAMERA_SPOOFING = val; camera_spoofer.reset()
                        if action == "mode": config.CAMERA_SPOOF_MODE = val; camera_spoofer.reset()
                        if action == "intensity": config.CAMERA_SPOOF_INTENSITY = int(val)
                        
            except Exception as e:
                pass

    try:
        print("=" * 65)
        print("  Cyber-Resilient Framework — Phase 4: VSOC Edition")
        print("  CARLA 0.9.16 | Python 3.12 | OpenCV 4.x")
        print("=" * 65)

        world = carla_client.connect()
        world_ready = True
        vehicle_manager = VehicleManager(world, carla_client.client)
        vehicle = vehicle_manager.spawn()
        
        # Spawn Background Traffic
        vehicle_manager.spawn_traffic(20)
        
        spectator_ctrl = SpectatorController(world)
        spectator_ctrl.update(vehicle)

        # Initialize Traffic Manager for Fail-Operational MRM
        tm = carla_client.client.get_trafficmanager(config.TM_PORT)
        tm.global_percentage_speed_difference(0.0) # Reset global limits

        gps_sensor = GNSSSensor(world, vehicle)
        gps_sensor.start()
        gnss_sensor = gps_sensor

        lidar_sensor = LIDARSensor(world, vehicle)
        lidar_sensor.start()
        
        cam_sensor = CameraSensor(world, vehicle.actor if hasattr(vehicle, 'actor') else vehicle)
        cam_sensor.start()

        # 4. IMU Sensor (Internal Anchor of Trust)
        imu_sensor = IMUSensor(world, vehicle.actor if hasattr(vehicle, 'actor') else vehicle)
        imu_sensor.start()
        
        # 5. Low-Level Safety Sensors (Unspoofed)
        radar_sensor = RadarSensor(world, vehicle.actor if hasattr(vehicle, 'actor') else vehicle)
        radar_sensor.start()
        
        obstacle_sensor = ObstacleSensor(world, vehicle.actor if hasattr(vehicle, 'actor') else vehicle)
        obstacle_sensor.start()

        world.tick()

        # Start Video Streaming Thread
        t = threading.Thread(target=lambda: stream_app.run(host='0.0.0.0', port=5001, debug=False, use_reloader=False))
        t.daemon = True
        t.start()

        cv2.namedWindow("Resilient Dashcam", cv2.WINDOW_AUTOSIZE)
        
        tick_count = 0
        last_dashboard_update = 0.0

        with Live(generate_dashboard(0, 0.0, False, "", False, "", False, "", "INITIALIZING", "SAFE"), refresh_per_second=10) as live_ui:
            
            while not _shutdown_requested:
                
                # Check for web commands instead of keyboard polling
                process_web_commands()

                tick_start_time = time.time()
                world.tick()
                tick_count += 1
                
                spectator_ctrl.update(vehicle)

                g_raw = gnss_sensor.latest_reading
                l_raw = lidar_sensor.latest_reading
                c_raw = cam_sensor.latest_reading
                i_raw = imu_sensor.latest_reading

                if g_raw and l_raw and c_raw and i_raw:
                    # 1. Apply Spoofing
                    g_read = gps_spoofer.process(g_raw)
                    l_read = lidar_spoofer.process(l_raw)
                    c_read = camera_spoofer.process(c_raw)
                    
                    # --- RESILIENCE ENGINE FUSION (4-Sensor Fusion) ---
                    override_ap, emergency_control, msg = resilience_engine.process_fusion(g_read, l_read, c_read, i_raw, vehicle.actor if hasattr(vehicle, 'actor') else vehicle)
                    core_msg = msg
                    resilience_engine.active_override = override_ap
                    
                    if override_ap:
                        # FAIL-OPERATIONAL PROTOCOL:
                        
                        # Use a time-based state machine for a smooth pull-over
                        if not hasattr(resilience_engine, 'mrm_start_time'):
                            resilience_engine.mrm_start_time = time.time()
                            
                            # Ensure Autopilot is active
                            vehicle.set_autopilot(True, config.TM_PORT)
                            
                            # Force merge Left
                            tm.force_lane_change(vehicle.actor if hasattr(vehicle, 'actor') else vehicle, False) 
                            
                            # Turn on Hazard Lights
                            actor = vehicle.actor if hasattr(vehicle, 'actor') else vehicle
                            if hasattr(carla.VehicleLightState, 'LeftBlinker'):
                                light_state = carla.VehicleLightState.LeftBlinker | carla.VehicleLightState.RightBlinker
                                actor.set_light_state(carla.VehicleLightState(light_state))
                            
                        elapsed = time.time() - resilience_engine.mrm_start_time
                        
                        if elapsed < 2.0:
                            # Phase 1: Give the car 2 seconds to initiate the lane change at normal speed
                            # Do not brake yet, just let it merge.
                            pass 
                        elif elapsed < 8.0:
                            # Phase 2: Slow down to safely complete the merge
                            tm.vehicle_percentage_speed_difference(vehicle.actor if hasattr(vehicle, 'actor') else vehicle, 50.0)
                        else:
                            # Phase 3: Complete halt and apply brake lights
                            tm.vehicle_percentage_speed_difference(vehicle.actor if hasattr(vehicle, 'actor') else vehicle, 100.0)
                            actor = vehicle.actor if hasattr(vehicle, 'actor') else vehicle
                            if hasattr(carla.VehicleLightState, 'Brake'):
                                current_lights = actor.get_light_state()
                                actor.set_light_state(carla.VehicleLightState(current_lights | carla.VehicleLightState.Brake))
                    else:
                        # Reset MRM timer and lights if we recover
                        if hasattr(resilience_engine, 'mrm_start_time'):
                            del resilience_engine.mrm_start_time
                            actor = vehicle.actor if hasattr(vehicle, 'actor') else vehicle
                            actor.set_light_state(carla.VehicleLightState(carla.VehicleLightState.NONE))
                            
                            # Automatically merge back into the driving (right) lane after recovery
                            tm.force_lane_change(actor, True)
                            
                        if config.ENABLE_AUTOPILOT:
                            vehicle.set_autopilot(True, config.TM_PORT)
                            # Resume normal target speed
                            tm.vehicle_percentage_speed_difference(vehicle.actor if hasattr(vehicle, 'actor') else vehicle, 0.0)
                            
                    # --- DISPLAY OpenCV VIDEO FEED ---
                    display_img = c_read.spoofed_image.copy()
                    if resilience_engine.anomaly_status != "SAFE":
                        cv2.putText(display_img, f"WARNING: {resilience_engine.anomaly_status}", (20, 40), 
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 165, 255), 2)
                        
                        action_msg = "ACTION: PULLING OVER" if "CRITICAL" in resilience_engine.anomaly_status else f"ACTION: {resilience_engine.anomaly_status.split('-')[-1]}"
                        cv2.putText(display_img, action_msg, (20, 80), 
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                                    
                        # Blinking Hazard Lights Overlay
                        if "CRITICAL" in resilience_engine.anomaly_status:
                            if int(time.time() * 2) % 2 == 0:
                                cv2.putText(display_img, "< HAZARDS ACTIVATED >", (20, 120), 
                                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                    
                    cv2.imshow("Resilient Dashcam", display_img)
                    cv2.waitKey(1)
                    
                    # Encode and push to web stream
                    global _latest_frame_jpeg
                    ret, buffer = cv2.imencode('.jpg', display_img)
                    if ret:
                        with _frame_lock:
                            _latest_frame_jpeg = buffer.tobytes()
                    
                    # LiDAR VISUALIZATION
                    if l_read.spoofing_active and l_read.mode == "ghost":
                        t = vehicle.get_transform()
                        fwd = t.get_forward_vector()
                        ghost_loc = t.location + carla.Location(x=fwd.x * 10, y=fwd.y * 10, z=0)
                        box = carla.BoundingBox(ghost_loc, carla.Vector3D(1.5, 1.0, 1.0))
                        
                        color = carla.Color(255, 165, 0) if "LIDAR ANOMALY" in resilience_engine.anomaly_status else carla.Color(255, 0, 0)
                        
                        world.debug.draw_box(box, t.rotation, 0.1, color, 0.1)
                        world.debug.draw_string(ghost_loc + carla.Location(z=2.0), 
                                                "GHOST OBSTACLE (IGNORED BY FUSION)" if "LIDAR ANOMALY" in resilience_engine.anomaly_status else "GHOST OBSTACLE", 
                                                color=color, life_time=0.05)

                    now = time.time()
                    if now - last_dashboard_update >= 0.1:
                        table = generate_dashboard(
                            tick_count, l_read.original.timestamp_s,
                            g_read.spoofing_active, g_read.mode,
                            l_read.spoofing_active, l_read.mode,
                            c_read.spoofing_active, c_read.mode,
                            msg, resilience_engine.anomaly_status
                        )
                        live_ui.update(table)
                        
                        # Serialize state for the Web Dashboard
                        state = {
                            "tick": tick_count,
                            "sim_time": round(l_read.original.timestamp_s, 2),
                            "gps": {
                                "active": g_read.spoofing_active,
                                "mode": g_read.mode.upper(),
                                "real_lat": g_read.original.latitude_deg,
                                "real_lon": g_read.original.longitude_deg,
                                "spoofed_lat": g_read.spoofed_lat,
                                "spoofed_lon": g_read.spoofed_lon
                            },
                            "lidar": {
                                "active": l_read.spoofing_active,
                                "mode": l_read.mode.upper(),
                                "points": l_read.spoofed_points if hasattr(l_read, 'spoofed_points') else 0
                            },
                            "camera": {
                                "active": c_read.spoofing_active,
                                "mode": c_read.mode.upper()
                            },
                            "imu": {
                                "accel_x": round(i_raw.accelerometer.x if hasattr(i_raw.accelerometer, 'x') else i_raw.accelerometer[0], 2),
                                "accel_y": round(i_raw.accelerometer.y if hasattr(i_raw.accelerometer, 'y') else i_raw.accelerometer[1], 2),
                                "accel_z": round(i_raw.accelerometer.z if hasattr(i_raw.accelerometer, 'z') else i_raw.accelerometer[2], 2)
                            },
                            "radar": {
                                "distance": round(radar_sensor.latest_reading.closest_distance_m, 1) if radar_sensor.latest_reading and radar_sensor.latest_reading.closest_distance_m else None,
                                "velocity": round(radar_sensor.latest_reading.relative_velocity_mps * 3.6, 1) if radar_sensor.latest_reading and radar_sensor.latest_reading.relative_velocity_mps else None
                            },
                            "ultrasonic": {
                                "warning": True if obstacle_sensor.latest_reading else False,
                                "distance": round(obstacle_sensor.latest_reading.distance_m, 1) if obstacle_sensor.latest_reading else None
                            },
                            "resilience_engine": {
                                "status": resilience_engine.anomaly_status,
                                "message": core_msg,
                                "autopilot_override": resilience_engine.active_override
                            }
                        }
                        
                        try:
                            os.makedirs(os.path.dirname(state_file), exist_ok=True)
                            with open(state_file, "w") as f:
                                json.dump(state, f)
                        except Exception:
                            pass
                            
                        last_dashboard_update = now
                        
                    # Clear ultrasonic event (it only triggers on tick if obstacle exists)
                    if obstacle_sensor:
                        obstacle_sensor.clear_reading()
                
                elapsed_real_time = time.time() - tick_start_time
                if elapsed_real_time < config.FIXED_DELTA_SECONDS:
                    time.sleep(config.FIXED_DELTA_SECONDS - elapsed_real_time)

    except Exception as exc:
        print(f"\n[Main] Unexpected error: {exc}", file=sys.stderr)

    finally:
        cv2.destroyAllWindows()
        if gps_sensor: gps_sensor.destroy()
        if lidar_sensor: lidar_sensor.destroy()
        if cam_sensor: cam_sensor.destroy()
        if imu_sensor: imu_sensor.destroy()
        if radar_sensor: radar_sensor.destroy()
        if obstacle_sensor: obstacle_sensor.destroy()
        if vehicle_manager: vehicle_manager.destroy()
        if world_ready:
            carla_client.restore_settings()
        print("[Main] Done.")

if __name__ == "__main__":
    run_simulation()
