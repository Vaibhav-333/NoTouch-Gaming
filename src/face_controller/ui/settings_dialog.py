"""Settings dialog — three-tab QDialog for gesture, camera, and UI settings."""

from __future__ import annotations

import copy
import logging
from typing import Any

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QDialogButtonBox, QDoubleSpinBox,
    QFormLayout, QGroupBox, QHBoxLayout, QKeySequenceEdit, QLabel,
    QScrollArea, QSlider, QTabWidget, QVBoxLayout, QWidget,
)

from face_controller.config.loader import ConfigLoader
from face_controller.config.schema import AppConfig

logger = logging.getLogger(__name__)

# Gesture display names for the settings tab
_GESTURE_LABELS: dict[str, str] = {
    "eyebrow_raise":   "Raise Eyebrows → Jump ↑",
    "double_blink":    "Both Eyes Blink → Slide ↓",
    "head_turn_left":  "Turn Head Left → Move ←",
    "head_turn_right": "Turn Head Right → Move →",
    "mouth_open":      "Open Mouth → Boost (disabled by default)",
    "head_nod_up":     "Nod Up → Custom action (disabled by default)",
    "head_nod_down":   "Nod Down → Custom action (disabled by default)",
}


class SettingsDialog(QDialog):
    """Dialog for editing application settings.

    Opens a snapshot of the current ``AppConfig``; changes are applied
    only when the user clicks **Apply** or **OK**.  **Cancel** discards all edits.
    """

    def __init__(self, config: AppConfig, loader: ConfigLoader, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.setMinimumSize(620, 540)
        self.setModal(True)

        self._loader      = loader
        self._config      = config
        # Deep-copy so we can revert on Cancel
        self._original    = copy.deepcopy(config)

        # ── Root layout ──────────────────────────────────────────────
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)

        tabs = QTabWidget()
        root.addWidget(tabs)

        tabs.addTab(self._build_gesture_tab(), "Gestures")
        tabs.addTab(self._build_camera_tab(),  "Camera")
        tabs.addTab(self._build_ui_tab(),       "Interface")

        # ── Dialog buttons ───────────────────────────────────────────
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Apply
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._on_ok)
        buttons.rejected.connect(self.reject)
        buttons.button(QDialogButtonBox.StandardButton.Apply).clicked.connect(self._on_apply)
        root.addWidget(buttons)

    # ------------------------------------------------------------------
    # Tab builders
    # ------------------------------------------------------------------

    def _build_gesture_tab(self) -> QWidget:
        from PyQt6.QtGui import QKeySequence

        container = QWidget()
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(8, 8, 8, 8)
        container_layout.setSpacing(8)

        self._gesture_widgets: dict[str, dict] = {}

        for name, label in _GESTURE_LABELS.items():
            cfg = self._config.gestures.get(name)
            if cfg is None:
                continue

            group = QGroupBox(label)
            form  = QFormLayout(group)
            form.setContentsMargins(12, 14, 12, 10)
            form.setHorizontalSpacing(16)
            form.setVerticalSpacing(8)
            form.setLabelAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)

            # Enabled checkbox
            chk = QCheckBox("Enable this gesture")
            chk.setChecked(cfg.enabled)
            form.addRow(chk)

            # Threshold
            threshold_spin = QDoubleSpinBox()
            threshold_spin.setRange(0.001, 200.0)
            threshold_spin.setDecimals(3)
            threshold_spin.setSingleStep(0.5)
            threshold_spin.setValue(cfg.threshold)
            threshold_spin.setMinimumWidth(120)
            form.addRow("Threshold:", threshold_spin)

            # Cooldown
            cooldown_spin = QDoubleSpinBox()
            cooldown_spin.setRange(0.1, 5.0)
            cooldown_spin.setDecimals(2)
            cooldown_spin.setSingleStep(0.05)
            cooldown_spin.setValue(cfg.cooldown_seconds)
            cooldown_spin.setMinimumWidth(120)
            form.addRow("Cooldown (s):", cooldown_spin)

            # Key
            key_edit = QKeySequenceEdit()
            key_edit.setMaximumWidth(160)
            try:
                key_edit.setKeySequence(QKeySequence(cfg.action_key))
            except Exception:
                pass
            form.addRow("Key mapping:", key_edit)

            container_layout.addWidget(group)
            self._gesture_widgets[name] = {
                "enabled":  chk,
                "threshold": threshold_spin,
                "cooldown":  cooldown_spin,
                "key":       key_edit,
            }

        container_layout.addStretch()

        scroll = QScrollArea()
        scroll.setWidget(container)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        return scroll

    def _build_camera_tab(self) -> QWidget:
        page   = QWidget()
        form   = QFormLayout(page)
        form.setContentsMargins(12, 12, 12, 12)
        form.setVerticalSpacing(12)
        cam    = self._config.camera

        # Camera index
        self._cam_index = QComboBox()
        for i in range(4):
            self._cam_index.addItem(f"Camera {i}", i)
        self._cam_index.setCurrentIndex(cam.index)
        form.addRow("Camera device:", self._cam_index)

        # Resolution
        self._resolution = QComboBox()
        for label, w, h in [("640×480", 640, 480), ("1280×720", 1280, 720),
                             ("1920×1080", 1920, 1080)]:
            self._resolution.addItem(label, (w, h))
        for i in range(self._resolution.count()):
            if self._resolution.itemData(i) == (cam.width, cam.height):
                self._resolution.setCurrentIndex(i)
                break
        form.addRow("Resolution:", self._resolution)

        # Flip
        self._flip = QCheckBox("Mirror camera (recommended)")
        self._flip.setChecked(cam.flip_horizontal)
        form.addRow(self._flip)

        # Smoothing alpha
        smooth_layout = QHBoxLayout()
        lbl_stable = QLabel("Stable")
        lbl_stable.setStyleSheet("color: #a6adc8; font-size: 11px;")
        self._smooth_slider = QSlider(Qt.Orientation.Horizontal)
        self._smooth_slider.setRange(10, 100)
        self._smooth_slider.setValue(int(cam.smoothing_alpha * 100))
        self._smooth_slider.setTickInterval(10)
        lbl_resp = QLabel("Responsive")
        lbl_resp.setStyleSheet("color: #a6adc8; font-size: 11px;")
        smooth_layout.addWidget(lbl_stable)
        smooth_layout.addWidget(self._smooth_slider)
        smooth_layout.addWidget(lbl_resp)
        form.addRow("Smoothing:", smooth_layout)

        # MediaPipe confidence
        self._detect_conf = QDoubleSpinBox()
        self._detect_conf.setRange(0.1, 1.0)
        self._detect_conf.setSingleStep(0.05)
        self._detect_conf.setValue(self._config.mediapipe.min_detection_confidence)
        form.addRow("Detection confidence:", self._detect_conf)

        self._track_conf = QDoubleSpinBox()
        self._track_conf.setRange(0.1, 1.0)
        self._track_conf.setSingleStep(0.05)
        self._track_conf.setValue(self._config.mediapipe.min_tracking_confidence)
        form.addRow("Tracking confidence:", self._track_conf)

        return page

    def _build_ui_tab(self) -> QWidget:
        page   = QWidget()
        form   = QFormLayout(page)
        form.setContentsMargins(12, 12, 12, 12)
        form.setVerticalSpacing(12)
        ui = self._config.ui

        self._show_avatar    = QCheckBox("Show cartoon avatar")
        self._show_avatar.setChecked(ui.show_avatar)
        form.addRow(self._show_avatar)

        self._show_landmarks = QCheckBox("Show face landmarks overlay")
        self._show_landmarks.setChecked(ui.show_landmarks)
        form.addRow(self._show_landmarks)

        self._voice = QCheckBox("Enable voice feedback")
        self._voice.setChecked(ui.enable_voice)
        form.addRow(self._voice)

        return page

    # ------------------------------------------------------------------
    # Apply / OK / Cancel
    # ------------------------------------------------------------------

    def _collect_into_config(self) -> None:
        """Read all widget values back into ``self._config``."""
        # Gestures
        for name, widgets in self._gesture_widgets.items():
            cfg = self._config.gestures.get(name)
            if cfg is None:
                continue
            cfg.enabled         = widgets["enabled"].isChecked()
            cfg.threshold       = widgets["threshold"].value()
            cfg.cooldown_seconds = widgets["cooldown"].value()
            ks = widgets["key"].keySequence().toString().lower().strip()
            if ks:
                cfg.action_key = ks

        # Camera
        self._config.camera.index          = self._cam_index.currentData()
        res = self._resolution.currentData()
        if res:
            self._config.camera.width, self._config.camera.height = res
        self._config.camera.flip_horizontal = self._flip.isChecked()
        self._config.camera.smoothing_alpha = self._smooth_slider.value() / 100.0
        self._config.mediapipe.min_detection_confidence = self._detect_conf.value()
        self._config.mediapipe.min_tracking_confidence  = self._track_conf.value()

        # UI
        self._config.ui.show_avatar    = self._show_avatar.isChecked()
        self._config.ui.show_landmarks = self._show_landmarks.isChecked()
        self._config.ui.enable_voice   = self._voice.isChecked()

    def _on_apply(self) -> None:
        self._collect_into_config()
        try:
            self._loader.save_user(self._config)
            logger.info("Settings saved")
        except Exception as exc:
            logger.error("Failed to save settings: %s", exc)

    def _on_ok(self) -> None:
        self._on_apply()
        self.accept()
