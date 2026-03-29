"""Configuration loader — reads default.yaml and merges user overrides."""

from __future__ import annotations

import copy
import logging
from pathlib import Path
from typing import Any

import yaml

from .schema import (
    AppConfig, CameraConfig, GestureConfig,
    LoggingConfig, MediaPipeConfig, UIConfig,
)

logger = logging.getLogger(__name__)

# Path to the bundled defaults shipped with the package
_DEFAULT_YAML = Path(__file__).parent.parent.parent.parent / "config" / "default.yaml"
# User-local overrides stored outside the repo so they survive updates
_USER_YAML = Path.home() / ".face_controller" / "user.yaml"


def _deep_merge(base: dict, override: dict) -> dict:
    """Recursively merge *override* into a copy of *base*."""
    result = copy.deepcopy(base)
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result


def _build_gesture_configs(raw: dict) -> dict[str, GestureConfig]:
    configs: dict[str, GestureConfig] = {}
    for name, data in raw.items():
        data = data or {}
        cfg = GestureConfig(
            name=name,
            enabled=data.get("enabled", True),
            threshold=float(data.get("threshold", 1.0)),
            cooldown_seconds=float(data.get("cooldown_seconds", 0.5)),
            action_key=str(data.get("action_key", "")),
            extra=data.get("extra", {}),
        )
        configs[name] = cfg
    return configs


class ConfigLoader:
    """Load, merge, and persist application configuration."""

    def __init__(
        self,
        default_path: Path | None = None,
        user_path: Path | None = None,
    ) -> None:
        self._default_path = default_path or _DEFAULT_YAML
        self._user_path = user_path or _USER_YAML

    # ------------------------------------------------------------------
    def load(self) -> AppConfig:
        """Return an ``AppConfig`` with user overrides applied."""
        raw = self._read_yaml(self._default_path)

        if self._user_path.exists():
            user_raw = self._read_yaml(self._user_path)
            raw = _deep_merge(raw, user_raw)
            logger.debug("User config loaded from %s", self._user_path)
        else:
            logger.debug("No user config found; using defaults")

        return self._build_app_config(raw)

    # ------------------------------------------------------------------
    def save_user(self, config: AppConfig) -> None:
        """Persist *config* to the user YAML file."""
        self._user_path.parent.mkdir(parents=True, exist_ok=True)
        raw = self._app_config_to_dict(config)
        with self._user_path.open("w", encoding="utf-8") as fh:
            yaml.dump(raw, fh, default_flow_style=False, allow_unicode=True)
        logger.info("User config saved to %s", self._user_path)

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _read_yaml(path: Path) -> dict:
        try:
            with path.open(encoding="utf-8") as fh:
                data = yaml.safe_load(fh) or {}
            return data
        except FileNotFoundError:
            logger.warning("Config file not found: %s", path)
            return {}
        except yaml.YAMLError as exc:
            logger.error("YAML parse error in %s: %s", path, exc)
            return {}

    @staticmethod
    def _build_app_config(raw: dict) -> AppConfig:
        cam_raw    = raw.get("camera", {})
        mp_raw     = raw.get("mediapipe", {})
        ui_raw     = raw.get("ui", {})
        log_raw    = raw.get("logging", {})
        gest_raw   = raw.get("gestures", {})

        camera = CameraConfig(
            index=int(cam_raw.get("index", 0)),
            width=int(cam_raw.get("width", 1280)),
            height=int(cam_raw.get("height", 720)),
            flip_horizontal=bool(cam_raw.get("flip_horizontal", True)),
            smoothing_alpha=float(cam_raw.get("smoothing_alpha", 0.4)),
        )
        mediapipe = MediaPipeConfig(
            min_detection_confidence=float(mp_raw.get("min_detection_confidence", 0.7)),
            min_tracking_confidence=float(mp_raw.get("min_tracking_confidence", 0.5)),
            refine_landmarks=bool(mp_raw.get("refine_landmarks", True)),
        )
        ui = UIConfig(
            show_avatar=bool(ui_raw.get("show_avatar", True)),
            show_landmarks=bool(ui_raw.get("show_landmarks", False)),
            enable_voice=bool(ui_raw.get("enable_voice", True)),
            theme=str(ui_raw.get("theme", "dark")),
            onboarding_complete=bool(ui_raw.get("onboarding_complete", False)),
            window_width=int(ui_raw.get("window_width", 1280)),
            window_height=int(ui_raw.get("window_height", 800)),
        )
        logging_cfg = LoggingConfig(level=str(log_raw.get("level", "INFO")))
        gestures = _build_gesture_configs(gest_raw)

        return AppConfig(
            camera=camera,
            mediapipe=mediapipe,
            ui=ui,
            logging=logging_cfg,
            gestures=gestures,
        )

    @staticmethod
    def _app_config_to_dict(config: AppConfig) -> dict[str, Any]:
        gestures_dict: dict[str, Any] = {}
        for name, g in config.gestures.items():
            gestures_dict[name] = {
                "enabled": g.enabled,
                "threshold": g.threshold,
                "cooldown_seconds": g.cooldown_seconds,
                "action_key": g.action_key,
                "extra": g.extra,
            }
        return {
            "camera": {
                "index": config.camera.index,
                "width": config.camera.width,
                "height": config.camera.height,
                "flip_horizontal": config.camera.flip_horizontal,
                "smoothing_alpha": config.camera.smoothing_alpha,
            },
            "mediapipe": {
                "min_detection_confidence": config.mediapipe.min_detection_confidence,
                "min_tracking_confidence": config.mediapipe.min_tracking_confidence,
                "refine_landmarks": config.mediapipe.refine_landmarks,
            },
            "ui": {
                "show_avatar": config.ui.show_avatar,
                "show_landmarks": config.ui.show_landmarks,
                "enable_voice": config.ui.enable_voice,
                "theme": config.ui.theme,
                "onboarding_complete": config.ui.onboarding_complete,
                "window_width": config.ui.window_width,
                "window_height": config.ui.window_height,
            },
            "logging": {"level": config.logging.level},
            "gestures": gestures_dict,
        }
