"""Camera display widget — renders OpenCV BGR frames as a Qt label."""

from __future__ import annotations

import cv2 as cv
import numpy as np
from PyQt6.QtCore import Qt, pyqtSlot
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtWidgets import QLabel


class CameraWidget(QLabel):
    """Displays real-time OpenCV frames with aspect-ratio-preserving scaling.

    Usage::

        widget = CameraWidget()
        pipeline.frame_ready.connect(widget.update_frame)
    """

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMinimumSize(640, 480)
        self.setStyleSheet("background-color: #111122; border-radius: 6px;")
        self._show_landmarks: bool = False
        self._show_filter: bool    = False
        self._no_face_shown: bool  = False

        # Placeholder text
        self.setText("Starting camera…")
        self.setStyleSheet(
            "background-color: #111122; color: #585b70; "
            "font-size: 18px; border-radius: 6px;"
        )

    # ------------------------------------------------------------------

    @pyqtSlot(object)
    def update_frame(self, processed_frame) -> None:
        """Receive a ``ProcessedFrame`` and render it.

        Args:
            processed_frame: ``ProcessedFrame`` from ``FrameProcessor``.
        """
        frame = processed_frame.frame
        if frame is None:
            return

        display = frame.copy()

        # Draw MediaPipe landmarks if requested
        if self._show_landmarks and processed_frame.landmarks is not None:
            for pt in processed_frame.landmarks:
                cv.circle(display, (int(pt[0]), int(pt[1])), 1, (0, 255, 0), -1)

        # FPS overlay (always shown)
        fps = processed_frame.fps
        cv.putText(
            display, f"FPS: {fps:.0f}",
            (10, 25), cv.FONT_HERSHEY_SIMPLEX, 0.6, (180, 180, 180), 1,
        )

        # No-face warning
        if not processed_frame.face_detected:
            cv.putText(
                display, "No face detected",
                (10, display.shape[0] - 15),
                cv.FONT_HERSHEY_SIMPLEX, 0.7, (80, 80, 255), 2,
            )

        self._render(display)

    def set_show_landmarks(self, show: bool) -> None:
        self._show_landmarks = show

    def set_show_filter(self, show: bool) -> None:
        self._show_filter = show

    # ------------------------------------------------------------------

    def _render(self, bgr: np.ndarray) -> None:
        h, w, ch = bgr.shape
        rgb = cv.cvtColor(bgr, cv.COLOR_BGR2RGB)
        qt_img = QImage(rgb.data, w, h, w * ch, QImage.Format.Format_RGB888)
        pixmap  = QPixmap.fromImage(qt_img)
        scaled  = pixmap.scaled(
            self.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.setPixmap(scaled)
