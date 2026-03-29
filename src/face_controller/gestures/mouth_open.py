"""Mouth-open gesture plugin → configurable key (Space / Boost by default).

Disabled in default.yaml.  Enable and map to any key via user config.
"""

from __future__ import annotations

import numpy as np

from face_controller.config.schema import GestureConfig
from face_controller.constants import UPPER_LIP, LOWER_LIP
from face_controller.utils.geometry import distance

from .base import BaseGesture, FrameContext, GestureResult


class MouthOpen(BaseGesture):
    """Open mouth wide → send a configurable key (e.g. Space for boost)."""

    def detect(self, landmarks: np.ndarray, ctx: FrameContext) -> GestureResult:
        lip_dist  = distance(landmarks[UPPER_LIP], landmarks[LOWER_LIP])
        threshold = self.config.threshold
        detected  = lip_dist > threshold and not self.is_on_cooldown()
        confidence = min(1.0, max(0.0, (lip_dist - threshold) / (threshold + 1e-9)))

        if detected:
            self.mark_triggered()

        return GestureResult(
            name="mouth_open",
            detected=detected,
            confidence=confidence,
            raw_value=lip_dist,
            action_key=self.config.action_key,
        )

    @classmethod
    def get_default_config(cls) -> GestureConfig:
        return GestureConfig(
            name="mouth_open",
            enabled=False,   # off by default
            threshold=20.0,
            cooldown_seconds=1.0,
            action_key="space",
        )
