"""Shared pytest fixtures."""

from __future__ import annotations

import numpy as np
import pytest

from face_controller.config.schema import AppConfig, GestureConfig
from face_controller.gestures.base import FrameContext


# ---------------------------------------------------------------------------
# Frame context
# ---------------------------------------------------------------------------

@pytest.fixture
def frame_ctx() -> FrameContext:
    return FrameContext(frame_width=1280, frame_height=720, fps=30.0)


# ---------------------------------------------------------------------------
# Landmark arrays (468 points)
# ---------------------------------------------------------------------------

def _make_landmarks(overrides: dict[int, tuple[int, int]] | None = None) -> np.ndarray:
    """Return a (468, 2) array of landmarks placed at the frame centre by default."""
    lm = np.full((468, 2), (640, 360), dtype=np.int32)
    if overrides:
        for idx, xy in overrides.items():
            lm[idx] = xy
    return lm


@pytest.fixture
def neutral_landmarks() -> np.ndarray:
    """Neutral face: eyebrow_dist ~ 20 px, blink ratios ~ 4, nose centred.

    Eye geometry:
      horizontal (RIGHT_EYE[0] to [8]) = 60 px → wide-open eye
      vertical   (RIGHT_EYE[12] to [4]) = 15 px
      blink_ratio = 60/15 = 4.0  (< 6 guard threshold → eye open)
    Eyebrow is 20 px above eye[12] → eyebrow_dist = 20 (< 35 threshold).
    """
    from face_controller.constants import LEFT_EYE, RIGHT_EYE, RIGHT_EYEBROW, NOSE_INDEX
    lm = _make_landmarks()

    # Right eye — open (blink_ratio = 60/15 = 4.0)
    lm[RIGHT_EYE[0]]  = (570, 350)   # rightmost point
    lm[RIGHT_EYE[8]]  = (630, 350)   # leftmost  point  (horizontal = 60)
    lm[RIGHT_EYE[12]] = (600, 342)   # top point
    lm[RIGHT_EYE[4]]  = (600, 357)   # bottom point     (vertical  = 15)

    # Left eye — open (same geometry, different X)
    lm[LEFT_EYE[0]]  = (670, 350)
    lm[LEFT_EYE[8]]  = (730, 350)
    lm[LEFT_EYE[12]] = (700, 342)
    lm[LEFT_EYE[4]]  = (700, 357)

    # Eyebrow 20 px above eye[12] → distance = 20 (< 35 threshold)
    lm[RIGHT_EYEBROW[2]] = (600, 322)

    lm[NOSE_INDEX] = (640, 360)
    return lm


@pytest.fixture
def eyebrow_raised_landmarks(neutral_landmarks) -> np.ndarray:
    """Eyebrow raised: dist between eye[12] and eyebrow[2] = 40 px (> 35 threshold).

    Eye geometry is unchanged from neutral so blink_ratio stays at 4.0 (< 6 guard).
    Only the eyebrow position changes.
    """
    from face_controller.constants import RIGHT_EYEBROW, RIGHT_EYE
    lm = neutral_landmarks.copy()
    # Move eyebrow 40 px above eye[12] (which is at y=342) → eyebrow at y=302
    lm[RIGHT_EYEBROW[2]] = (600, 302)   # 40 px → above 35 threshold
    return lm


@pytest.fixture
def blink_landmarks(neutral_landmarks) -> np.ndarray:
    """Both eyes blinking: blink_ratio > 6 for both."""
    from face_controller.constants import LEFT_EYE, RIGHT_EYE
    lm = neutral_landmarks.copy()
    # Make eyes nearly closed: vertical distance << horizontal
    for eye in (LEFT_EYE, RIGHT_EYE):
        cx, cy = int(lm[eye[0]][0]), int(lm[eye[0]][1])
        lm[eye[0]]  = (cx - 30, cy)
        lm[eye[8]]  = (cx + 30, cy)
        lm[eye[12]] = (cx, cy - 1)   # vertical ~2 px → ratio = 60/2 = 30 > 6
        lm[eye[4]]  = (cx, cy + 1)
    return lm


@pytest.fixture
def head_turn_right_sequence(neutral_landmarks) -> list[np.ndarray]:
    """Sequence of 5 frames with nose moving 60 px right (simulates head-turn-right)."""
    from face_controller.constants import NOSE_INDEX
    frames = []
    for i in range(5):
        lm = neutral_landmarks.copy()
        lm[NOSE_INDEX] = (640 + i * 15, 360)   # 0, 15, 30, 45, 60 px
        frames.append(lm)
    return frames


# ---------------------------------------------------------------------------
# Config fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def default_gesture_config() -> dict[str, GestureConfig]:
    from face_controller.gestures import (
        EyebrowRaiseGesture, DoubleBlink, HeadTurnLeft, HeadTurnRight,
    )
    return {
        "eyebrow_raise":   EyebrowRaiseGesture.get_default_config(),
        "double_blink":    DoubleBlink.get_default_config(),
        "head_turn_left":  HeadTurnLeft.get_default_config(),
        "head_turn_right": HeadTurnRight.get_default_config(),
    }
