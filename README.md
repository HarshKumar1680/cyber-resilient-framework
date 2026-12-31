# Cyber-Resilient Multi-Sensor Spoofing-Detection Framework

This repository contains a comprehensive, multi-phase framework designed to simulate, execute, and detect sensor spoofing attacks against Autonomous Vehicles (AVs). Built on top of the **CARLA Simulator (0.9.16)**, the framework systematically explores vulnerabilities across different sensor modalities before unifying them into a robust, fail-operational cyber-resilience architecture.

## Phase Roadmap

1. **[Phase 1: GPS Foundation](./phase1_gps_foundation/)**
   - Establishes ego-vehicle control via Traffic Manager.
   - Integrates `sensor.other.gnss` to fetch raw GPS coordinates and logs readings to CSV.
   - Implements foundational GPS spoofing attacks (`offset`, `drift`, `noise`) with 3D CARLA debug path markers.

2. **[Phase 2: LiDAR Foundation](./phase2_lidar_foundation/)**
   - Implements the `sensor.lidar.ray_cast` blueprint.
   - Simulates physical and electronic point-cloud spoofing attacks (`shift`, `ghost`, `blind`).

3. **[Phase 3: Camera Foundation](./phase3_camera_foundation/)**
   - Implements the `sensor.camera.rgb` blueprint for live OpenCV computer vision.
   - Simulates optical and latency attacks (`blinding`, `noise`, `freeze`).

4. **[Phase 4: Resilient Framework](./phase4_resilient_framework/) (FINAL)**
   - **Multi-Sensor Fusion**: Combines GPS, LiDAR, and Camera feeds in real time.
   - **Detection from sensor data only**: `resilience_engine.py` never reads the attack flags. It compares:
     - **GPS** movement with dead reckoning from the car's speed and the **IMU** compass (the anchor of trust).
     - **LiDAR** obstacles with radar, point angles with the sensor's beam limits, and the point count with recent scans.
     - **Camera** frames with limits for white areas and pixel noise, and with the previous frame while the car moves.
   - **Known limits**: it does not detect a GPS drift slower than about 1.5 m per second, a LiDAR ghost beside the car's path, or an attack that also fools the radar.
   - **Low-Level Safety Sensors**: Front bumper radar cross-checks LiDAR obstacles. Radar and ultrasonic (`sensor.other.obstacle`) distances are shown on the dashboard. They do not brake the car directly.
   - **Fail-Operational MRM**: Implements a Minimum Risk Maneuver (MRM). When a multi-sensor attack is detected, the AV activates hazard lights, merges into the **left-most lane**, decelerates smoothly, and comes to a safe stop.

## VSOC Command Center (Web Dashboard)

Phase 4 includes a real-time **Vehicle Security Operations Center (VSOC)** web dashboard built with Flask:

* **Red Team Controls**: Dynamically trigger GPS, LiDAR, and Camera attacks with customizable modes and intensities while the simulation is running.
* **Blue Team Engine**: Monitor the live dashcam stream (port `5001`), fused telemetry, IMU G-forces, and live anomaly detection status.
* **Safety Subsystem Panel**: View raw, un-spoofed Radar distances and Ultrasonic proximity warnings.

## Navigation & Architecture

- `common/`: Shared modules used across phases.
  - `common/core/`: CARLA server connection (`carla_client.py`), ego-vehicle and NPC traffic management (`vehicle_manager.py`), and spectator camera tracking (`spectator_controller.py`).
  - `common/data_logging/`: Thread-safe CSV loggers for GPS and LiDAR runs.
- `phase1_gps_foundation/`, `phase2_lidar_foundation/`, `phase3_camera_foundation/`, `phase4_resilient_framework/`: Isolated phase folders importing from `common`.
- `web_dashboard/`: Flask VSOC web UI (`app.py`, `templates/`, `static/`).
- `tests/`: Automated test suite run via `pytest`.
- `spawn_obstacle.py`: Validation script that spawns a stationary vehicle 4 m ahead of the running ego vehicle.

## Getting Started

### 1. Prerequisites
- **CARLA Simulator 0.9.16** running locally on port `2000` (`CarlaUE4.exe`).
- **Python 3.12** (matching the bundled CARLA `.whl` version).

### 2. Setup Environment
Create and activate a virtual environment from the repository root, install dependencies, and install the project package in editable mode (required so all phases can import `common`):

**Windows (CMD):**
```bat
python -m venv venv
venv\Scripts\activate.bat
pip install "<CARLA_ROOT>\PythonAPI\carla\dist\carla-0.9.16-cp312-cp312-win_amd64.whl"
pip install -r requirements.txt
pip install -e .
```

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install "<CARLA_ROOT>\PythonAPI\carla\dist\carla-0.9.16-cp312-cp312-win_amd64.whl"
pip install -r requirements.txt
pip install -e .
```

**Linux / macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install "<CARLA_ROOT>/PythonAPI/carla/dist/carla-0.9.16-cp312-cp312-linux_x86_64.whl"
pip install -r requirements.txt
pip install -e .
```

*(Note: If `pip install -r requirements.txt` finds `carla==0.9.16` directly, the manual `.whl` line is optional.)*

### 3. Run Phase 4 (Full Resilient Framework + VSOC)
Open **separate terminals** with `venv` activated:

**Terminal 1 — Simulation & Resilience Engine (also serves MJPEG video on port `5001`):**
```bash
cd phase4_resilient_framework
python main.py
```

**Terminal 2 — VSOC Web Dashboard (port `5000`):**
```bash
cd web_dashboard
python app.py
```
Open **`http://127.0.0.1:5000`** in your browser.

**Terminal 3 *(Optional)* — Test the Physical Safety Subsystem:**
While Terminal 1 (`phase4_resilient_framework/main.py`) is actively running, run from the **repository root**:
```bash
python spawn_obstacle.py
```
This spawns a stationary test vehicle 4 meters ahead of the moving ego vehicle so you can verify Radar distance tracking and Ultrasonic proximity warnings.

### 4. Run the Tests
The tests use a synthetic drive, so they do not need a CARLA server:
```bash
python -m pytest tests
```
To measure the detection on a real CARLA drive, start CARLA and run `python validate_in_carla.py` in `phase4_resilient_framework`.

### 5. Running Individual Phases (Phases 1–3)
With CARLA 0.9.16 running and `venv` activated:

- **Phase 1 (GPS):** `cd phase1_gps_foundation && python main.py` (hotkeys: `s` toggle, `m` mode, `+`/`-` intensity)
- **Phase 2 (LiDAR):** `cd phase2_lidar_foundation && python main.py` (hotkeys: `s` toggle, `m` mode)
- **Phase 3 (Camera):** `cd phase3_camera_foundation && python main.py` (hotkeys: `s` toggle, `m` mode)

### 5. Run Tests
From the repository root:
```bash
pytest tests
```
