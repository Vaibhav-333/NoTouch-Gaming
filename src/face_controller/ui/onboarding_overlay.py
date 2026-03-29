"""First-run onboarding overlay shown over the main window."""

from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor, QPainter
from PyQt6.QtWidgets import (
    QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QWidget,
)


_STEPS = [
    (
        "Welcome to Face Controller!",
        "Control games using only your face.\n\n"
        "No hands required — just look into your camera.",
    ),
    (
        "Four built-in gestures",
        "• Raise eyebrows  →  Jump ↑\n"
        "• Blink both eyes  →  Slide ↓\n"
        "• Turn head left   →  Move ←\n"
        "• Turn head right  →  Move →",
    ),
    (
        "Modes",
        "Use the Mode buttons to switch between:\n\n"
        "  Game Mode  — gestures fire real key presses\n"
        "  Demo       — see gesture feedback without key presses\n"
        "  Custom     — use your own key mappings from Settings",
    ),
    (
        "Customise thresholds",
        "Open Settings (⚙) to tune sensitivity, cooldown timers,\n"
        "and key mappings without touching any code.",
    ),
    (
        "You're all set!",
        "Start your game, switch to Game Mode,\n"
        "and click Start.  Good luck!",
    ),
]


class OnboardingOverlay(QWidget):
    """Semi-transparent step-by-step guide rendered over the main window."""

    finished: pyqtSignal = pyqtSignal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._step = 0

        layout = QVBoxLayout(self)
        layout.setContentsMargins(60, 60, 60, 60)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Card container
        self._card = QWidget()
        self._card.setStyleSheet(
            "background-color: rgba(30, 30, 46, 220);"
            "border-radius: 16px;"
            "border: 1px solid #45475a;"
        )
        card_layout = QVBoxLayout(self._card)
        card_layout.setContentsMargins(32, 28, 32, 24)
        card_layout.setSpacing(16)

        # Step indicator
        self._step_lbl = QLabel()
        self._step_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._step_lbl.setStyleSheet("color: #6c7086; font-size: 11px;")
        card_layout.addWidget(self._step_lbl)

        # Title
        self._title_lbl = QLabel()
        self._title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._title_lbl.setStyleSheet(
            "color: #89b4fa; font-size: 20px; font-weight: bold;"
        )
        card_layout.addWidget(self._title_lbl)

        # Body
        self._body_lbl = QLabel()
        self._body_lbl.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self._body_lbl.setWordWrap(True)
        self._body_lbl.setStyleSheet("color: #cdd6f4; font-size: 13px; line-height: 1.5;")
        card_layout.addWidget(self._body_lbl)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)

        self._skip_btn = QPushButton("Skip Tutorial")
        self._skip_btn.setObjectName("dangerButton")
        self._skip_btn.clicked.connect(self._finish)
        btn_row.addWidget(self._skip_btn)

        btn_row.addStretch()

        self._next_btn = QPushButton("Next →")
        self._next_btn.setObjectName("successButton")
        self._next_btn.clicked.connect(self._next_step)
        btn_row.addWidget(self._next_btn)

        card_layout.addLayout(btn_row)
        layout.addWidget(self._card)

        self._refresh()

    def _refresh(self) -> None:
        total = len(_STEPS)
        self._step_lbl.setText(f"Step {self._step + 1} of {total}")
        title, body = _STEPS[self._step]
        self._title_lbl.setText(title)
        self._body_lbl.setText(body)
        is_last = self._step == total - 1
        self._next_btn.setText("Get Started!" if is_last else "Next →")

    def _next_step(self) -> None:
        if self._step < len(_STEPS) - 1:
            self._step += 1
            self._refresh()
        else:
            self._finish()

    def _finish(self) -> None:
        self.hide()
        self.finished.emit()

    def paintEvent(self, event) -> None:
        """Draw a semi-transparent dark backdrop behind the card."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor(0, 0, 0, 160))
        super().paintEvent(event)
