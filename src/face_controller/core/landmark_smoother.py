"""Exponential Moving Average smoother for MediaPipe landmark arrays."""

from __future__ import annotations

import numpy as np


class LandmarkSmoother:
    """Apply per-coordinate EMA smoothing to a (N, 2) landmark array.

    Args:
        alpha:         Smoothing factor in (0, 1].
                       1.0 = no smoothing (raw values pass through).
                       0.2 = heavy smoothing (lags but very stable).
                       0.4 is a good default for 30 fps.
        num_landmarks: Expected number of landmark points (468 for FaceMesh).
    """

    def __init__(self, alpha: float = 0.4, num_landmarks: int = 468) -> None:
        if not 0.0 < alpha <= 1.0:
            raise ValueError(f"alpha must be in (0, 1]; got {alpha}")
        self._alpha = alpha
        self._num_landmarks = num_landmarks
        self._prev: np.ndarray | None = None

    # ------------------------------------------------------------------

    def update(self, raw: np.ndarray) -> np.ndarray:
        """Return the EMA-smoothed version of *raw*.

        Args:
            raw: Integer array of shape (N, 2) with (x, y) pixel coords.

        Returns:
            Smoothed integer array of the same shape.
        """
        raw_f = raw.astype(np.float32)
        if self._prev is None:
            self._prev = raw_f.copy()
            return raw

        smoothed = self._alpha * raw_f + (1.0 - self._alpha) * self._prev
        self._prev = smoothed
        return smoothed.astype(np.int32)

    def reset(self) -> None:
        """Clear stored history (call on camera restart or recalibration)."""
        self._prev = None

    @property
    def alpha(self) -> float:
        return self._alpha

    @alpha.setter
    def alpha(self, value: float) -> None:
        if not 0.0 < value <= 1.0:
            raise ValueError(f"alpha must be in (0, 1]; got {value}")
        self._alpha = value
        self.reset()
