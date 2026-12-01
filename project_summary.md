# Project Title: Cyber attacks on autonomous Systems like Vehical/Drones: Build up a cyber resilient framework for sensors spoofing and adversere attacks against automous vehicle/drones

*(Note: While the official project title encompasses both autonomous systems like vehicles and drones, our specific implementation and research focus is centered entirely on Autonomous Vehicles.)*

**Project Team Members:**
- **[Your Name]** - Reg No: **[12345678]**
- **[Jane Doe]** - Reg No: **[87654321]**
- **[John Smith]** - Reg No: **[11223344]**
- **[Emily Chen]** - Reg No: **[99887766]**

## Project Summary: Insights and Future Scope

This document provides a detailed overview of the Cyber-Resilient Multi-Sensor Spoofing-Detection Framework, addressing key questions regarding its motivation, goals, architecture, and future trajectory.

### 1. Why we choose this project
Autonomous Vehicles (AVs) heavily rely on complex sensor suites—such as GPS, LiDAR, and RGB Cameras—for high-level perception and decision-making. However, these external sensors present a massive attack surface for malicious actors capable of executing remote, contactless cyber-physical attacks (e.g., GPS spoofing, LiDAR ghost injection, laser blinding). Traditional systems often focus on "fail-safe" mechanisms (e.g., shutting down on error), which can be catastrophic at high speeds. We chose this project to address the critical need for **cyber-resilience**—shifting the paradigm to a "fail-operational" state where the vehicle retains enough control to navigate to safety even when under active attack.

### 2. What we want to achieve
Our primary objectives are two-fold:
- **Simulate Advanced Threats:** Systematically execute multi-modal sensor spoofing attacks against an AV in a realistic traffic environment using the CARLA Simulator.
- **Demonstrate Cyber-Resilience:** Implement a novel "Resilience Engine" that uses sensor fusion, un-spoofable internal anchors (like the IMU), and localized physical fail-safes (Radar/Ultrasonics) to detect attacks in real-time and execute a fail-operational Minimum Risk Maneuver (MRM), such as safely pulling over to the leftmost lane.

### 3. What work has been done in this field
Historically, automotive security focused on network-level intrusions (e.g., CAN bus injection) or isolated sensor attacks in a lab environment. Traditional safety standards (like ISO 26262) focus on random hardware faults rather than malicious, coordinated cyber-physical spoofing. While research exists on sensor fusion for anomaly detection, comprehensive frameworks that simulate multi-sensor attacks *and* provide a deterministic fail-operational response (MRM) within a high-fidelity 3D simulation like CARLA are still emerging. This project bridges the gap by providing a full-stack, end-to-end testing ground for AV cyber-resilience.

### 4. What is the architecture we use
The framework is built on the **CARLA Simulator (0.9.16)** and utilizes a robust, multi-layered architecture:
- **Simulation Layer:** CARLA provides the 3D physics environment, NPC traffic, and raw sensor data generation (GPS, LiDAR, Camera, IMU, Radar).
- **Attack Injection Layer:** Python-based scripts simulate specific spoofing vectors (GPS drift, LiDAR ghost injection, Camera blinding).
- **Cyber-Resilience Engine:** The core decision-making unit. It uses the Inertial Measurement Unit (IMU) as an "Anchor of Trust" to validate external sensors mathematically. 
- **Low-Level Safety Subsystem:** A localized fail-safe utilizing Front Bumper Radar and Ultrasonic sensors for immediate collision avoidance, bypassing compromised high-level AI perception networks.
- **VSOC Command Center:** A Flask-based web dashboard (using Vanilla CSS/JS) serving as the control interface. It features "Red Team" attack controls and "Blue Team" live telemetry monitoring.

### 5. What are the challenges we face
- **Complex Simulation Sync:** Synchronizing multi-modal sensor data streams in real-time within the CARLA simulator without introducing artificial latency.
- **Robust Sensor Fusion Logic:** Developing mathematical thresholds that accurately distinguish between legitimate environmental anomalies (e.g., harsh braking, potholes) and sophisticated spoofing attacks without triggering false positives.
- **Deterministic Evasive Actions:** Ensuring the Minimum Risk Maneuver (MRM) logic gracefully controls vehicle deceleration and lane changing in chaotic, dynamic NPC traffic during an active attack.
- **Attack Modeling Realism:** Ensuring the simulated attacks (like manipulating point clouds for LiDAR ghosts) accurately reflect real-world physical attack characteristics.

### 6. What is the future scope of this project
- **Hardware-in-the-Loop (HIL):** Porting the Resilience Engine to run on physical automotive-grade embedded hardware (e.g., NVIDIA Jetson) connected to real-world physical sensors.
- **AI-Driven Anomaly Detection:** Integrating Machine Learning models (e.g., autoencoders or LSTMs) into the Resilience Engine to detect zero-day or highly subtle, coordinated spoofing attacks that might bypass standard deterministic threshold logic.
- **V2X Integration:** Expanding the threat model to include Vehicle-to-Everything (V2X) communication attacks and leveraging fleet-wide data sharing for collaborative resilient responses.
- **Advanced Evasive Maneuvers:** Upgrading the MRM logic to handle highly complex intersections and highway-speed evasive routing using real-time path planning.
