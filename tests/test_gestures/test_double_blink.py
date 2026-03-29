"""Tests for DoubleBlink gesture."""

from __future__ import annotations

import pytest

from face_controller.gestures.double_blink import DoubleBlink


def _make_gesture() -> DoubleBlink:
    cfg = DoubleBlink.get_default_config()
    cfg.cooldown_seconds = 0.0
    return DoubleBlink(cfg)


def test_neutral_no_detection(neutral_landmarks, frame_ctx):
    g = _make_gesture()
    result = g.detect(neutral_landmarks, frame_ctx)
    assert not result.detected


def test_blink_detected(blink_landmarks, frame_ctx):
    g = _make_gesture()
    result = g.detect(blink_landmarks, frame_ctx)
    assert result.detected
    assert result.action_key == "down"


def test_single_eye_blink_no_detection(blink_landmarks, neutral_landmarks, frame_ctx):
    """Only one eye blinking should not trigger double-blink."""
    from face_controller.constants import RIGHT_EYE
    lm = neutral_landmarks.copy()
    # Close only the right eye
    cx, cy = 640, 350
    lm[RIGHT_EYE[0]]  = (cx - 30, cy)
    lm[RIGHT_EYE[8]]  = (cx + 30, cy)
    lm[RIGHT_EYE[12]] = (cx, cy - 1)
    lm[RIGHT_EYE[4]]  = (cx, cy + 1)

    g = _make_gesture()
    result = g.detect(lm, frame_ctx)
    assert not result.detected


def test_cooldown_fires_once(blink_landmarks, frame_ctx):
    cfg = DoubleBlink.get_default_config()
    cfg.cooldown_seconds = 10.0
    g = DoubleBlink(cfg)

    r1 = g.detect(blink_landmarks, frame_ctx)
    assert r1.detected

    r2 = g.detect(blink_landmarks, frame_ctx)
    assert not r2.detected
