"""Double-blink gesture plugin → Slide (DOWN key).

Detection logic (unchanged from original main.py):
  - Both left AND right eye blink ratios must exceed the threshold.
  - Cooldown prevents key-flooding while the gesture is held.
"""

from __future__ import annotations

import numpy as np

from face_controller.config.schema import GestureConfig
from face_controller.constants import LEFT_EYE, RIGHT_EYE
from face_controller.utils.geometry import blink_ratio

from .base import BaseGesture, FrameContext, GestureResult


class DoubleBlink(BaseGesture):
    """Close both eyes simultaneously → send the DOWN arrow key (Slide in Temple Run)."""

    def detect(self, landmarks: np.ndarray, ctx: FrameContext) -> GestureResult:
        right_blink = blink_ratio(landmarks, RIGHT_EYE)
        left_blink  = blink_ratio(landmarks, LEFT_EYE)

        threshold = self.config.threshold
        raw_value = min(right_blink, left_blink)   # weakest eye determines confidence
        above     = right_blink > threshold and left_blink > threshold
        detected  = above and not self.is_on_cooldown()

        confidence = min(1.0, max(0.0, (raw_value - threshold) / (threshold + 1e-9)))

        if detected:
            self.mark_triggered()

        return GestureResult(
            name="double_blink",
            detected=detected,
            confidence=confidence,
            raw_value=raw_value,
            action_key=self.config.action_key,
        )

    @classmethod
    def get_default_config(cls) -> GestureConfig:
        return GestureConfig(
            name="double_blink",
            enabled=True,
            threshold=6.0,
            cooldown_seconds=0.8,
            action_key="down",
        )
