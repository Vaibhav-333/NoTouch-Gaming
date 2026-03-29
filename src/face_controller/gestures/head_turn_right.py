"""Head-turn-right gesture plugin → Move Right (RIGHT arrow key).

Mirror of head_turn_left — triggers when nose moves rightward by more
than the configured threshold (normalised to frame width).
"""

from __future__ import annotations

from collections import deque

import numpy as np

from face_controller.config.schema import GestureConfig
from face_controller.constants import NOSE_INDEX

from .base import BaseGesture, FrameContext, GestureResult


class HeadTurnRight(BaseGesture):
    """Turn head to the right → send the RIGHT arrow key (Move Right in Temple Run)."""

    def __init__(self, config: GestureConfig) -> None:
        super().__init__(config)
        history_len = int(config.extra.get("history_len", 5))
        self._history: deque[int] = deque(maxlen=history_len)

    def detect(self, landmarks: np.ndarray, ctx: FrameContext) -> GestureResult:
        nose_x = int(landmarks[NOSE_INDEX][0])
        self._history.append(nose_x)

        raw_value  = 0.0
        detected   = False
        confidence = 0.0

        if len(self._history) == self._history.maxlen:
            delta      = self._history[-1] - self._history[0]
            delta_norm = delta / (ctx.frame_width + 1e-9)
            threshold  = self.config.threshold   # positive = rightward
            raw_value  = delta_norm

            if delta_norm > threshold and not self.is_on_cooldown():
                detected   = True
                confidence = min(1.0, abs(delta_norm - threshold) / (threshold + 1e-9))
                self.mark_triggered()
                self._history.clear()
            else:
                confidence = min(1.0, max(0.0, delta_norm / (threshold + 1e-9)))

        return GestureResult(
            name="head_turn_right",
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
            name="head_turn_right",
            enabled=True,
            threshold=0.04,
            cooldown_seconds=0.3,
            action_key="right",
            extra={"history_len": 5},
        )
