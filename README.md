# Cyber-Resilient Multi-Sensor Spoofing-Detection Framework

This repository contains a comprehensive, multi-phase framework designed to simulate, execute, and detect sensor spoofing attacks against Autonomous Vehicles (AVs). Built on top of the CARLA simulator (0.9.16), the framework systematically explores vulnerabilities across different sensor modalities before unifying them into a robust, fail-operational cyber-resilience architecture.

## Phase Roadmap

1. **[Phase 1: GPS Foundation](./phase1_gps_foundation/)**
   - Establishes ego-vehicle control via Traffic Manager.
   - Integrates the `sensor.other.gnss` to fetch raw GPS coordinates.
   - Implements foundational GPS spoofing attacks (`offset`, `drift`, `noise`).

2. **[Phase 2: LiDAR Foundation](./phase2_lidar_foundation/)**
   - Implements the `sensor.lidar.ray_cast` blueprint.
   - Modifies LiDAR point clouds to simulate physical and electronic attacks (`shift`, `ghost`, `blind`).

3. **[Phase 3: Camera Foundation](./phase3_camera_foundation/)**
   - Implements the `sensor.camera.rgb` blueprint for live computer vision.
   - Simulates optical attacks such as Laser Blinding, Adversarial Noise, and Frame Freeze (Latency).

4. **[Phase 4: Resilient Framework](./phase4_resilient_framework/) (FINAL)**
   - **Multi-Sensor Fusion**: Combines GPS, LiDAR, and Camera feeds.
   - **Anchor of Trust**: Uses un-spoofable internal sensors (IMU) to detect anomalies in vulnerable external sensors.
   - **Low-Level Safety Subsystem**: Integrates Front Bumper Radar and Ultrasonic Park Assist for physical fail-safes.
   - **Fail-Operational MRM**: Implements a Minimum Risk Maneuver (MRM). When an attack is detected, the AV safely pulls over to the right lane, activates hazard lights, slows down, and stops, preventing a catastrophic crash.

## VSOC Command Center (Web Dashboard)

Phase 4 includes a beautiful, real-time **Vehicle Security Operations Center (VSOC)** web dashboard. 

*   **Red Team Controls**: Dynamically trigger GPS, LiDAR, and Camera attacks with customizable intensities while the simulation is running.
*   **Blue Team Engine**: Monitor the live dashcam feed, fused telemetry, and the live anomaly detection status.
*   **Safety Subsystem Panel**: View raw, un-spoofed Radar distances and Ultrasonic proximity warnings.

To run the dashboard:
```bash
cd web_dashboard
python app.py
```
*The dashboard will be available at `http://127.0.0.1:5001`.*

## Navigation & Architecture

To reduce code duplication and maintain a clean architecture, the project is structured as follows:

- `common/`: Contains all shared logic.
  - `common/core/`: Handles CARLA server connection, ego-vehicle spawning, and dynamic NPC background traffic.
  - `common/data_logging/`: Centralized CSV loggers for all sensor modalities.
- `phase*/`: Each phase is isolated in its own folder but imports from the `common` package. Each phase contains its own `sensors/` definitions, `config.py`, and execution `main.py`.
- `tests/`: Contains automated testing suites for both common logic and phase-specific spoofer logic using `pytest`.

## Getting Started

1. Ensure you have **CARLA 0.9.16** running locally on port 2000.
2. Create and activate a central Python virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Navigate into the final phase and run the simulation:
   ```bash
   cd phase4_resilient_framework
   python main.py
   ```
4. **(Optional) Test the Physical Safety System**: While the framework is running, you can open a new terminal and run the test script:
   ```bash
   python spawn_obstacle.py
   ```
   This will instantly teleport a stationary test vehicle directly in front of your moving AV. You can watch the Ultrasonic sensor flash a proximity warning as the AV slams on the brakes!
