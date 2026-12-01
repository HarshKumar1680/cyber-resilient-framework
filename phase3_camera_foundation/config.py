"""
config.py
---------
Configuration for Phase 3: Camera Foundation & Spoofing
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
VEHICLE_SPAWN_INDEX  = 0         # Start at town spawn 0
ENABLE_AUTOPILOT     = True      # Let Traffic Manager drive

# ---------------------------------------------------------------------------
# CAMERA SENSOR SETTINGS
# ---------------------------------------------------------------------------
CAMERA_IMAGE_X      = 800
CAMERA_IMAGE_Y      = 600
CAMERA_FOV          = 90
CAMERA_SENSOR_TICK  = 0.05       # 20 Hz
# Positioned at the dashboard/windshield looking forward
CAMERA_TRANSFORM_X  = 1.5
CAMERA_TRANSFORM_Y  = 0.0
CAMERA_TRANSFORM_Z  = 1.3
CAMERA_PITCH        = -5.0

# ---------------------------------------------------------------------------
# SPOOFING SETTINGS
# ---------------------------------------------------------------------------
ENABLE_CAMERA_SPOOFING = False
CAMERA_SPOOF_MODE      = "blinding"  # 'blinding', 'noise', 'freeze'

# ---------------------------------------------------------------------------
# SPECTATOR CAMERA
# ---------------------------------------------------------------------------
ENABLE_SPECTATOR_FOLLOW = True
SPECTATOR_HEIGHT        = 10.0
SPECTATOR_DISTANCE      = 8.0

# ---------------------------------------------------------------------------
# HOTKEYS
# ---------------------------------------------------------------------------
HOTKEY_TOGGLE_SPOOFING = 's'
HOTKEY_CYCLE_MODE      = 'm'
