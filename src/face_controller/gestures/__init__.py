"""Gesture plugin registry — auto-discovers all BaseGesture subclasses."""

from __future__ import annotations

import importlib
import logging
import pkgutil
from typing import TYPE_CHECKING

from face_controller.config.schema import GestureConfig

from .base import BaseGesture, FrameContext, GestureResult

if TYPE_CHECKING:
    pass

logger = logging.getLogger(__name__)

# Explicit imports ensure the modules are loaded (and thus registered)
from .eyebrow_raise  import EyebrowRaiseGesture   # noqa: F401, E402
from .double_blink   import DoubleBlink            # noqa: F401, E402
from .head_turn_left import HeadTurnLeft           # noqa: F401, E402
from .head_turn_right import HeadTurnRight         # noqa: F401, E402
from .mouth_open     import MouthOpen              # noqa: F401, E402
from .head_nod_up    import HeadNodUp              # noqa: F401, E402
from .head_nod_down  import HeadNodDown            # noqa: F401, E402


_GESTURE_CLASSES: dict[str, type[BaseGesture]] = {
    "eyebrow_raise":   EyebrowRaiseGesture,
    "double_blink":    DoubleBlink,
    "head_turn_left":  HeadTurnLeft,
    "head_turn_right": HeadTurnRight,
    "mouth_open":      MouthOpen,
    "head_nod_up":     HeadNodUp,
    "head_nod_down":   HeadNodDown,
}


def build_gesture_list(configs: dict[str, GestureConfig]) -> list[BaseGesture]:
    """Instantiate enabled gestures from a config dict.

    Args:
        configs: Mapping from gesture name → ``GestureConfig``.

    Returns:
        List of instantiated, enabled ``BaseGesture`` objects.
    """
    instances: list[BaseGesture] = []
    for name, cls in _GESTURE_CLASSES.items():
        cfg = configs.get(name)
        if cfg is None:
            cfg = cls.get_default_config()
        if not cfg.enabled:
            logger.debug("Gesture '%s' is disabled — skipping", name)
            continue
        instances.append(cls(cfg))
        logger.debug("Gesture '%s' loaded (key=%s, threshold=%s)",
                     name, cfg.action_key, cfg.threshold)
    return instances


__all__ = [
    "BaseGesture",
    "FrameContext",
    "GestureResult",
    "build_gesture_list",
]
