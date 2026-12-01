"""
camera_sensor.py
----------------
Spawns an RGB camera and processes raw CARLA Image data into NumPy arrays.
"""

import threading
import datetime
from dataclasses import dataclass
from typing import Callable, Optional
import numpy as np

import carla
import config

@dataclass
class CameraReading:
    timestamp_s:    float
    wall_clock_utc: datetime.datetime
    frame_number:   int
    image_data:     np.ndarray  # BGRA image from CARLA

class CameraSensor:
    def __init__(self, world: carla.World, vehicle: carla.Actor) -> None:
        self._world: carla.World   = world
        self._vehicle: carla.Actor = vehicle
        self._sensor: carla.Actor | None = None
        self._latest_reading: Optional[CameraReading] = None
        self._lock: threading.Lock = threading.Lock()
        self._on_reading: Optional[Callable[[CameraReading], None]] = None

    def start(self, on_reading: Optional[Callable[[CameraReading], None]] = None) -> None:
        self._on_reading = on_reading
        bp_library = self._world.get_blueprint_library()
        cam_bp = bp_library.find("sensor.camera.rgb")

        if cam_bp is None:
            raise RuntimeError("[CameraSensor] 'sensor.camera.rgb' blueprint not found.")

        cam_bp.set_attribute("image_size_x", str(config.CAMERA_IMAGE_X))
        cam_bp.set_attribute("image_size_y", str(config.CAMERA_IMAGE_Y))
        cam_bp.set_attribute("fov", str(config.CAMERA_FOV))
        cam_bp.set_attribute("sensor_tick", str(config.CAMERA_SENSOR_TICK))

        print(f"[CameraSensor] Blueprint configured: {config.CAMERA_IMAGE_X}x{config.CAMERA_IMAGE_Y}, {config.CAMERA_FOV} FOV")

        sensor_transform = carla.Transform(
            carla.Location(
                x=config.CAMERA_TRANSFORM_X,
                y=config.CAMERA_TRANSFORM_Y,
                z=config.CAMERA_TRANSFORM_Z,
            ),
            carla.Rotation(pitch=config.CAMERA_PITCH)
        )

        self._sensor = self._world.spawn_actor(
            cam_bp,
            sensor_transform,
            attach_to=self._vehicle,
            attachment_type=carla.AttachmentType.Rigid,
        )

        print(f"[CameraSensor] Sensor spawned. Actor ID: {self._sensor.id}")
        self._sensor.listen(self._on_camera_event)
        print("[CameraSensor] Listening for Camera data ...")

    def destroy(self) -> None:
        if self._sensor is not None and self._sensor.is_alive:
            print(f"[CameraSensor] Stopping sensor (ID: {self._sensor.id}) ...")
            self._sensor.stop()
            self._sensor.destroy()
            self._sensor = None
            print("[CameraSensor] Sensor destroyed.")

    @property
    def latest_reading(self) -> Optional[CameraReading]:
        with self._lock:
            return self._latest_reading

    def _on_camera_event(self, image: carla.Image) -> None:
        # Convert raw carla.Image to a numpy array
        # CARLA returns images in BGRA format
        array = np.frombuffer(image.raw_data, dtype=np.dtype("uint8"))
        array = np.reshape(array, (image.height, image.width, 4))
        
        # We only need BGR (drop Alpha) for standard OpenCV display, 
        # but returning full array is fine. We will slice it in the spoofer.
        bgra_image = np.copy(array)

        reading = CameraReading(
            timestamp_s=image.timestamp,
            wall_clock_utc=datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None),
            frame_number=image.frame,
            image_data=bgra_image
        )

        with self._lock:
            self._latest_reading = reading

        if self._on_reading is not None:
            self._on_reading(reading)
