"""Tests for EyebrowRaiseGesture."""

from __future__ import annotations

import time

import pytest

from face_controller.gestures.eyebrow_raise import EyebrowRaiseGesture


def _make_gesture() -> EyebrowRaiseGesture:
    cfg = EyebrowRaiseGesture.get_default_config()
    cfg.cooldown_seconds = 0.0   # no cooldown in tests
    return EyebrowRaiseGesture(cfg)


def test_neutral_no_detection(neutral_landmarks, frame_ctx):
    g = _make_gesture()
    result = g.detect(neutral_landmarks, frame_ctx)
    assert not result.detected
    assert result.name == "eyebrow_raise"
    assert 0.0 <= result.confidence <= 1.0


def test_raised_detection(eyebrow_raised_landmarks, frame_ctx):
    g = _make_gesture()
    result = g.detect(eyebrow_raised_landmarks, frame_ctx)
    assert result.detected
    assert result.confidence > 0.0
    assert result.action_key == "up"


def test_cooldown_prevents_second_trigger(eyebrow_raised_landmarks, frame_ctx):
    cfg = EyebrowRaiseGesture.get_default_config()
    cfg.cooldown_seconds = 10.0   # very long cooldown
    g = EyebrowRaiseGesture(cfg)

    r1 = g.detect(eyebrow_raised_landmarks, frame_ctx)
    assert r1.detected

    r2 = g.detect(eyebrow_raised_landmarks, frame_ctx)
    assert not r2.detected   # still on cooldown


def test_blink_guard_suppresses_detection(blink_landmarks, frame_ctx):
    """Eyebrow raise should NOT fire if the user is also blinking hard."""
    from face_controller.constants import RIGHT_EYE, RIGHT_EYEBROW
    lm = blink_landmarks.copy()
    # Also put eyebrow above threshold
    lm[RIGHT_EYE[12]]    = (600, 350)
    lm[RIGHT_EYEBROW[2]] = (600, 308)  # 42 px > threshold

    g = _make_gesture()
    result = g.detect(lm, frame_ctx)
    # Blink guard should prevent this
    assert not result.detected


def test_reset_clears_cooldown(eyebrow_raised_landmarks, frame_ctx):
    cfg = EyebrowRaiseGesture.get_default_config()
    cfg.cooldown_seconds = 10.0
    g = EyebrowRaiseGesture(cfg)
    g.detect(eyebrow_raised_landmarks, frame_ctx)   # trigger once
    g.reset()                                        # clear state
    r = g.detect(eyebrow_raised_landmarks, frame_ctx)
    assert r.detected
