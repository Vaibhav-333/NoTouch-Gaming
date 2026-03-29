"""Geometric helper functions for landmark processing."""

from __future__ import annotations

import math
import numpy as np


def distance(point1: tuple[int, int], point2: tuple[int, int]) -> float:
    """Return the Euclidean distance between two (x, y) points."""
    x1, y1 = point1
    x2, y2 = point2
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)


def blink_ratio(landmarks: np.ndarray, eye_indices: list[int]) -> float:
    """Compute the horizontal/vertical blink ratio for an eye.

    A higher ratio means the eye is more closed (blinking).
    Typical open value ~3–5; blinking threshold ~6+.

    Args:
        landmarks: Array of shape (N, 2) with (x, y) pixel coordinates.
        eye_indices: List of 16 landmark indices for the eye (MediaPipe order).

    Returns:
        float: horizontal_distance / vertical_distance.
    """
    right  = landmarks[eye_indices[0]]
    left   = landmarks[eye_indices[8]]
    top    = landmarks[eye_indices[12]]
    bottom = landmarks[eye_indices[4]]

    horizontal = distance(right, left)
    vertical   = distance(top, bottom) + 1e-6  # guard against zero division

    return horizontal / vertical


def normalize_value(value: float, low: float, high: float) -> float:
    """Clamp and normalise *value* to the [0, 1] range given [low, high]."""
    return max(0.0, min(1.0, (value - low) / (high - low + 1e-9)))
