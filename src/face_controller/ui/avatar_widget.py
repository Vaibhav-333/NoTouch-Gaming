"""Avatar display widget — renders the CartoonAvatar onto a QLabel."""

from __future__ import annotations

import cv2 as cv
import numpy as np
from PyQt6.QtCore import Qt, pyqtSlot
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtWidgets import QLabel, QSizePolicy, QVBoxLayout, QWidget

from face_controller.avatar.cartoon_avatar import CartoonAvatar
from face_controller.constants import (
    LEFT_EYE, RIGHT_EYE, RIGHT_EYEBROW, NOSE_INDEX,
)
from face_controller.utils.geometry import blink_ratio, distance, normalize_value


class AvatarWidget(QWidget):
    """Live cartoon avatar that mirrors the user's face expressions."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._avatar  = CartoonAvatar(canvas_size=(280, 280))
        self._enabled = True

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self._label = QLabel()
        self._label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._label.setFixedSize(280, 280)
        self._label.setStyleSheet("border-radius: 6px; background-color: #181825;")
        layout.addWidget(self._label)

        # Show neutral avatar on start
        self._render(0, 0, 0, 0, 0)

    # ------------------------------------------------------------------

    @pyqtSlot(object)
    def update_frame(self, processed_frame) -> None:
        """Compute avatar expression params from landmarks and re-render."""
        if not self._enabled:
            return

        if processed_frame.landmarks is None:
            self._render(0, 0, 0, 0, 0)
            return

        lm = processed_frame.landmarks
        w  = processed_frame.frame.shape[1]

        # Eyebrow raise (0–1)
        eyebrow_dist  = distance(lm[RIGHT_EYE[12]], lm[RIGHT_EYEBROW[2]])
        eyebrow_raise = normalize_value(eyebrow_dist, 20, 60)

        # Blink (0–1)
        left_blink_r  = blink_ratio(lm, LEFT_EYE)
        right_blink_r = blink_ratio(lm, RIGHT_EYE)
        blink_left    = normalize_value(8 - left_blink_r,  0, 8)
        blink_right   = normalize_value(8 - right_blink_r, 0, 8)

        # Head turn (-1 to +1)
        nose_x    = lm[NOSE_INDEX][0]
        center_x  = w // 2
        head_turn = max(-1.0, min(1.0, (nose_x - center_x) / (center_x + 1e-9)))

        # Mouth (driven by eyebrow as in original)
        mouth_open = eyebrow_raise * 0.5

        self._render(eyebrow_raise, blink_left, blink_right, head_turn, mouth_open)

    def set_enabled(self, enabled: bool) -> None:
        self._enabled = enabled

    # ------------------------------------------------------------------

    def _render(self, eyebrow_raise, blink_left, blink_right, head_turn, mouth_open) -> None:
        canvas  = self._avatar.render_avatar(
            eyebrow_raise, blink_left, blink_right, head_turn, mouth_open
        )
        h, w, ch = canvas.shape
        rgb     = cv.cvtColor(canvas, cv.COLOR_BGR2RGB)
        qt_img  = QImage(rgb.data, w, h, w * ch, QImage.Format.Format_RGB888)
        self._label.setPixmap(QPixmap.fromImage(qt_img))
