"""Tests for LandmarkSmoother."""

from __future__ import annotations

import numpy as np
import pytest

from face_controller.core.landmark_smoother import LandmarkSmoother


def test_first_frame_passthrough():
    smoother = LandmarkSmoother(alpha=0.5)
    raw = np.ones((468, 2), dtype=np.int32) * 100
    out = smoother.update(raw)
    np.testing.assert_array_equal(out, raw)


def test_smoothing_applied():
    smoother = LandmarkSmoother(alpha=0.5)
    raw1 = np.zeros((468, 2), dtype=np.int32)
    smoother.update(raw1)
    raw2 = np.full((468, 2), 100, dtype=np.int32)
    out  = smoother.update(raw2)
    # Expected: 0.5 * 100 + 0.5 * 0 = 50
    assert int(out[0, 0]) == 50


def test_reset_clears_state():
    smoother = LandmarkSmoother(alpha=0.5)
    raw1 = np.ones((468, 2), dtype=np.int32) * 200
    smoother.update(raw1)
    smoother.reset()
    raw2 = np.zeros((468, 2), dtype=np.int32)
    out  = smoother.update(raw2)
    np.testing.assert_array_equal(out, raw2)


def test_invalid_alpha_raises():
    with pytest.raises(ValueError):
        LandmarkSmoother(alpha=0.0)
    with pytest.raises(ValueError):
        LandmarkSmoother(alpha=1.1)


def test_alpha_1_no_smoothing():
    smoother = LandmarkSmoother(alpha=1.0)
    raw1 = np.zeros((468, 2), dtype=np.int32)
    smoother.update(raw1)
    raw2 = np.full((468, 2), 99, dtype=np.int32)
    out  = smoother.update(raw2)
    np.testing.assert_array_equal(out, raw2)
