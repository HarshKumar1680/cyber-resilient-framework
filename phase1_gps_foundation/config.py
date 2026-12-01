# config.py
# Central configuration. Single source of truth for all settings.
# No magic numbers in any other file.

# ---------------------------------------------------------------------------
# CARLA SERVER
# ---------------------------------------------------------------------------
CARLA_HOST: str   = "127.0.0.1"
CARLA_PORT: int   = 2000
CARLA_TIMEOUT: float = 10.0

# ---------------------------------------------------------------------------
# SIMULATION
# ---------------------------------------------------------------------------
SYNCHRONOUS_MODE: bool    = True
FIXED_DELTA_SECONDS: float = 0.05   # 20 Hz

# ---------------------------------------------------------------------------
# VEHICLE
# ---------------------------------------------------------------------------
VEHICLE_BLUEPRINT_ID: str = "vehicle.tesla.model3"
VEHICLE_SPAWN_INDEX: int  = 105       # Changed from 0 to avoid parking spots in Town10HD

# ---------------------------------------------------------------------------
# AUTOPILOT / TRAFFIC MANAGER
# ---------------------------------------------------------------------------
ENABLE_AUTOPILOT: bool = True
TARGET_SPEED: float    = 30.0       # km/h target speed via Traffic Manager
TM_PORT: int           = 8050       # Changed to 8050 to avoid ghost TM from previous crashes

# ---------------------------------------------------------------------------
# GNSS SENSOR
# ---------------------------------------------------------------------------
GNSS_SENSOR_TICK: float      = 0.05
GNSS_NOISE_ALT_STDDEV: float = 0.0
GNSS_NOISE_LAT_STDDEV: float = 0.0
GNSS_NOISE_LON_STDDEV: float = 0.0
GNSS_NOISE_ALT_BIAS: float   = 0.0
GNSS_NOISE_LAT_BIAS: float   = 0.0
GNSS_NOISE_LON_BIAS: float   = 0.0
GNSS_TRANSFORM_X: float      = 0.0
GNSS_TRANSFORM_Y: float      = 0.0
GNSS_TRANSFORM_Z: float      = 0.0

# ---------------------------------------------------------------------------
# GPS SPOOFING
# ---------------------------------------------------------------------------
ENABLE_GPS_SPOOFING: bool = False   # Master switch

# GPS_SPOOF_MODE selects the active attack when spoofing is enabled:
#   "offset" - constant lat/lon displacement every reading
#   "drift"  - offset grows by DRIFT_PER_TICK each tick (gradual deviation)
#   "noise"  - zero-mean Gaussian noise with stddev NOISE_STDDEV
GPS_SPOOF_MODE: str = "offset"

LATITUDE_OFFSET: float  = 0.0001    # degrees (~11 m per 0.0001 deg)
LONGITUDE_OFFSET: float = 0.0001    # degrees (~8.5 m per 0.0001 deg)
DRIFT_PER_TICK: float   = 0.0000005 # degrees added per tick (~1m drift per second at 20Hz)
NOISE_STDDEV: float     = 0.00005   # 1-sigma noise in degrees (~5m scatter)

# ---------------------------------------------------------------------------
# SPECTATOR CAMERA
# ---------------------------------------------------------------------------
ENABLE_SPECTATOR_FOLLOW: bool = True
SPECTATOR_HEIGHT: float       = 10.0   # metres above vehicle
SPECTATOR_DISTANCE: float     = 8.0    # metres behind vehicle

# ---------------------------------------------------------------------------
# CSV LOGGING
# ---------------------------------------------------------------------------
DATA_OUTPUT_DIR: str  = "data"
GPS_CSV_FILENAME: str = "gps_readings.csv"
CSV_HEADERS: list[str] = [
    "timestamp_s",
    "wall_clock_utc",
    "original_latitude",
    "original_longitude",
    "original_altitude",
    "spoofed_latitude",
    "spoofed_longitude",
    "spoofed_altitude",
    "spoofing_enabled",
    "spoofing_mode",
]

# ---------------------------------------------------------------------------
# LIVE DEMO / DASHBOARD
# ---------------------------------------------------------------------------
DASHBOARD_REFRESH_HZ: float = 4.0
MARKER_LIFETIME_SECONDS: float = 3.0
MARKER_COLOR_REAL: tuple[int, int, int]    = (0, 0, 255)     # Blue
MARKER_COLOR_SPOOFED: tuple[int, int, int] = (255, 0, 0)     # Red

# Hotkeys
HOTKEY_TOGGLE_SPOOFING: str = 's'
HOTKEY_CYCLE_MODE: str      = 'm'
HOTKEY_INC_INTENSITY: str   = '+'
HOTKEY_DEC_INTENSITY: str   = '-'
