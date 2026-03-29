"""Gesture status panel — animated LED + confidence bar per gesture."""

from __future__ import annotations

from PyQt6.QtCore import QPropertyAnimation, QTimer, Qt, pyqtProperty, pyqtSlot
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QProgressBar, QSizePolicy,
    QVBoxLayout, QWidget,
)

from face_controller.gestures.base import GestureResult


# Mapping from gesture name → display info
_GESTURE_META: dict[str, dict] = {
    "eyebrow_raise":  {"label": "Raise Eyebrows", "key": "↑  Jump",   "color": "#f9e2af"},
    "double_blink":   {"label": "Both Eyes Blink", "key": "↓  Slide",  "color": "#cba6f7"},
    "head_turn_left": {"label": "Turn Head Left",  "key": "←  Left",   "color": "#89dceb"},
    "head_turn_right":{"label": "Turn Head Right", "key": "→  Right",  "color": "#a6e3a1"},
    "mouth_open":     {"label": "Open Mouth",       "key": "SPC Boost", "color": "#fab387"},
    "head_nod_up":    {"label": "Nod Up",           "key": "↑↑ Boost",  "color": "#f38ba8"},
    "head_nod_down":  {"label": "Nod Down",         "key": "↓↓ Action", "color": "#eba0ac"},
}


class GestureIndicator(QFrame):
    """Single gesture row: LED circle + name label + key badge + confidence bar."""

    LED_INACTIVE = "#313244"
    LED_ACTIVE   = "#a6e3a1"

    def __init__(self, gesture_name: str, parent=None) -> None:
        super().__init__(parent)
        meta = _GESTURE_META.get(gesture_name, {
            "label": gesture_name.replace("_", " ").title(),
            "key": "?",
            "color": "#89b4fa",
        })
        self._name  = gesture_name
        self._color = meta["color"]

        # ── Layout ──────────────────────────────────────────────────
        outer = QHBoxLayout(self)
        outer.setContentsMargins(8, 4, 8, 4)
        outer.setSpacing(10)

        # LED
        self._led = QLabel()
        self._led.setFixedSize(14, 14)
        self._led.setStyleSheet(
            f"background-color: {self.LED_INACTIVE}; border-radius: 7px;"
        )
        outer.addWidget(self._led)

        # Name
        name_lbl = QLabel(meta["label"])
        name_lbl.setMinimumWidth(130)
        name_lbl.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        outer.addWidget(name_lbl)

        # Key badge
        key_lbl = QLabel(meta["key"])
        key_lbl.setObjectName("keyBadge")
        key_lbl.setStyleSheet(
            f"color: {self._color}; font-family: monospace; font-weight: bold; font-size: 11px;"
        )
        key_lbl.setMinimumWidth(80)
        outer.addWidget(key_lbl)

        # Confidence bar
        self._bar = QProgressBar()
        self._bar.setRange(0, 100)
        self._bar.setValue(0)
        self._bar.setTextVisible(False)
        self._bar.setFixedWidth(80)
        outer.addWidget(self._bar)

        # Fade-out timer
        self._fade_timer = QTimer(self)
        self._fade_timer.setSingleShot(True)
        self._fade_timer.setInterval(400)
        self._fade_timer.timeout.connect(lambda: self._set_led(False))

    # ------------------------------------------------------------------

    @pyqtSlot(object)
    def update_result(self, result: GestureResult) -> None:
        if result.name != self._name:
            return
        pct = int(result.confidence * 100)
        self._bar.setValue(pct)
        if result.detected:
            self._set_led(True)
            self._fade_timer.start()   # will turn LED off after 400 ms

    def _set_led(self, active: bool) -> None:
        color = self.LED_ACTIVE if active else self.LED_INACTIVE
        self._led.setStyleSheet(
            f"background-color: {color}; border-radius: 7px;"
        )
        self._bar.setProperty("gesture", "active" if active else "")
        self._bar.style().unpolish(self._bar)
        self._bar.style().polish(self._bar)


class GestureStatusPanel(QWidget):
    """Vertical stack of ``GestureIndicator`` rows for all active gestures."""

    def __init__(self, gesture_names: list[str], parent=None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)

        # Section header
        header = QLabel("GESTURE STATUS")
        header.setObjectName("sectionLabel")
        layout.addWidget(header)

        self._indicators: dict[str, GestureIndicator] = {}
        for name in gesture_names:
            indicator = GestureIndicator(name)
            layout.addWidget(indicator)
            self._indicators[name] = indicator

        layout.addStretch()

    # ------------------------------------------------------------------

    @pyqtSlot(object)
    def update_gesture(self, result: GestureResult) -> None:
        """Route a ``GestureResult`` to the correct indicator."""
        indicator = self._indicators.get(result.name)
        if indicator:
            indicator.update_result(result)
