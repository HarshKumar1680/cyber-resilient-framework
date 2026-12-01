# Project Summary: Cyber-Resilient Multi-Sensor Spoofing-Detection Framework

## 1. Abstract and Objectives
The rapid advancement of Autonomous Vehicles (AVs) relies heavily on complex sensor suites—including GPS, LiDAR, and RGB Cameras—for high-level perception and decision-making. However, these external sensors present a massive attack surface for malicious actors capable of executing remote, contactless cyber-physical attacks (e.g., GPS spoofing, LiDAR ghost injection, laser blinding). 

This project presents a comprehensive, simulation-based framework built on the **CARLA Simulator (0.9.16)**. Its primary objective is two-fold:
1. **Simulate Advanced Threats**: Systematically execute multi-modal sensor spoofing attacks against an AV in a realistic traffic environment.
2. **Demonstrate Cyber-Resilience**: Implement a novel "Resilience Engine" that uses sensor fusion, un-spoofable internal anchors, and localized physical fail-safes to detect attacks in real-time and execute a fail-operational Minimum Risk Maneuver (MRM).

## 2. Threat Modeling & Attack Vectors (Phases 1-3)
The framework categorizes and simulates specific cyber-physical attacks against the high-level perception stack:
*   **GPS (Phase 1):** Susceptible to SDR (Software-Defined Radio) spoofing and jamming. The framework simulates `Offset` (teleportation), `Drift` (gradual wandering), and `Noise` (denial of service) attacks.
*   **LiDAR (Phase 2):** Susceptible to adversarial laser timing attacks. The framework simulates `Ghost` (phantom obstacle injection), `Shift` (displacing point clouds), and `Blind` (point removal) attacks.
*   **RGB Camera (Phase 3):** Susceptible to optical blinding and adversarial patches. The framework simulates `Laser Blinding`, `Adversarial Noise`, and `Frame Freeze` (network latency) attacks.

## 3. The Resilience Architecture (Phase 4)
The core contribution of this project is the **Cyber-Resilience Engine**, which shifts the AV paradigm from "Fail-Safe" (crashing when blinded) to "Fail-Operational" (retaining enough control to stop safely).

### A. The "Anchor of Trust" (IMU)
Because GPS, LiDAR, and Cameras rely on long-range external environments, they are vulnerable to remote spoofing. The **Inertial Measurement Unit (IMU)**, however, relies purely on internal chassis physics (G-forces, rotation). It is physically impossible to remotely spoof an IMU without physically shaking the car. 
The Resilience Engine uses the IMU as a mathematical ground truth. If the GPS suddenly reports the car is moving sideways at 50 km/h, but the IMU registers zero lateral G-force, the engine immediately flags the GPS as compromised.

### B. Low-Level Safety Subsystem (Radar & Ultrasonic)
High-level AI perception networks are brittle. To guarantee physical safety, the framework implements a hardwired, localized safety subsystem consisting of:
*   **Front Bumper Radar (100m range):** Tracks the exact distance and relative velocity of the leading vehicle using directional millimeter-wave frequencies.
*   **Ultrasonic Park Assist (5m range):** Uses high-frequency acoustics for immediate proximity warnings.
These localized sensors are highly resistant to remote spoofing. If a LiDAR attack injects a "Ghost Obstacle", but the Radar reads the road as clear, the fusion engine identifies the anomaly. Conversely, if a Camera is blinded, the AV can still physically stop itself using Radar/Ultrasonic data.

### C. Fail-Operational Minimum Risk Maneuver (MRM)
When the Resilience Engine detects a multi-sensor attack, it severs trust with the compromised sensors and executes a deterministic **Minimum Risk Maneuver (MRM)** to protect the passengers and surrounding traffic:
1. **Safety Indication**: Hazard lights are immediately activated.
2. **Evasive Action**: The AV initiates a lane change to the safest lane (the left-most lane).
3. **Graceful Degradation**: The vehicle begins a controlled deceleration over an 8-second grace period.
4. **Full Stop**: The vehicle comes to a complete, safe stop until the cyber-attack subsides.

## 4. VSOC Command Center (Web Dashboard)
To visualize and control the simulation, the project includes a real-time **Vehicle Security Operations Center (VSOC)** web application built with Flask and Vanilla CSS/JS.
*   **Red Team Controls**: Allows the user to dynamically inject and combine attacks (e.g., triggering a GPS Drift and a Camera Blind simultaneously) and adjust master attack intensity on-the-fly.
*   **Blue Team Telemetry**: Displays a live dashcam feed, fused telemetry data, deviation errors, and the live anomaly status of every sensor in the suite. It also provides a dedicated panel to monitor the raw output of the Low-Level Safety Subsystem (Radar Distance and Ultrasonic Proximity).

## 5. Validation & Testing
The framework includes dynamic NPC background traffic to simulate a realistic, chaotic urban environment. It also features a custom validation script (`spawn_obstacle.py`) that instantly teleports a physical obstacle directly in front of the moving AV. This successfully proves that even during a catastrophic cyber-attack on the AI perception stack, the localized Low-Level Safety Subsystem correctly triggers collision avoidance and halts the vehicle safely.
