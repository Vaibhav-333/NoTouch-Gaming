"""Base classes and shared data types for the gesture plugin system."""

from __future__ import annotations

import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field

import numpy as np

from face_controller.config.schema import GestureConfig


@dataclass
class FrameContext:
    """Metadata about the current video frame, passed to every gesture plugin."""
    frame_width: int
    frame_height: int
    timestamp: float = field(default_factory=time.time)
    fps: float = 30.0


@dataclass
class GestureResult:
    """Output produced by a gesture plugin for a single frame."""
    name: str
    detected: bool
    confidence: float        # 0.0 – 1.0
    raw_value: float         # Underlying measured value (distance, ratio, delta …)
    action_key: str = ""     # Key to press when detected (populated by pipeline)
    timestamp: float = field(default_factory=time.time)


class BaseGesture(ABC):
    """Abstract base class that every gesture plugin must subclass.

    Subclasses implement:
        - ``detect(landmarks, ctx)`` → ``GestureResult``
        - ``get_default_config()`` → ``GestureConfig``
        - (optionally) ``reset()`` to clear any internal state
    """

    def __init__(self, config: GestureConfig) -> None:
        self.config = config
        self._last_triggered: float = 0.0

    # ------------------------------------------------------------------
    # Interface
    # ------------------------------------------------------------------

    @abstractmethod
    def detect(
        self, landmarks: np.ndarray, ctx: FrameContext
    ) -> GestureResult:
        """Evaluate whether the gesture is active in this frame.

        Args:
            landmarks: (N, 2) int array of (x, y) pixel coordinates,
                       one row per MediaPipe landmark.
            ctx:       Frame metadata (dimensions, timestamp, fps).

        Returns:
            ``GestureResult`` with ``detected=True/False`` and a
            ``confidence`` value in [0, 1].
        """
        ...

    @classmethod
    @abstractmethod
    def get_default_config(cls) -> GestureConfig:
        """Return the default ``GestureConfig`` for this gesture class."""
        ...

    def reset(self) -> None:
        """Reset any stateful history.  Called on recalibration."""
        self._last_triggered = 0.0

    # ------------------------------------------------------------------
    # Cooldown helpers
    # ------------------------------------------------------------------

    def is_on_cooldown(self) -> bool:
        """Return ``True`` if the gesture is still within its cooldown window."""
        return (time.time() - self._last_triggered) < self.config.cooldown_seconds

    def mark_triggered(self) -> None:
        """Record that the gesture fired right now."""
        self._last_triggered = time.time()
