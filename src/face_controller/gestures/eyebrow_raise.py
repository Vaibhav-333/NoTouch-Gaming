"""Eyebrow-raise gesture plugin → Jump (UP key).

Detection logic (unchanged from original main.py):
  - Measure Euclidean distance between RIGHT_EYE[12] and RIGHT_EYEBROW[2].
  - Trigger when distance > threshold AND neither eye blink ratio >= 6
    (guards against false triggers when blinking hard).
"""

from __future__ import annotations

import numpy as np

from face_controller.config.schema import GestureConfig
from face_controller.constants import RIGHT_EYE, RIGHT_EYEBROW, LEFT_EYE
from face_controller.utils.geometry import distance, blink_ratio

from .base import BaseGesture, FrameContext, GestureResult


class EyebrowRaiseGesture(BaseGesture):
    """Raise both eyebrows → send the UP arrow key (Jump in Temple Run)."""

    BLINK_GUARD_THRESHOLD = 4.0   # If either eye blink ratio ≥ this, skip detection

    def detect(self, landmarks: np.ndarray, ctx: FrameContext) -> GestureResult:
        eyebrow_dist = distance(
            landmarks[RIGHT_EYE[12]],
            landmarks[RIGHT_EYEBROW[2]],
        )

        right_blink = blink_ratio(landmarks, RIGHT_EYE)
        left_blink  = blink_ratio(landmarks, LEFT_EYE)
        blink_guard = (right_blink < self.BLINK_GUARD_THRESHOLD and
                       left_blink  < self.BLINK_GUARD_THRESHOLD)

        threshold   = self.config.threshold
        above_thres = eyebrow_dist > threshold
        detected    = above_thres and blink_guard and not self.is_on_cooldown()

        confidence = min(1.0, max(0.0, (eyebrow_dist - threshold) / (threshold + 1e-9)))

        if detected:
            self.mark_triggered()

        return GestureResult(
            name="eyebrow_raise",
            detected=detected,
            confidence=confidence,
            raw_value=eyebrow_dist,
            action_key=self.config.action_key,
        )

    @classmethod
    def get_default_config(cls) -> GestureConfig:
        return GestureConfig(
            name="eyebrow_raise",
            enabled=True,
            threshold=35.0,
            cooldown_seconds=0.5,
            action_key="up",
        )
