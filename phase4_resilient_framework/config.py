"""
config.py
---------
Configuration for Phase 4: Cyber-Resilient Framework
"""

# ---------------------------------------------------------------------------
# CARLA & VEHICLE SETTINGS
# ---------------------------------------------------------------------------
CARLA_HOST          = "127.0.0.1"
CARLA_PORT          = 2000
CARLA_TIMEOUT       = 10.0
TM_PORT             = 8000
SYNCHRONOUS_MODE    = True
FIXED_DELTA_SECONDS = 0.05       # 20 FPS simulation
TARGET_SPEED        = 30.0       # km/h

VEHICLE_BLUEPRINT_ID = "vehicle.tesla.model3"
VEHICLE_SPAWN_INDEX  = 0
ENABLE_AUTOPILOT     = True

# ---------------------------------------------------------------------------
# SPECTATOR CAMERA
# ---------------------------------------------------------------------------
ENABLE_SPECTATOR_FOLLOW = True
SPECTATOR_HEIGHT        = 10.0
SPECTATOR_DISTANCE      = 8.0

# ---------------------------------------------------------------------------
# CAMERA SENSOR SETTINGS
# ---------------------------------------------------------------------------
CAMERA_IMAGE_X      = 800
CAMERA_IMAGE_Y      = 600
CAMERA_FOV          = 90
CAMERA_SENSOR_TICK  = 0.05
CAMERA_TRANSFORM_X  = 1.5
CAMERA_TRANSFORM_Y  = 0.0
CAMERA_TRANSFORM_Z  = 1.3
CAMERA_PITCH        = -5.0

# ---------------------------------------------------------------------------
# LIDAR SENSOR SETTINGS
# ---------------------------------------------------------------------------
LIDAR_SENSOR_TICK      = 0.05
LIDAR_CHANNELS         = 32
LIDAR_RANGE            = 50.0  # meters
LIDAR_POINTS_PER_SECOND= 100000
LIDAR_ROTATION_FREQUENCY= 20.0
LIDAR_UPPER_FOV        = 15.0
LIDAR_LOWER_FOV        = -30.0

LIDAR_TRANSFORM_X      = 0.0
LIDAR_TRANSFORM_Y      = 0.0
LIDAR_TRANSFORM_Z      = 2.4

# ---------------------------------------------------------------------------
# SPOOFING SETTINGS
# ---------------------------------------------------------------------------
ENABLE_LIDAR_SPOOFING  = False
LIDAR_SPOOF_MODE       = "ghost" # 'ghost', 'shift', 'blind'
LIDAR_SPOOF_INTENSITY  = 50
LIDAR_SHIFT_X          = 5.0   # meters at intensity 50
LIDAR_SHIFT_Y          = 5.0
LIDAR_GHOST_DISTANCE   = 10.0  # meters ahead of the LiDAR

ENABLE_CAMERA_SPOOFING = False
CAMERA_SPOOF_MODE      = "blinding" # 'blinding', 'noise', 'freeze'
CAMERA_SPOOF_INTENSITY = 50

# ---------------------------------------------------------------------------
# HOTKEYS
# ---------------------------------------------------------------------------
HOTKEY_TOGGLE_LIDAR_SPOOF  = '1'
HOTKEY_TOGGLE_CAMERA_SPOOF = '2'

# ---------------------------------------------------------------------------
# GPS / GNSS / IMU SETTINGS
# ---------------------------------------------------------------------------
GNSS_SENSOR_TICK = 0.05
IMU_SENSOR_TICK  = 0.05
ENABLE_GPS_SPOOFING = False
GPS_SPOOF_MODE = "offset"
GPS_SPOOF_INTENSITY = 50

# GNSS Sensor Transform
GNSS_TRANSFORM_X = 1.0
GNSS_TRANSFORM_Y = 0.0
GNSS_TRANSFORM_Z = 2.0

# Base GNSS Noise (Clean for baseline)
GNSS_NOISE_ALT_STDDEV = 0.0
GNSS_NOISE_LAT_STDDEV = 0.0
GNSS_NOISE_LON_STDDEV = 0.0
GNSS_NOISE_ALT_BIAS   = 0.0
GNSS_NOISE_LAT_BIAS   = 0.0
GNSS_NOISE_LON_BIAS   = 0.0

# Base attack values (can be scaled by intensity from dashboard)
LATITUDE_OFFSET = 0.0001
LONGITUDE_OFFSET = 0.0001
DRIFT_PER_TICK = 0.00001
NOISE_STDDEV = 0.00005

# ---------------------------------------------------------------------------
# RADAR
# ---------------------------------------------------------------------------
RADAR_TRANSFORM_X = 2.5   # front bumper
RADAR_TRANSFORM_Z = 0.5

# ---------------------------------------------------------------------------
# DETECTION THRESHOLDS (resilience_engine.py)
# ---------------------------------------------------------------------------
GPS_MAX_ERROR_M            = 1.5   # GPS movement against dead reckoning over one second
LIDAR_MIN_POINT_RATIO      = 0.7   # share of the usual point count
LIDAR_MAX_IMPOSSIBLE_RATIO = 0.01  # share of points outside the beam angles
GHOST_MIN_GAP_M            = 3.0   # LiDAR obstacle this much closer than the radar's
CAMERA_MAX_WHITE_RATIO     = 0.10
CAMERA_MAX_PIXEL_NOISE     = 8     # median difference between neighbouring pixels
