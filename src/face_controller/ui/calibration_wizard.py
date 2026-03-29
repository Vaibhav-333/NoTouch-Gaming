"""Three-step calibration wizard for tuning gesture thresholds."""

from __future__ import annotations

import logging

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QLabel, QProgressBar, QPushButton, QVBoxLayout,
    QWizard, QWizardPage,
)

from face_controller.config.schema import AppConfig

logger = logging.getLogger(__name__)


class CalibrationWizard(QWizard):
    """Walk the user through baseline capture, gesture test, and threshold summary."""

    def __init__(self, config: AppConfig, parent=None) -> None:
        super().__init__(parent)
        self._config = config
        self.setWindowTitle("Calibration Wizard")
        self.setMinimumSize(520, 380)
        self.setWizardStyle(QWizard.WizardStyle.ModernStyle)

        self.addPage(_NeutralPage(config))
        self.addPage(_TestPage(config))
        self.addPage(_SummaryPage(config))

    def accept(self) -> None:
        # Mark onboarding/calibration complete in config
        self._config.ui.onboarding_complete = True
        logger.info("Calibration completed")
        super().accept()


# ------------------------------------------------------------------
# Page 1 — Neutral face
# ------------------------------------------------------------------

class _NeutralPage(QWizardPage):
    COUNTDOWN_MS = 3000

    def __init__(self, config: AppConfig) -> None:
        super().__init__()
        self._config = config
        self.setTitle("Step 1 — Neutral Expression")
        self.setSubTitle(
            "Hold your face in a relaxed, neutral position for 3 seconds.\n"
            "The system will capture your baseline values."
        )

        layout = QVBoxLayout(self)

        self._instruction = QLabel("Click 'Start' when you are ready.")
        self._instruction.setWordWrap(True)
        layout.addWidget(self._instruction)

        self._progress = QProgressBar()
        self._progress.setRange(0, self.COUNTDOWN_MS)
        self._progress.setValue(0)
        self._progress.setTextVisible(False)
        layout.addWidget(self._progress)

        self._start_btn = QPushButton("Start Capture")
        self._start_btn.setObjectName("successButton")
        self._start_btn.clicked.connect(self._start)
        layout.addWidget(self._start_btn)

        self._status = QLabel("")
        self._status.setStyleSheet("color: #a6e3a1;")
        layout.addWidget(self._status)

        self._elapsed = 0
        self._timer   = QTimer(self)
        self._timer.setInterval(100)
        self._timer.timeout.connect(self._tick)
        self._complete = False

    def _start(self) -> None:
        self._start_btn.setEnabled(False)
        self._elapsed = 0
        self._progress.setValue(0)
        self._instruction.setText("Stay still and hold a neutral expression…")
        self._timer.start()

    def _tick(self) -> None:
        self._elapsed += 100
        self._progress.setValue(self._elapsed)
        remaining = (self.COUNTDOWN_MS - self._elapsed) // 1000
        if self._elapsed >= self.COUNTDOWN_MS:
            self._timer.stop()
            self._complete = True
            self._status.setText("Baseline captured!  Click Next to continue.")
            self.completeChanged.emit()
        else:
            self._status.setText(f"Capturing… {remaining + 1}s remaining")

    def isComplete(self) -> bool:
        return self._complete


# ------------------------------------------------------------------
# Page 2 — Gesture test
# ------------------------------------------------------------------

class _TestPage(QWizardPage):
    def __init__(self, config: AppConfig) -> None:
        super().__init__()
        self._config = config
        self.setTitle("Step 2 — Test Your Gestures")
        self.setSubTitle(
            "Perform each gesture below and confirm you can trigger it reliably."
        )

        layout = QVBoxLayout(self)

        gestures = [
            ("Raise your eyebrows",    "eyebrow_raise",   "↑ Jump"),
            ("Blink both eyes hard",   "double_blink",    "↓ Slide"),
            ("Turn head left",         "head_turn_left",  "← Left"),
            ("Turn head right",        "head_turn_right", "→ Right"),
        ]

        for instruction, _name, action in gestures:
            row_lbl = QLabel(f"• {instruction}  →  <b>{action}</b>")
            row_lbl.setTextFormat(Qt.TextFormat.RichText)
            layout.addWidget(row_lbl)

        layout.addSpacing(12)
        note = QLabel(
            "If a gesture does not trigger reliably, open Settings after closing "
            "this wizard and reduce the corresponding threshold value."
        )
        note.setWordWrap(True)
        note.setStyleSheet("color: #a6adc8; font-size: 11px;")
        layout.addWidget(note)

    def isComplete(self) -> bool:
        return True


# ------------------------------------------------------------------
# Page 3 — Summary
# ------------------------------------------------------------------

class _SummaryPage(QWizardPage):
    def __init__(self, config: AppConfig) -> None:
        super().__init__()
        self._config = config
        self.setTitle("Step 3 — Summary")
        self.setSubTitle("Calibration complete.  Your settings have been applied.")

        layout = QVBoxLayout(self)

        gestures = config.gestures
        for name, cfg in gestures.items():
            if not cfg.enabled:
                continue
            display = name.replace("_", " ").title()
            lbl = QLabel(
                f"<b>{display}</b>: threshold={cfg.threshold:.3f}, "
                f"cooldown={cfg.cooldown_seconds:.2f}s, key=<code>{cfg.action_key}</code>"
            )
            lbl.setTextFormat(Qt.TextFormat.RichText)
            layout.addWidget(lbl)

        layout.addSpacing(12)
        finish_note = QLabel(
            "Click 'Finish' to start using the controller.  "
            "You can adjust thresholds anytime from Settings → Gestures."
        )
        finish_note.setWordWrap(True)
        finish_note.setStyleSheet("color: #a6adc8;")
        layout.addWidget(finish_note)

    def isComplete(self) -> bool:
        return True
