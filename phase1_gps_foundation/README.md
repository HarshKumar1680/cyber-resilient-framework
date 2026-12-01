# Phase 1 — GPS Sensor Foundation & Spoofing Demo

**Project:** Cyber Attacks on Autonomous Systems: Building a Cyber-Resilient Framework Against Sensor Spoofing and Adversarial Attacks  
**Simulator:** CARLA 0.9.16 (Python 3.12)  
**Phase goal:** Stream genuine GNSS (GPS) telemetry in CARLA, log baseline vs. spoofed readings to CSV, and simulate live GPS spoofing attacks (`offset`, `drift`, `noise`) with 3D debug markers.

---

## What This Phase Does

- Connects Python to a running CARLA 0.9.16 server (port `2000`)
- Spawns a **Tesla Model 3** ego vehicle under Traffic Manager autopilot (port `8050`)
- Attaches a **GNSS (GPS) sensor** (`sensor.other.gnss`) streaming at 20 Hz
- Applies configurable software-defined GPS spoofing (`offset`, `drift`, `noise`) via `GPSSpoofer`
- Draws real-time **Blue** (ground truth) and **Red** (spoofed) 3D trail markers in CARLA
- Displays live telemetry in a Rich terminal dashboard with interactive hotkeys
- Logs both original and spoofed coordinates to CSV via `common/data_logging/gps_logger.py`
- Restores CARLA world settings and destroys all actors cleanly on exit (`Ctrl+C`)

---

## Project Structure

```
phase1_gps_foundation/
│
├── main.py                  # Entry point — live GPS spoofing demo & Rich UI
├── config.py                # Single source of truth for all settings
│
└── sensors/
    ├── __init__.py
    ├── gnss_sensor.py       # GNSS sensor attach, callback, thread-safe data
    └── gps_spoofer.py       # Offset, drift, and Gaussian noise spoofers
```

---

## Setup & Running

Use the shared virtual environment from the **repository root** (see the root [README.md](../README.md)):

1. Start CARLA 0.9.16 (`CarlaUE4.exe`) on port `2000`.
2. Activate the root virtual environment and ensure `pip install -e .` has been run.
3. Run Phase 1:

```bash
cd phase1_gps_foundation
python main.py
```

### Live Terminal Hotkeys
- `s` — Toggle GPS spoofing ON / OFF
- `m` — Cycle spoofing mode (`offset` → `drift` → `noise`)
- `+` / `-` — Scale attack intensity up or down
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
| `VEHICLE_BLUEPRINT_ID` | `vehicle.tesla.model3` | Ego vehicle blueprint |
| `VEHICLE_SPAWN_INDEX` | `105` | Preferred spawn point index |
| `TARGET_SPEED` | `30.0` | Target speed in km/h |
| `ENABLE_GPS_SPOOFING` | `False` | Initial spoofing master switch |
| `GPS_SPOOF_MODE` | `offset` | Active attack mode (`offset`, `drift`, `noise`) |
| `LATITUDE_OFFSET` / `LONGITUDE_OFFSET` | `0.0001` | Constant offset in degrees |
| `DRIFT_PER_TICK` | `0.0000005` | Cumulative drift per tick in degrees |
| `NOISE_STDDEV` | `0.00005` | Gaussian noise 1-sigma in degrees |
| `GPS_CSV_FILENAME` | `gps_readings.csv` | Output log file name (written under `common/data/`) |
