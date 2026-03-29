"""Custom status bar with FPS display and face-detection LED."""

from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSlot
from PyQt6.QtWidgets import QLabel, QStatusBar


class AppStatusBar(QStatusBar):
    """Status bar with FPS counter, face-detection indicator, and mode label."""

    LED_GREEN = "background-color:#a6e3a1; border-radius:5px; min-width:10px; max-width:10px; min-height:10px; max-height:10px;"
    LED_RED   = "background-color:#f38ba8; border-radius:5px; min-width:10px; max-width:10px; min-height:10px; max-height:10px;"

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setSizeGripEnabled(False)

        # Face detection LED
        self._face_led = QLabel()
        self._face_led.setStyleSheet(self.LED_RED)
        self._face_led.setToolTip("Face detection status")
        self.addWidget(self._face_led)

        # Face status text
        self._face_lbl = QLabel("No face")
        self._face_lbl.setStyleSheet("color: #a6adc8; font-size: 11px;")
        self.addWidget(self._face_lbl)

        # Separator
        sep = QLabel(" │ ")
        sep.setStyleSheet("color: #45475a;")
        self.addWidget(sep)

        # FPS
        self._fps_lbl = QLabel("FPS: —")
        self._fps_lbl.setObjectName("fpsLabel")
        self.addWidget(self._fps_lbl)

        # Mode label (right-aligned)
        self._mode_lbl = QLabel("Mode: Game Mode")
        self._mode_lbl.setObjectName("modeLabel")
        self.addPermanentWidget(self._mode_lbl)

    # ------------------------------------------------------------------

    @pyqtSlot(float)
    def set_fps(self, fps: float) -> None:
        self._fps_lbl.setText(f"FPS: {fps:.0f}")

    @pyqtSlot(bool)
    def set_face_detected(self, detected: bool) -> None:
        if detected:
            self._face_led.setStyleSheet(self.LED_GREEN)
            self._face_lbl.setText("Face OK")
        else:
            self._face_led.setStyleSheet(self.LED_RED)
            self._face_lbl.setText("No face")

    def set_mode(self, mode_name: str) -> None:
        self._mode_lbl.setText(f"Mode: {mode_name}")
