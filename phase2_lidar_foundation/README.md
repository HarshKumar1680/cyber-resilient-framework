# Phase 2 — LiDAR Foundation & Point Cloud Attacks

**Project:** Cyber Attacks on Autonomous Systems: Building a Cyber-Resilient Framework Against Sensor Spoofing and Adversarial Attacks  
**Simulator:** CARLA 0.9.16 (Python 3.12)  
**Phase goal:** Stream 3D ray-cast LiDAR point clouds in CARLA, log original vs. spoofed point statistics to CSV, and demonstrate vehicle reaction to LiDAR spoofing attacks (`shift`, `ghost`, `blind`).

---

## What This Phase Does

- Connects Python to a running CARLA 0.9.16 server (port `2000`)
- Spawns a **Tesla Model 3** ego vehicle under Traffic Manager autopilot (port `8050`)
- Attaches a **32-channel LiDAR sensor** (`sensor.lidar.ray_cast`) running at 20 Hz (`50 m` range, `100,000` points/sec)
- Applies configurable point-cloud spoofing via `LIDARSpoofer`:
  - `shift` — Displaces perceived obstacle geometry (demonstrates vehicle veering left)
  - `ghost` — Injects a phantom obstacle 10 m ahead (triggers AEB emergency braking and draws a red 3D bounding box)
  - `blind` — Drops point returns (triggers an emergency safe halt)
- Displays live point counts and attack status in a Rich terminal dashboard
- Logs point-cloud telemetry to CSV via `common/data_logging/lidar_logger.py`
- Restores CARLA world settings and destroys all actors cleanly on exit (`Ctrl+C`)

---

## Project Structure

```
phase2_lidar_foundation/
│
├── main.py                  # Entry point — live LiDAR spoofing demo & Rich UI
├── config.py                # Single source of truth for all settings
│
└── sensors/
    ├── __init__.py
    ├── lidar_sensor.py      # LiDAR sensor attach, callback, thread-safe data
    └── lidar_spoofer.py     # Shift, ghost, and blind spoofing modes
```

---

## Setup & Running

Use the shared virtual environment from the **repository root** (see the root [README.md](../README.md)):

1. Start CARLA 0.9.16 (`CarlaUE4.exe`) on port `2000`.
2. Activate the root virtual environment and ensure `pip install -e .` has been run.
3. Run Phase 2:

```bash
cd phase2_lidar_foundation
python main.py
```

### Live Terminal Hotkeys
- `s` — Toggle LiDAR spoofing ON / OFF
- `m` — Cycle spoofing mode (`shift` → `ghost` → `blind`)
- `Ctrl+C` — Stop cleanly and restore CARLA settings

---

## Configuration Reference (`config.py`)

| Parameter | Default | Description |
|---|---|---|
| `CARLA_HOST` | `127.0.0.1` | IP of the CARLA server |
| `CARLA_PORT` | `2000` | CARLA RPC port |
| `TM_PORT` | `8050` | Traffic Manager port |
| `SYNCHRONOUS_MODE` | `True` | Tick-controlled deterministic simulation |
| `FIXED_DELTA_SECONDS` | `0.05` | Simulated time per tick (20 Hz) |
| `LIDAR_CHANNELS` | `32` | Number of vertical laser channels |
| `LIDAR_RANGE` | `50.0` | Detection range in metres |
| `LIDAR_POINTS_PER_SECOND` | `100000` | Point cloud density |
| `ENABLE_LIDAR_SPOOFING` | `False` | Initial spoofing master switch |
| `LIDAR_SPOOF_MODE` | `shift` | Active attack mode (`shift`, `ghost`, `blind`) |
| `GHOST_DISTANCE` | `10.0` | Distance ahead for ghost obstacle (metres) |
| `LIDAR_CSV_FILENAME` | `lidar_stats.csv` | Output log file name (written under `common/data/`) |
