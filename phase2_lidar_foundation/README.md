# Phase 1 — GPS Sensor Foundation

**Project:** Cyber Attacks on Autonomous Systems: Building a Cyber-Resilient Framework Against Sensor Spoofing and Adversarial Attacks  
**Simulator:** CARLA 0.9.15  
**Phase goal:** Understand how GPS data is generated, accessed, logged, and managed inside CARLA — before any attacks are introduced.

---

## What This Phase Does

- Connects Python to a running CARLA server
- Spawns a **Tesla Model 3** ego vehicle
- Attaches a **GNSS (GPS) sensor** to the vehicle
- Streams live **latitude, longitude, and altitude** readings at 20 Hz
- Displays readings continuously in the terminal
- Saves every reading to a **timestamped CSV file**
- Destroys all actors cleanly on exit (Ctrl+C or after MAX\_TICKS)

No attacks, no noise, no spoofing. This is the clean baseline.

---

## Project Structure

```
phase1_gps_foundation/
│
├── main.py                  # Entry point — orchestrates all modules
├── config.py                # Single source of truth for all settings
│
├── sensors/
│   ├── __init__.py
│   └── lidar_sensor.py       # LIDAR sensor attach, callback, thread-safe data
│
└── data/
    └── lidar_stats.csv       # Generated at runtime — not committed to git
```

---

## Prerequisites

| Requirement | Version |
|---|---|
| CARLA Simulator | 0.9.15 |
| Python | 3.10 or 3.11 |
| CARLA Python API (.whl) | Bundled with CARLA |

---

## Setup

### 1. Install the CARLA Python API

The `carla` package is **not on PyPI**. Install the `.whl` that ships with your CARLA installation:

```bash
pip install "<CARLA_ROOT>/PythonAPI/carla/dist/carla-0.9.15-cp310-cp310-win_amd64.whl"
```

Replace `cp310` with your Python version (`cp311` for Python 3.11, etc.).  
Replace `win_amd64` with `linux_x86_64` on Linux.

### 2. Install project dependencies

Since dependencies are shared across phases, use the root virtual environment:

```bash
cd ..
python -m venv venv
.\venv\Scripts\Activate
pip install -r requirements.txt
```

---

## Running

### Step 1 — Start the CARLA server

Open a terminal and launch CARLA (adjust path to your installation):

```bash
# Windows
"C:\CARLA_0.9.15\CarlaUE4.exe" -quality-level=Low

# Linux
./CarlaUE4.sh -quality-level=Low
```

Wait for the Unreal Engine window to fully load before running the Python script.

### Step 2 — Run the simulation

Open a second terminal inside the project directory:

```bash
cd phase1_gps_foundation
python main.py
```

### Expected terminal output

```
=================================================================
  Phase 1: GPS Sensor Foundation
  Cyber-Resilient Framework — CARLA 0.9.15
=================================================================
[CarlaClient] Connecting to 127.0.0.1:2000 ...
[CarlaClient] Connected. Map: /Game/Carla/Maps/Town01
[CarlaClient] World settings applied. Mode=SYNCHRONOUS, FixedDelta=0.05s (20 Hz)
[DataLogger] Log file opened: ...\data\gps_readings.csv
[VehicleManager] Spawning at spawn point index 0 ...
[VehicleManager] Tesla Model 3 spawned. Actor ID: 42
[GNSSSensor] Blueprint configured. tick=0.05s, noise_stddev=(alt=0.0, lat=0.0, lon=0.0)
[GNSSSensor] Sensor spawned. Actor ID: 43
[GNSSSensor] Listening for GNSS data ...

=================================================================
  Simulation running. Logging to: ...\data\gps_readings.csv
  Ticks: 2000  (20 Hz)
  Press Ctrl+C to stop gracefully.
=================================================================

    Sim Time        Latitude       Longitude     Altitude
---------------------------------------------------------
      1.000s   -0.0001423°    0.0002841°    178.123 m
      2.000s   -0.0001423°    0.0002841°    178.123 m
      ...
```

### Stop early

Press `Ctrl+C` at any time. All actors are destroyed and settings restored before exit.

---

## Output CSV

Every GPS reading is saved to `data/gps_readings.csv`:

```
timestamp_s,wall_clock_utc,latitude_deg,longitude_deg,altitude_m
0.050000,2025-03-15T14:32:01.123456,-0.0001423,0.0002841,178.123
0.100000,2025-03-15T14:32:01.173821,-0.0001423,0.0002841,178.123
...
```

| Column | Type | Description |
|---|---|---|
| `timestamp_s` | float | Elapsed simulation time in seconds |
| `wall_clock_utc` | ISO-8601 datetime | Real UTC time the reading was captured |
| `latitude_deg` | float | WGS-84 latitude in decimal degrees |
| `longitude_deg` | float | WGS-84 longitude in decimal degrees |
| `altitude_m` | float | Altitude in metres above WGS-84 ellipsoid |

---

## Configuration Reference (`config.py`)

All tunable parameters live in `config.py`. No other file needs editing for common changes.

| Parameter | Default | Description |
|---|---|---|
| `CARLA_HOST` | `127.0.0.1` | IP of the CARLA server |
| `CARLA_PORT` | `2000` | TCP port |
| `CARLA_TIMEOUT` | `10.0` | Server response timeout (seconds) |
| `SYNCHRONOUS_MODE` | `True` | Tick-controlled deterministic simulation |
| `FIXED_DELTA_SECONDS` | `0.05` | Simulated time per tick (20 Hz) |
| `VEHICLE_BLUEPRINT_ID` | `vehicle.tesla.model3` | CARLA blueprint ID |
| `VEHICLE_SPAWN_INDEX` | `0` | Index into map's spawn point list |
| `GNSS_SENSOR_TICK` | `0.05` | GPS reading interval (seconds) |
| `GNSS_NOISE_*_STDDEV` | `0.0` | Gaussian noise standard deviation |
| `GNSS_NOISE_*_BIAS` | `0.0` | Constant offset (systematic error) |
| `GPS_CSV_FILENAME` | `gps_readings.csv` | Output file name |
| `MAX_TICKS` *(main.py)* | `2000` | Auto-stop after N ticks (None = infinite) |

---

## GNSS Sensor Attributes — Full Reference

These attributes are set on the `sensor.other.gnss` blueprint in `gnss_sensor.py`.

### `sensor_tick`
How frequently the sensor fires a callback, in seconds.  
`0.05` = every simulation tick at 20 Hz.  
Real GPS receivers run at 1–10 Hz; 20 Hz gives maximum data density for experiments.

### `noise_lat_stddev` / `noise_lon_stddev` / `noise_alt_stddev`
Standard deviation of zero-mean **Gaussian noise** added to each axis.  
Gaussian noise models real-world GPS degradation: atmospheric interference, multipath reflection, receiver electronics.  
Units: degrees for lat/lon, metres for altitude.  
Phase 1: all `0.0` (no noise) → clean baseline.

### `noise_lat_bias` / `noise_lon_bias` / `noise_alt_bias`
**Constant offset** added to every reading on top of the noise.  
Bias simulates a permanently miscalibrated receiver.  
This is also the lever for GPS spoofing in Phase 2+: inject a growing bias to gradually steer the vehicle toward a false location.  
Phase 1: all `0.0` (no bias).

---

## Architecture Notes

### Why synchronous mode?
In asynchronous mode the CARLA server ticks at its own pace. Sensor callbacks arrive at unpredictable times and may not correspond to the same simulation step. Synchronous mode makes every tick deterministic: sensor data is guaranteed to be consistent with the physics state at that exact instant. This is essential for reproducible attack experiments.

### Why thread-safe data sharing?
CARLA fires sensor callbacks from a background C++ thread. The main loop reads that data from the Python main thread. Without a `threading.Lock`, both threads could access the same `GNSSReading` object simultaneously, producing corrupted data — a classic race condition. Every shared-state read and write in this project is protected by a lock.

### Why flush after every CSV row?
At 20 Hz the flush overhead is negligible (microseconds). The benefit is that all data is safely on disk even if the Python process crashes mid-experiment. In a cybersecurity lab, you never want to lose attack data because of an unhandled exception.

---

## Module Dependency Graph

```
main.py
  ├── config.py                (read by all modules)
  ├── common/core/carla_client.py     (provides world)
  ├── common/core/vehicle_manager.py  (provides vehicle actor)
  ├── sensors/lidar_sensor.py         (attaches to vehicle, fires callbacks)
  │       └── LIDARReading            (dataclass passed to logger)
  └── common/data_logging/lidar_logger.py (receives LIDARReading, writes CSV)
```

No circular dependencies. Each module depends only on modules below it in this tree.

---

## Next Phases (Planned)

| Phase | Title | Status |
|---|---|---|
| **1** | GPS Sensor Foundation | ✅ Complete |
| **2** | GPS Spoofing Attack | ⏳ Pending confirmation |
| **3** | LiDAR Sensor Foundation | ⏳ Planned |
| **4** | Adversarial Point Cloud Attack | ⏳ Planned |
| **5** | Detection & Resilience Framework | ⏳ Planned |

---

## Author

Final-Year Cybersecurity Project  
CARLA 0.9.15 · Python 3.10+
