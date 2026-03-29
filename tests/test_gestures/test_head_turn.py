"""Tests for HeadTurnLeft and HeadTurnRight gestures."""

from __future__ import annotations

import pytest

from face_controller.gestures.head_turn_left import HeadTurnLeft
from face_controller.gestures.head_turn_right import HeadTurnRight
from face_controller.gestures.base import FrameContext


def _make_left(cooldown: float = 0.0) -> HeadTurnLeft:
    cfg = HeadTurnLeft.get_default_config()
    cfg.cooldown_seconds = cooldown
    return HeadTurnLeft(cfg)


def _make_right(cooldown: float = 0.0) -> HeadTurnRight:
    cfg = HeadTurnRight.get_default_config()
    cfg.cooldown_seconds = cooldown
    return HeadTurnRight(cfg)


def test_head_turn_right_detected(head_turn_right_sequence, frame_ctx):
    g = _make_right()
    result = None
    for lm in head_turn_right_sequence:
        result = g.detect(lm, frame_ctx)
    assert result is not None
    assert result.detected
    assert result.action_key == "right"


def test_head_turn_left_detected(neutral_landmarks, frame_ctx):
    from face_controller.constants import NOSE_INDEX
    g = _make_left()
    # Feed frames with nose moving leftward
    for i in range(5):
        lm = neutral_landmarks.copy()
        lm[NOSE_INDEX] = (640 - i * 15, 360)
        result = g.detect(lm, frame_ctx)
    assert result.detected
    assert result.action_key == "left"


def test_stationary_head_no_detection(neutral_landmarks, frame_ctx):
    g = _make_right()
    for _ in range(10):
        result = g.detect(neutral_landmarks, frame_ctx)
    assert not result.detected


def test_reset_clears_history(head_turn_right_sequence, frame_ctx):
    g = _make_right()
    # Feed first 4 frames (not enough to trigger)
    for lm in head_turn_right_sequence[:4]:
        g.detect(lm, frame_ctx)
    g.reset()
    # After reset, history is empty; need full 5-frame sequence again
    result = g.detect(head_turn_right_sequence[-1], frame_ctx)
    assert not result.detected   # only 1 frame in history, can't detect


def test_cooldown_after_trigger(head_turn_right_sequence, frame_ctx):
    g = _make_right(cooldown=10.0)
    for lm in head_turn_right_sequence:
        g.detect(lm, frame_ctx)
    # Try another turn immediately
    for lm in head_turn_right_sequence:
        result = g.detect(lm, frame_ctx)
    assert not result.detected
