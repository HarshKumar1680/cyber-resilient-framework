"""
gnss_sensor.py
--------------
Responsible for ONE thing only: attaching a GNSS (GPS) sensor to the ego
vehicle, receiving its data stream, and making each reading available to
the rest of the application.

What is GNSS in CARLA?
    CARLA models a real-world GNSS (Global Navigation Satellite System)
    receiver. It is exposed as the blueprint 'sensor.other.gnss'.
    On every simulation tick it fires a callback containing:
        - latitude   (decimal degrees, WGS-84 geodetic datum)
        - longitude  (decimal degrees, WGS-84 geodetic datum)
        - altitude   (metres above the WGS-84 ellipsoid)
        - timestamp  (elapsed simulation time in seconds)

    The sensor can also simulate noise and bias (miscalibration), which
    we will exploit in later attack phases.

Callback architecture:
    CARLA sensors are event-driven. You register a Python function (callback)
    with sensor.listen(callback). CARLA calls that function in a background
    thread every time new data is ready. The callback must be fast and
    thread-safe — heavy processing should NOT happen inside it.

    Here we use a threading.Lock to protect shared data between the CARLA
    background thread (writer) and the main thread (reader).

Phase 1 scope:
    No noise, no bias, no attacks. We establish the clean baseline signal.
"""

import threading          # For Lock — protects shared data between threads.
import datetime           # For attaching a real wall-clock UTC time to each reading.
from dataclasses import dataclass   # Clean, typed data container for one GPS reading.
from typing import Callable, Optional

import carla              # Official CARLA Python API.
import config             # Central project configuration.


# ---------------------------------------------------------------------------
# DATA CONTAINER
# ---------------------------------------------------------------------------

@dataclass
class GNSSReading:
    """
    Immutable snapshot of a single GNSS measurement.

    Using a dataclass instead of a plain dict gives us:
        - Named attributes (reading.latitude instead of reading['latitude']).
        - Type hints for IDE auto-complete and static analysis.
        - A free __repr__ for clean print() output.
        - Easy extensibility: later phases add spoofed_latitude, etc.

    Fields:
        timestamp_s     -- Elapsed simulation time in seconds (from CARLA clock).
                           This is NOT wall-clock time. It advances at a rate
                           controlled by FIXED_DELTA_SECONDS in synchronous mode.
        wall_clock_utc  -- Real-world UTC datetime when the callback fired.
                           Useful for correlating CARLA data with external logs.
        latitude_deg    -- Latitude in decimal degrees (WGS-84).
                           Positive = North, Negative = South.
                           Range: -90.0 to +90.0
        longitude_deg   -- Longitude in decimal degrees (WGS-84).
                           Positive = East, Negative = West.
                           Range: -180.0 to +180.0
        altitude_m      -- Altitude in metres above the WGS-84 reference ellipsoid.
                           Note: this is NOT height above sea level (MSL), though
                           in flat simulation maps the difference is negligible.
    """
    timestamp_s:    float
    wall_clock_utc: datetime.datetime
    latitude_deg:   float
    longitude_deg:  float
    altitude_m:     float

    def __str__(self) -> str:
        """Human-readable single-line representation for terminal display."""
        return (
            f"[t={self.timestamp_s:10.3f}s | UTC={self.wall_clock_utc.strftime('%H:%M:%S.%f')[:-3]}] "
            f"Lat={self.latitude_deg:>12.7f}°  "
            f"Lon={self.longitude_deg:>12.7f}°  "
            f"Alt={self.altitude_m:>8.3f}m"
        )


# ---------------------------------------------------------------------------
# GNSS SENSOR CLASS
# ---------------------------------------------------------------------------

class GNSSSensor:
    """
    Attaches a CARLA GNSS sensor to a vehicle and exposes its readings.

    This class encapsulates:
        1. Blueprint configuration  (sensor attributes / noise model)
        2. Sensor spawning          (attaching to vehicle with a transform)
        3. Callback registration    (sensor.listen)
        4. Thread-safe data sharing (Lock + latest_reading property)
        5. Optional subscriber hook (on_reading callback for DataLogger)
        6. Clean destruction        (sensor.stop + sensor.destroy)

    Usage pattern (see main.py):
        gnss = GNSSSensor(world, vehicle)
        gnss.start(on_reading=logger.write)
        # ... simulation loop ...
        gnss.destroy()
    """

    def __init__(self, world: carla.World, vehicle: carla.Actor) -> None:
        """
        Store references needed for sensor setup.

        Args:
            world:   The active CARLA world (needed for blueprint library).
            vehicle: The spawned ego vehicle actor (sensor attaches to this).
        """
        self._world: carla.World   = world
        self._vehicle: carla.Actor = vehicle

        # The CARLA sensor actor. None until start() is called.
        self._sensor: carla.Actor | None = None

        # The most recently received GPS reading, shared between threads.
        # Protected by _lock so the main thread can safely read it while
        # the CARLA background thread may be writing it.
        self._latest_reading: Optional[GNSSReading] = None

        # A re-entrant mutex (mutual exclusion lock) for thread safety.
        # The CARLA callback thread writes _latest_reading.
        # The main thread reads _latest_reading.
        # Without this lock, you risk reading a partially-written object —
        # a classic race condition.
        self._lock: threading.Lock = threading.Lock()

        # Optional external callback — called on every new reading.
        # In Phase 1 this will be DataLogger.write so readings are saved
        # to CSV automatically without the main loop needing to poll.
        self._on_reading: Optional[Callable[[GNSSReading], None]] = None

    # ------------------------------------------------------------------
    # PUBLIC INTERFACE
    # ------------------------------------------------------------------

    def start(self, on_reading: Optional[Callable[[GNSSReading], None]] = None) -> None:
        """
        Configure, spawn, and start listening to the GNSS sensor.

        Args:
            on_reading: Optional callback invoked with a GNSSReading object
                        every time new data arrives. Pass DataLogger.write
                        here to auto-log every reading.

        Steps:
            1. Look up the GNSS blueprint.
            2. Set all sensor attributes from config.
            3. Build the attachment transform (position on the vehicle).
            4. Spawn the sensor attached to the vehicle.
            5. Register the data callback with sensor.listen().
        """
        self._on_reading = on_reading

        # ----------------------------------------------------------------
        # Step 1 — Blueprint lookup
        # ----------------------------------------------------------------
        # 'sensor.other.gnss' is the exact CARLA blueprint ID for GPS/GNSS.
        # 'sensor.other.*' is CARLA's namespace for non-camera, non-lidar
        # sensors (IMU, GNSS, radar, collision detector, etc.).
        bp_library = self._world.get_blueprint_library()
        gnss_bp = bp_library.find("sensor.other.gnss")

        if gnss_bp is None:
            raise RuntimeError(
                "[GNSSSensor] 'sensor.other.gnss' blueprint not found. "
                "Ensure your CARLA version is 0.9.x."
            )

        # ----------------------------------------------------------------
        # Step 2 — Configure sensor attributes
        # ----------------------------------------------------------------
        # Each attribute maps to a physical property of a real GPS receiver.
        # All values come from config.py so they are easy to change later.

        # --- sensor_tick ---------------------------------------------------
        # How often the sensor fires its callback (seconds between readings).
        # Setting it equal to FIXED_DELTA_SECONDS (0.05 s) means we get
        # exactly one GPS reading per simulation tick — maximum resolution.
        # Real GPS units produce 1–10 readings/second; 20 Hz is fine for sim.
        gnss_bp.set_attribute("sensor_tick", str(config.GNSS_SENSOR_TICK))

        # --- noise_alt_stddev / noise_lat_stddev / noise_lon_stddev --------
        # Standard deviation of zero-mean Gaussian (normal) noise added to
        # altitude / latitude / longitude respectively.
        # Gaussian noise models the random fluctuation of a real receiver's
        # output caused by atmospheric interference, multipath reflections,
        # and receiver electronics.
        # Units: metres for altitude, decimal degrees for lat/lon.
        # Phase 1: all set to 0.0 → perfectly clean signal.
        # Phase 2+: increase these to simulate a degraded environment.
        gnss_bp.set_attribute("noise_alt_stddev", str(config.GNSS_NOISE_ALT_STDDEV))
        gnss_bp.set_attribute("noise_lat_stddev", str(config.GNSS_NOISE_LAT_STDDEV))
        gnss_bp.set_attribute("noise_lon_stddev", str(config.GNSS_NOISE_LON_STDDEV))

        # --- noise_alt_bias / noise_lat_bias / noise_lon_bias --------------
        # Constant offset added to every reading on top of the random noise.
        # Bias models a systematic error — e.g. a receiver that always reads
        # 5 m higher than reality because it was poorly calibrated.
        # In GPS spoofing attacks, we can inject a deliberate bias to steer
        # the vehicle toward a false location. We will do this in Phase 2+.
        # Phase 1: all 0.0 → no bias, perfectly accurate receiver.
        gnss_bp.set_attribute("noise_alt_bias", str(config.GNSS_NOISE_ALT_BIAS))
        gnss_bp.set_attribute("noise_lat_bias", str(config.GNSS_NOISE_LAT_BIAS))
        gnss_bp.set_attribute("noise_lon_bias", str(config.GNSS_NOISE_LON_BIAS))

        print(
            f"[GNSSSensor] Blueprint configured. "
            f"tick={config.GNSS_SENSOR_TICK}s, "
            f"noise_stddev=(alt={config.GNSS_NOISE_ALT_STDDEV}, "
            f"lat={config.GNSS_NOISE_LAT_STDDEV}, "
            f"lon={config.GNSS_NOISE_LON_STDDEV}), "
            f"bias=(alt={config.GNSS_NOISE_ALT_BIAS}, "
            f"lat={config.GNSS_NOISE_LAT_BIAS}, "
            f"lon={config.GNSS_NOISE_LON_BIAS})"
        )

        # ----------------------------------------------------------------
        # Step 3 — Build the attachment transform
        # ----------------------------------------------------------------
        # A Transform tells CARLA WHERE to place the sensor relative to
        # the vehicle's local coordinate frame.
        #
        # carla.Transform(Location, Rotation)
        #   Location(x, y, z):
        #       x = forward  (positive = toward the front bumper)
        #       y = left     (positive = toward the driver's side in LHD cars)
        #       z = up       (positive = toward the roof)
        #   Rotation(pitch, yaw, roll): sensor orientation in degrees.
        #       For GNSS the rotation is irrelevant (omnidirectional antenna).
        #
        # (0, 0, 0) places the antenna at the vehicle origin (centre mass).
        # In a real car the antenna would be on the roof — change
        # GNSS_TRANSFORM_Z to ~1.5 m if you want physical accuracy.
        sensor_transform = carla.Transform(
            carla.Location(
                x=config.GNSS_TRANSFORM_X,
                y=config.GNSS_TRANSFORM_Y,
                z=config.GNSS_TRANSFORM_Z,
            )
        )

        # ----------------------------------------------------------------
        # Step 4 — Spawn the sensor, attached to the vehicle
        # ----------------------------------------------------------------
        # spawn_actor(blueprint, transform, attach_to=parent_actor)
        #   attach_to makes the sensor a CHILD of the vehicle.
        #   → When the vehicle moves, the sensor moves with it automatically.
        #   → When the vehicle is destroyed, the sensor is destroyed too.
        #
        # attachment_type=carla.AttachmentType.Rigid means the sensor is
        # bolted to the vehicle with no spring/damper between them.
        # This is correct for a GPS antenna (not a camera on a gimbal).
        self._sensor = self._world.spawn_actor(
            gnss_bp,
            sensor_transform,
            attach_to=self._vehicle,
            attachment_type=carla.AttachmentType.Rigid,
        )

        print(f"[GNSSSensor] Sensor spawned. Actor ID: {self._sensor.id}")

        # ----------------------------------------------------------------
        # Step 5 — Register the data callback
        # ----------------------------------------------------------------
        # sensor.listen(callback) tells CARLA to call our function every
        # time the sensor produces a new measurement.
        # The callback receives a carla.GnssMeasurement object with:
        #   .latitude   (float, degrees)
        #   .longitude  (float, degrees)
        #   .altitude   (float, metres)
        #   .timestamp  (float, simulated seconds elapsed)
        #
        # IMPORTANT: This callback runs in a SEPARATE THREAD managed by
        # CARLA's internal C++ library. Never do slow I/O here.
        self._sensor.listen(self._on_gnss_event)

        print("[GNSSSensor] Listening for GNSS data ...")

    def destroy(self) -> None:
        """
        Stop the sensor stream and destroy the CARLA actor.

        Calling sensor.stop() first unregisters the callback so no further
        events fire. Then destroy() removes the actor from the simulation.

        This is always called in the finally block of main.py.
        If the vehicle is destroyed first (which destroys child actors too),
        calling destroy() here is still safe — we check is_alive before acting.
        """
        if self._sensor is not None and self._sensor.is_alive:
            print(f"[GNSSSensor] Stopping sensor (ID: {self._sensor.id}) ...")
            self._sensor.stop()     # Unregister callback — no more events.
            self._sensor.destroy()  # Remove actor from simulation world.
            self._sensor = None
            print("[GNSSSensor] Sensor destroyed.")
        else:
            print("[GNSSSensor] No active sensor to destroy.")

    # ------------------------------------------------------------------
    # PROPERTIES
    # ------------------------------------------------------------------

    @property
    def latest_reading(self) -> Optional[GNSSReading]:
        """
        Thread-safe access to the most recent GPS reading.

        The Lock ensures we never read a partially-written GNSSReading
        object that the callback thread is in the middle of writing.

        Returns None if no reading has arrived yet (sensor just started).
        """
        with self._lock:
            return self._latest_reading

    # ------------------------------------------------------------------
    # PRIVATE CALLBACK
    # ------------------------------------------------------------------

    def _on_gnss_event(self, measurement: carla.GnssMeasurement) -> None:
        """
        Called by CARLA's background thread on every new GNSS measurement.

        Args:
            measurement: carla.GnssMeasurement containing:
                .latitude   -- WGS-84 latitude  in decimal degrees
                .longitude  -- WGS-84 longitude in decimal degrees
                .altitude   -- altitude in metres (above WGS-84 ellipsoid)
                .timestamp  -- elapsed simulation time in seconds

        This method must be FAST. We do three things only:
            1. Package the raw data into a GNSSReading dataclass.
            2. Store it safely behind the Lock.
            3. Forward it to the optional external callback (DataLogger).

        We do NOT format strings, open files, or do any I/O here.
        """
        # Package raw CARLA data into our clean dataclass.
        # datetime.utcnow() captures the real wall-clock time at the moment
        # this callback fires — useful for correlating with external systems.
        reading = GNSSReading(
            timestamp_s=measurement.timestamp,
            wall_clock_utc=datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None),
            latitude_deg=measurement.latitude,
            longitude_deg=measurement.longitude,
            altitude_m=measurement.altitude,
        )

        # Write to shared state under the lock.
        # The 'with' statement acquires the lock on entry and releases it on
        # exit — even if an exception is raised inside the block.
        with self._lock:
            self._latest_reading = reading

        # Fire the external callback (DataLogger.write) outside the lock
        # so any I/O in that callback doesn't hold the lock longer than needed.
        if self._on_reading is not None:
            self._on_reading(reading)
