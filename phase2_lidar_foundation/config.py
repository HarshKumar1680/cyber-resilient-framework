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
# LIDAR SENSOR
# ---------------------------------------------------------------------------
LIDAR_SENSOR_TICK: float      = 0.05
LIDAR_CHANNELS: int           = 32
LIDAR_RANGE: float            = 50.0  # meters
LIDAR_POINTS_PER_SECOND: int  = 100000
LIDAR_ROTATION_FREQUENCY: float = 20.0
LIDAR_UPPER_FOV: float        = 15.0
LIDAR_LOWER_FOV: float        = -30.0

LIDAR_TRANSFORM_X: float      = 0.0
LIDAR_TRANSFORM_Y: float      = 0.0
LIDAR_TRANSFORM_Z: float      = 2.4  # usually on top of the car

# ---------------------------------------------------------------------------
# LIDAR SPOOFING
# ---------------------------------------------------------------------------
ENABLE_LIDAR_SPOOFING: bool = False   # Master switch

# LIDAR_SPOOF_MODE selects the active attack when spoofing is enabled:
#   "shift" - constant x/y/z displacement to all points
#   "ghost" - adds fake points in front of vehicle
#   "blind" - removes points within a radius
LIDAR_SPOOF_MODE: str = "shift"

SHIFT_X: float = 5.0
SHIFT_Y: float = 5.0
SHIFT_Z: float = 0.0
GHOST_DISTANCE: float = 10.0 # meters ahead
BLIND_RADIUS: float = 15.0 # meters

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
LIDAR_CSV_FILENAME: str = "lidar_stats.csv"
CSV_HEADERS: list[str] = [
    "timestamp_s",
    "wall_clock_utc",
    "original_points",
    "spoofed_points",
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
