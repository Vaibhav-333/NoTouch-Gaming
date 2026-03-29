"""Head-nod-up gesture plugin → configurable key (Shift / boost by default).

Detects upward chin tilt by tracking the nose Y position delta.
Disabled in default.yaml — enable for games that need an extra action.
"""

from __future__ import annotations

from collections import deque

import numpy as np

from face_controller.config.schema import GestureConfig
from face_controller.constants import NOSE_INDEX

from .base import BaseGesture, FrameContext, GestureResult


class HeadNodUp(BaseGesture):
    """Tilt chin upward → send a configurable key."""

    def __init__(self, config: GestureConfig) -> None:
        super().__init__(config)
        history_len = int(config.extra.get("history_len", 5))
        self._history: deque[int] = deque(maxlen=history_len)

    def detect(self, landmarks: np.ndarray, ctx: FrameContext) -> GestureResult:
        nose_y = int(landmarks[NOSE_INDEX][1])
        self._history.append(nose_y)

        raw_value  = 0.0
        detected   = False
        confidence = 0.0

        if len(self._history) == self._history.maxlen:
            delta      = self._history[-1] - self._history[0]
            # Negative delta = nose moved UP on screen
            delta_norm = delta / (ctx.frame_height + 1e-9)
            threshold  = -self.config.threshold
            raw_value  = delta_norm

            if delta_norm < threshold and not self.is_on_cooldown():
                detected   = True
                confidence = min(1.0, abs(delta_norm - threshold) / (abs(threshold) + 1e-9))
                self.mark_triggered()
                self._history.clear()
            else:
                confidence = min(1.0, max(0.0, abs(delta_norm) / (abs(threshold) + 1e-9)))

        return GestureResult(
            name="head_nod_up",
            detected=detected,
            confidence=confidence,
            raw_value=raw_value,
            action_key=self.config.action_key,
        )

    def reset(self) -> None:
        super().reset()
        self._history.clear()

    @classmethod
    def get_default_config(cls) -> GestureConfig:
        return GestureConfig(
            name="head_nod_up",
            enabled=False,
            threshold=0.03,
            cooldown_seconds=0.5,
            action_key="shift",
            extra={"history_len": 5},
        )
