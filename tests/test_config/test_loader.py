"""Tests for ConfigLoader."""

from __future__ import annotations

import pytest
from pathlib import Path

from face_controller.config.loader import ConfigLoader
from face_controller.config.schema import AppConfig


def test_defaults_loaded(tmp_path):
    loader = ConfigLoader(user_path=tmp_path / "nonexistent.yaml")
    config = loader.load()
    assert isinstance(config, AppConfig)
    assert config.camera.index == 0
    assert config.mediapipe.min_detection_confidence == pytest.approx(0.7)
    assert "eyebrow_raise" in config.gestures
    assert config.gestures["eyebrow_raise"].action_key == "up"


def test_user_override_merges(tmp_path):
    user_yaml = tmp_path / "user.yaml"
    user_yaml.write_text("camera:\n  index: 2\n", encoding="utf-8")
    loader = ConfigLoader(user_path=user_yaml)
    config = loader.load()
    assert config.camera.index == 2
    # Default should still be there
    assert "eyebrow_raise" in config.gestures


def test_gesture_defaults_preserved(tmp_path):
    loader = ConfigLoader(user_path=tmp_path / "nope.yaml")
    config = loader.load()
    g = config.gestures["eyebrow_raise"]
    assert g.enabled is True
    assert g.threshold == pytest.approx(35.0)
    assert g.cooldown_seconds == pytest.approx(0.5)


def test_save_and_reload(tmp_path):
    user_yaml = tmp_path / "user.yaml"
    loader  = ConfigLoader(user_path=user_yaml)
    config  = loader.load()
    config.camera.index = 3
    loader.save_user(config)

    loader2 = ConfigLoader(user_path=user_yaml)
    config2 = loader2.load()
    assert config2.camera.index == 3


def test_corrupt_yaml_returns_defaults(tmp_path):
    bad_yaml = tmp_path / "bad.yaml"
    bad_yaml.write_text("{{{{not yaml", encoding="utf-8")
    loader = ConfigLoader(user_path=bad_yaml)
    config = loader.load()
    # Should still return valid defaults
    assert isinstance(config, AppConfig)
