"""Type-safe dataclass schema for application configuration."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class GestureConfig:
    """Per-gesture settings."""
    name: str = ""
    enabled: bool = True
    threshold: float = 1.0
    cooldown_seconds: float = 0.5
    action_key: str = ""
    # Extra gesture-specific parameters (e.g. history_len for head-turn)
    extra: dict = field(default_factory=dict)


@dataclass
class CameraConfig:
    """Camera / capture settings."""
    index: int = 0
    width: int = 1280
    height: int = 720
    flip_horizontal: bool = True   # Mirror the feed (feels natural for selfie use)
    smoothing_alpha: float = 0.4   # EMA alpha: 1.0 = no smoothing, 0.2 = very smooth


@dataclass
class MediaPipeConfig:
    """MediaPipe FaceMesh initialisation parameters."""
    min_detection_confidence: float = 0.7
    min_tracking_confidence: float = 0.5
    refine_landmarks: bool = True


@dataclass
class UIConfig:
    """User interface preferences."""
    show_avatar: bool = True
    show_landmarks: bool = False
    enable_voice: bool = True
    theme: str = "dark"            # "dark" | "light"
    onboarding_complete: bool = False
    window_width: int = 1280
    window_height: int = 800


@dataclass
class LoggingConfig:
    level: str = "INFO"            # DEBUG / INFO / WARNING / ERROR


@dataclass
class AppConfig:
    """Root application configuration."""
    camera: CameraConfig = field(default_factory=CameraConfig)
    mediapipe: MediaPipeConfig = field(default_factory=MediaPipeConfig)
    ui: UIConfig = field(default_factory=UIConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    gestures: dict[str, GestureConfig] = field(default_factory=dict)
