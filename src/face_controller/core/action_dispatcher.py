"""Maps detected gestures to keyboard actions via PyAutoGUI."""

from __future__ import annotations

import logging

import pyautogui

from face_controller.gestures.base import GestureResult

logger = logging.getLogger(__name__)

# Disable the fail-safe corner that can interfere during full-screen gameplay
pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0.0   # Remove the default 0.1 s inter-call pause


class ActionDispatcher:
    """Fire keyboard events for detected gestures.

    The dispatcher can be paused (e.g. while a settings dialog is open)
    so no stray key-presses leak into the focused window.
    """

    def __init__(self) -> None:
        self._enabled: bool = True

    # ------------------------------------------------------------------

    def dispatch(self, result: GestureResult) -> None:
        """Press the mapped key if the gesture was detected and dispatch is enabled.

        Args:
            result: ``GestureResult`` from a gesture plugin.
        """
        if not self._enabled or not result.detected:
            return
        key = result.action_key
        if key:
            logger.debug(
                "Key press: key=%r  gesture=%s  confidence=%.2f",
                key, result.name, result.confidence,
            )
            try:
                pyautogui.press(key)
            except Exception as exc:           # pragma: no cover
                logger.warning("pyautogui.press(%r) failed: %s", key, exc)

    # ------------------------------------------------------------------

    def set_enabled(self, enabled: bool) -> None:
        """Enable or disable key dispatch globally.

        Args:
            enabled: ``False`` to pause all dispatch (e.g. settings open).
        """
        self._enabled = enabled
        logger.debug("ActionDispatcher enabled=%s", enabled)

    @property
    def is_enabled(self) -> bool:
        return self._enabled
