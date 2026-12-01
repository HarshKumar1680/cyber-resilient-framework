"""
carla_client.py
---------------
Responsible for ONE thing only: establishing and managing the connection
to the running CARLA simulator server.

Design principle (Single Responsibility):
    This class knows nothing about vehicles, sensors, or logging.
    It only knows how to connect, configure the world settings, and
    restore those settings on exit. Every other module receives the
    already-connected `world` object from here.

Why a class instead of a bare function?
    A class lets us store state (the client, world, and original settings)
    and guarantees that cleanup (restoring settings) always runs through
    the same object that applied them — avoiding resource leaks.
"""

import carla  # The official CARLA Python API — must be installed in your env.

# Import all project-wide settings from the single config file.
import config


class CarlaClient:
    """
    Manages the lifecycle of the connection to the CARLA server.

    Usage pattern (see main.py):
        client = CarlaClient()
        world  = client.connect()
        ...
        client.restore_settings()
    """

    def __init__(self) -> None:
        """
        Initialise attributes to None.

        We do NOT connect here. Connection is an I/O operation that can fail,
        and constructors should not raise exceptions — that makes error
        handling at the call site much harder. Instead, the caller explicitly
        calls .connect() and handles any exceptions there.
        """
        # carla.Client object — the TCP connection handle to the CARLA server.
        self._client: carla.Client | None = None

        # carla.World object — represents the currently loaded map/level.
        # All actors (vehicles, sensors, pedestrians) live inside a World.
        self._world: carla.World | None = None

        # We cache the world's original settings so we can restore them on
        # exit. This is important in synchronous mode: if we crash without
        # restoring settings, the CARLA server stays in sync mode and the
        # next script that connects will find the simulation frozen.
        self._original_settings: carla.WorldSettings | None = None

    # ------------------------------------------------------------------
    # PUBLIC INTERFACE
    # ------------------------------------------------------------------

    def connect(self) -> carla.World:
        """
        Connect to the CARLA server and apply simulation settings.

        Steps performed:
            1. Create a carla.Client (opens the TCP socket).
            2. Set the response timeout so we fail fast on a dead server.
            3. Retrieve the World object (the loaded map).
            4. Save original world settings.
            5. Apply synchronous mode and fixed timestep from config.

        Returns:
            carla.World — the configured world, ready for spawning actors.

        Raises:
            RuntimeError if connection or world retrieval fails.
        """
        print(f"[CarlaClient] Connecting to {config.CARLA_HOST}:{config.CARLA_PORT} ...")

        # Step 1 — Create the TCP client.
        # carla.Client(host, port) opens a socket to the CARLA UE4 process.
        # It does NOT yet exchange any data with the server.
        self._client = carla.Client(config.CARLA_HOST, config.CARLA_PORT)

        # Step 2 — Set timeout.
        # Any API call that requires the server to respond (get_world, tick, etc.)
        # will raise a RuntimeError if the server does not reply within this
        # many seconds. 10 s is generous enough for local machines.
        self._client.set_timeout(config.CARLA_TIMEOUT)

        # Step 3 — Get the World.
        # get_world() sends the first real request to the server.
        # If the server is not running, this line raises a RuntimeError
        # (connection refused) or a TimeoutError — both are caught in main.py.
        self._world = self._client.get_world()

        print(f"[CarlaClient] Connected. Map: {self._world.get_map().name}")

        # Step 4 — Save original settings so we can restore them on exit.
        self._original_settings = self._world.get_settings()

        # Step 5 — Apply our desired simulation settings.
        self._apply_settings()

        return self._world

    def restore_settings(self) -> None:
        """
        Restore the world to the settings it had before we connected.

        This MUST be called in the finally block of main.py to ensure the
        CARLA server is not left stuck in synchronous mode after our script
        exits — otherwise CARLA appears frozen to the next user.
        """
        if self._world is not None and self._original_settings is not None:
            print("[CarlaClient] Restoring original world settings ...")
            self._world.apply_settings(self._original_settings)
            print("[CarlaClient] Settings restored.")

    # ------------------------------------------------------------------
    # PROPERTIES (read-only access for other modules if needed)
    # ------------------------------------------------------------------

    @property
    def world(self) -> carla.World | None:
        """Return the active World object (None before connect() is called)."""
        return self._world

    @property
    def client(self) -> carla.Client | None:
        """Return the raw carla.Client handle (useful for advanced operations)."""
        return self._client

    # ------------------------------------------------------------------
    # PRIVATE HELPERS
    # ------------------------------------------------------------------

    def _apply_settings(self) -> None:
        """
        Build a WorldSettings object from config values and push it to CARLA.

        carla.WorldSettings is a value object (like a struct) — you create one,
        set its fields, then call world.apply_settings(settings) to send it.

        Synchronous mode explained:
            In async mode (default) the UE4 engine ticks freely at whatever
            frame-rate it can achieve. Sensor callbacks arrive at unpredictable
            wall-clock times. For data collection and reproducibility, we switch
            to sync mode: the simulation only advances when Python explicitly
            calls world.tick(). This means every sensor reading is guaranteed
            to correspond to exactly one simulation step.

        Fixed delta seconds explained:
            In sync mode you also control how much simulated time passes per
            tick. 0.05 s per tick = 20 simulated Hz. This decouples simulation
            speed from the machine's real-time clock, making experiments
            perfectly reproducible regardless of hardware.
        """
        settings = carla.WorldSettings(
            # synchronous_mode=True → server waits for our world.tick() call.
            synchronous_mode=config.SYNCHRONOUS_MODE,

            # fixed_delta_seconds → simulated time per tick (seconds).
            # Only active when synchronous_mode is True.
            fixed_delta_seconds=config.FIXED_DELTA_SECONDS,
        )

        # Push the settings to the server. CARLA applies them immediately.
        self._world.apply_settings(settings)

        mode_str = "SYNCHRONOUS" if config.SYNCHRONOUS_MODE else "ASYNCHRONOUS"
        print(
            f"[CarlaClient] World settings applied. "
            f"Mode={mode_str}, "
            f"FixedDelta={config.FIXED_DELTA_SECONDS}s "
            f"({1/config.FIXED_DELTA_SECONDS:.0f} Hz)"
        )
