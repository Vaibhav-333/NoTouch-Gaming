"""Main application window — ties together the pipeline, camera view, and all panels."""

from __future__ import annotations

import logging
import subprocess
import sys
from pathlib import Path

from PyQt6.QtCore import Qt, QTimer, pyqtSlot
from PyQt6.QtGui import QAction, QIcon
from PyQt6.QtWidgets import (
    QApplication, QHBoxLayout, QLabel, QMainWindow,
    QMessageBox, QPushButton, QSplitter, QVBoxLayout, QWidget,
)

from face_controller.config.loader import ConfigLoader
from face_controller.config.schema import AppConfig
from face_controller.core.pipeline import ControlMode, GesturePipeline
from face_controller.gestures import build_gesture_list

from .avatar_widget import AvatarWidget
from .calibration_wizard import CalibrationWizard
from .camera_widget import CameraWidget
from .gesture_panel import GestureStatusPanel
from .mode_switcher import ModeSwitcher
from .onboarding_overlay import OnboardingOverlay
from .settings_dialog import SettingsDialog
from .status_bar import AppStatusBar

logger = logging.getLogger(__name__)

_MODE_MAP = {
    "temple_run": ControlMode.TEMPLE_RUN,
    "demo":       ControlMode.DEMO,
    "custom":     ControlMode.CUSTOM,
}


class MainWindow(QMainWindow):
    """Top-level application window."""

    def __init__(self, config: AppConfig, loader: ConfigLoader) -> None:
        super().__init__()
        self._config  = config
        self._loader  = loader
        self._running = False

        self.setWindowTitle("Face Controller")
        self.resize(config.ui.window_width, config.ui.window_height)
        self.setMinimumSize(960, 600)

        # ── Pipeline ────────────────────────────────────────────────
        self._pipeline = GesturePipeline(config, parent=self)

        # ── Central widget ───────────────────────────────────────────
        central = QWidget()
        self.setCentralWidget(central)
        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(8, 4, 8, 4)
        root_layout.setSpacing(4)

        # Title bar row
        root_layout.addLayout(self._build_title_bar())

        # Main splitter
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setHandleWidth(2)
        root_layout.addWidget(splitter, stretch=1)

        # Left: camera
        self._camera = CameraWidget()
        splitter.addWidget(self._camera)

        # Right: control panel
        splitter.addWidget(self._build_right_panel())
        splitter.setSizes([750, 300])

        # ── Status bar ───────────────────────────────────────────────
        self._status_bar = AppStatusBar()
        self.setStatusBar(self._status_bar)

        # ── Menu bar ─────────────────────────────────────────────────
        self._build_menus()

        # ── Wire signals ─────────────────────────────────────────────
        self._pipeline.frame_ready.connect(self._camera.update_frame)
        self._pipeline.frame_ready.connect(self._avatar.update_frame)
        self._pipeline.gesture_detected.connect(self._gesture_panel.update_gesture)
        self._pipeline.fps_updated.connect(self._status_bar.set_fps)
        self._pipeline.face_status_changed.connect(self._status_bar.set_face_detected)

        # ── Onboarding ───────────────────────────────────────────────
        if not config.ui.onboarding_complete:
            self._overlay = OnboardingOverlay(self)
            self._overlay.finished.connect(self._on_onboarding_done)
            QTimer.singleShot(400, self._show_overlay)
        else:
            self._overlay = None

        logger.info("MainWindow initialised")

    # ------------------------------------------------------------------
    # Builder helpers
    # ------------------------------------------------------------------

    def _build_title_bar(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setContentsMargins(4, 4, 4, 4)

        title = QLabel("Face Controller")
        title.setObjectName("titleLabel")
        row.addWidget(title)

        subtitle = QLabel("— Gesture Game Controller")
        subtitle.setStyleSheet("color: #6c7086; font-size: 14px;")
        row.addWidget(subtitle)

        row.addStretch()

        # Start / Stop
        self._start_btn = QPushButton("▶  Start")
        self._start_btn.setObjectName("successButton")
        self._start_btn.setMinimumWidth(100)
        self._start_btn.clicked.connect(self._toggle_pipeline)
        row.addWidget(self._start_btn)

        # Settings shortcut
        settings_btn = QPushButton("⚙  Settings")
        settings_btn.clicked.connect(self._open_settings)
        row.addWidget(settings_btn)

        return row

    def _build_right_panel(self) -> QWidget:
        panel = QWidget()
        panel.setMaximumWidth(340)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(6, 0, 0, 0)
        layout.setSpacing(10)

        # Mode switcher
        self._mode_switcher = ModeSwitcher()
        self._mode_switcher.mode_changed.connect(self._on_mode_changed)
        layout.addWidget(self._mode_switcher)

        # Gesture status panel — show all enabled gesture names
        gesture_names = [
            name for name, cfg in self._config.gestures.items() if cfg.enabled
        ]
        self._gesture_panel = GestureStatusPanel(gesture_names)
        layout.addWidget(self._gesture_panel)

        # Avatar
        avatar_label = QLabel("AVATAR")
        avatar_label.setObjectName("sectionLabel")
        layout.addWidget(avatar_label)

        self._avatar = AvatarWidget()
        self._avatar.set_enabled(self._config.ui.show_avatar)
        layout.addWidget(self._avatar, alignment=Qt.AlignmentFlag.AlignHCenter)

        layout.addStretch()
        return panel

    def _build_menus(self) -> None:
        bar = self.menuBar()

        # File menu
        file_menu = bar.addMenu("&File")

        start_action = QAction("Start / Stop", self)
        start_action.setShortcut("Ctrl+R")
        start_action.triggered.connect(self._toggle_pipeline)
        file_menu.addAction(start_action)

        settings_action = QAction("Settings…", self)
        settings_action.setShortcut("Ctrl+,")
        settings_action.triggered.connect(self._open_settings)
        file_menu.addAction(settings_action)

        file_menu.addSeparator()

        quit_action = QAction("Quit", self)
        quit_action.setShortcut("Ctrl+Q")
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)

        # Mode menu
        mode_menu = bar.addMenu("&Mode")
        for mode_id, label in [("temple_run", "Game Mode"),
                                 ("demo", "Demo"),
                                 ("custom", "Custom")]:
            act = QAction(label, self)
            act.triggered.connect(lambda checked, m=mode_id: self._mode_switcher.set_mode(m))
            mode_menu.addAction(act)

        # Help menu
        help_menu = bar.addMenu("&Help")

        cal_action = QAction("Calibration Wizard…", self)
        cal_action.triggered.connect(self._open_calibration)
        help_menu.addAction(cal_action)

        tour_action = QAction("Show Tutorial", self)
        tour_action.triggered.connect(self._show_overlay)
        help_menu.addAction(tour_action)

        log_action = QAction("Open Log File", self)
        log_action.triggered.connect(self._open_log)
        help_menu.addAction(log_action)

        help_menu.addSeparator()

        about_action = QAction("About Face Controller", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    # ------------------------------------------------------------------
    # Slots
    # ------------------------------------------------------------------

    def _toggle_pipeline(self) -> None:
        if self._running:
            self._pipeline.stop()
            self._running = False
            self._start_btn.setText("▶  Start")
            self._start_btn.setObjectName("successButton")
            self._status_bar.showMessage("Stopped", 3000)
        else:
            ok = self._pipeline.start()
            if ok:
                self._running = True
                self._start_btn.setText("■  Stop")
                self._start_btn.setObjectName("dangerButton")
                self._status_bar.showMessage("Running…", 2000)
            else:
                QMessageBox.critical(
                    self, "Camera Error",
                    f"Could not open camera index {self._config.camera.index}.\n"
                    "Check Settings → Camera and try a different device index.",
                )
        # Refresh button style
        self._start_btn.style().unpolish(self._start_btn)
        self._start_btn.style().polish(self._start_btn)

    @pyqtSlot(str)
    def _on_mode_changed(self, mode_id: str) -> None:
        mode = _MODE_MAP.get(mode_id, ControlMode.TEMPLE_RUN)
        self._pipeline.set_mode(mode)
        self._status_bar.set_mode(mode_id.replace("_", " ").title())
        logger.info("Mode changed: %s", mode_id)

    def _open_settings(self) -> None:
        # Pause dispatch while dialog is open
        self._pipeline.set_dispatch_enabled(False)
        dlg = SettingsDialog(self._config, self._loader, parent=self)
        dlg.exec()
        # Re-apply avatar visibility in case it changed
        self._avatar.set_enabled(self._config.ui.show_avatar)
        self._camera.set_show_landmarks(self._config.ui.show_landmarks)
        self._pipeline.set_dispatch_enabled(True)

    def _open_calibration(self) -> None:
        self._pipeline.set_dispatch_enabled(False)
        wiz = CalibrationWizard(self._config, parent=self)
        wiz.exec()
        self._pipeline.reset_all_gestures()
        self._pipeline.set_dispatch_enabled(True)

    def _on_onboarding_done(self) -> None:
        self._config.ui.onboarding_complete = True
        try:
            self._loader.save_user(self._config)
        except Exception:
            pass

    def _show_overlay(self) -> None:
        if self._overlay is None:
            self._overlay = OnboardingOverlay(self)
            self._overlay.finished.connect(self._on_onboarding_done)
        self._overlay.setGeometry(self.rect())
        self._overlay.show()
        self._overlay.raise_()

    def _open_log(self) -> None:
        log_path = Path.home() / ".face_controller" / "logs" / "face_controller.log"
        if log_path.exists():
            if sys.platform == "win32":
                subprocess.Popen(["notepad.exe", str(log_path)])
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(log_path)])
            else:
                subprocess.Popen(["xdg-open", str(log_path)])
        else:
            QMessageBox.information(self, "Log", "No log file found yet.")

    def _show_about(self) -> None:
        QMessageBox.about(
            self,
            "About Face Controller",
            "<h3>Face Controller v1.0.0</h3>"
            "<p>Gesture-based game controller using MediaPipe Face Mesh.</p>"
            "<p>Control games using your face — no hands required.</p>"
            "<p><b>Gestures:</b><br>"
            "• Raise eyebrows → Jump<br>"
            "• Blink both eyes → Slide<br>"
            "• Turn head left → Move left<br>"
            "• Turn head right → Move right</p>",
        )

    # ------------------------------------------------------------------
    # Window events
    # ------------------------------------------------------------------

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if self._overlay and self._overlay.isVisible():
            self._overlay.setGeometry(self.rect())

    def closeEvent(self, event) -> None:
        if self._running:
            self._pipeline.stop()
        # Save window size
        self._config.ui.window_width  = self.width()
        self._config.ui.window_height = self.height()
        try:
            self._loader.save_user(self._config)
        except Exception:
            pass
        logger.info("Application closed")
        event.accept()
