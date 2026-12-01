"""
camera_spoofer.py
-----------------
Digital camera spoofing logic. Operates purely on numpy arrays.
"""

from dataclasses import dataclass
import numpy as np
import cv2

import config
from sensors.camera_sensor import CameraReading

@dataclass
class SpoofedCameraReading:
    original:        CameraReading
    spoofed_image:   np.ndarray
    spoofing_active: bool
    mode:            str

class CameraSpoofer:
    def __init__(self) -> None:
        self._frozen_frame = None

    def reset(self) -> None:
        self._frozen_frame = None

    def process(self, reading: CameraReading) -> SpoofedCameraReading:
        # We drop the Alpha channel from BGRA to get BGR
        original_bgr = reading.image_data[:, :, :3]

        if not config.ENABLE_CAMERA_SPOOFING:
            self._frozen_frame = None
            return SpoofedCameraReading(
                original        = reading,
                spoofed_image   = original_bgr,
                spoofing_active = False,
                mode            = "none",
            )

        mode = config.CAMERA_SPOOF_MODE.lower().strip()
        spoofed_bgr = np.copy(original_bgr)

        if mode == "blinding":
            spoofed_bgr = self._apply_blinding(spoofed_bgr)
        elif mode == "noise":
            spoofed_bgr = self._apply_noise(spoofed_bgr)
        elif mode == "freeze":
            spoofed_bgr = self._apply_freeze(spoofed_bgr)
        else:
            spoofed_bgr = self._apply_blinding(spoofed_bgr)

        return SpoofedCameraReading(
            original        = reading,
            spoofed_image   = spoofed_bgr,
            spoofing_active = True,
            mode            = mode,
        )

    def _apply_blinding(self, image: np.ndarray) -> np.ndarray:
        # Simulate a high-intensity laser hitting the lens.
        h, w = image.shape[:2]
        center_x = w // 2
        center_y = h // 2
        
        # Scale radius by intensity (1-100). Default is 50.
        scale_factor = max(0.1, config.CAMERA_SPOOF_INTENSITY / 50.0)
        radius = int(h * 0.5 * scale_factor)
        
        # Massive blinding flare
        cv2.circle(image, (center_x, center_y), radius, (255, 255, 255), -1)
        # Add some blooming/glow effect via gaussian blur
        blur_size = int(101 * scale_factor)
        if blur_size % 2 == 0: blur_size += 1 # must be odd
        
        image = cv2.GaussianBlur(image, (blur_size, blur_size), 50)
        return image

    def _apply_noise(self, image: np.ndarray) -> np.ndarray:
        # Simulate adversarial digital noise.
        h, w, c = image.shape
        
        # Scale noise amplitude by intensity (1-100). Default is 50.
        scale_factor = config.CAMERA_SPOOF_INTENSITY / 50.0
        amp = int(100 * scale_factor)
        
        noise = np.random.randint(-amp, amp, (h, w, c), dtype='int16')
        noisy_image = np.clip(image.astype('int16') + noise, 0, 255).astype('uint8')
        return noisy_image

    def _apply_freeze(self, image: np.ndarray) -> np.ndarray:
        # Simulate a latency attack or camera crash where the frame freezes
        # while the car keeps moving.
        if self._frozen_frame is None:
            self._frozen_frame = image
            
        # Draw a subtle "RECORDING FROZEN" indicator on the image for the demo
        h, w = image.shape[:2]
        cv2.putText(self._frozen_frame, "WARNING: LATENCY ATTACK", (50, 50), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
                    
        return self._frozen_frame
