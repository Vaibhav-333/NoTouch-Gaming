"""Top-level gesture pipeline — owns camera, processor, gestures, and dispatcher."""

from __future__ import annotations

import logging
import threading
import time
from enum import Enum, auto
from typing import Callable

import cv2 as cv
import numpy as np
import pyttsx3
from PyQt6.QtCore import QObject, QTimer, pyqtSignal

from face_controller.config.schema import AppConfig
from face_controller.core.action_dispatcher import ActionDispatcher
from face_controller.core.frame_processor import FrameProcessor, ProcessedFrame
from face_controller.gestures import build_gesture_list
from face_controller.gestures.base import FrameContext, GestureResult

logger = logging.getLogger(__name__)


class ControlMode(Enum):
    """Operating modes selectable from the UI."""
    TEMPLE_RUN = auto()   # Normal: gestures fire real key presses
    DEMO       = auto()   # Show gesture feedback but send no keys
    CUSTOM     = auto()   # User-defined key mappings from config


class GesturePipeline(QObject):
    """Orchestrates the entire gesture recognition → action dispatch loop.

    Signals:
        frame_ready(ProcessedFrame):   New frame with optional landmarks.
        gesture_detected(GestureResult): A gesture was detected this frame.
        fps_updated(float):             Current processing FPS.
        face_status_changed(bool):      Face detected / lost.
    """

    frame_ready:         pyqtSignal = pyqtSignal(object)
    gesture_detected:    pyqtSignal = pyqtSignal(object)
    fps_updated:         pyqtSignal = pyqtSignal(float)
    face_status_changed: pyqtSignal = pyqtSignal(bool)

    def __init__(self, config: AppConfig, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._config     = config
        self._mode       = ControlMode.TEMPLE_RUN
        self._cap: cv.VideoCapture | None = None
        self._gestures   = build_gesture_list(config.gestures)
        self._dispatcher = ActionDispatcher()
        self._processor  = FrameProcessor(config, parent=self)
        self._voice      = _VoiceFeedback(enabled=config.ui.enable_voice)
        self._prev_face_detected: bool | None = None

        # QTimer drives the capture loop on the main thread
        self._capture_timer = QTimer(self)
        self._capture_timer.setInterval(1)   # ~1 ms, actual rate limited by camera FPS
        self._capture_timer.timeout.connect(self._capture_tick)

        self._processor.frame_ready.connect(self._on_frame_ready)

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def start(self) -> bool:
        """Open the camera and start processing.  Returns True on success."""
        cam_cfg = self._config.camera
        self._cap = cv.VideoCapture(cam_cfg.index)
        if not self._cap.isOpened():
            logger.error("Failed to open camera index=%d", cam_cfg.index)
            return False

        self._cap.set(cv.CAP_PROP_FRAME_WIDTH,  cam_cfg.width)
        self._cap.set(cv.CAP_PROP_FRAME_HEIGHT, cam_cfg.height)
        self._processor.start()
        self._capture_timer.start()
        logger.info("Pipeline started (camera=%d, mode=%s)", cam_cfg.index, self._mode.name)
        return True

    def stop(self) -> None:
        """Stop processing and release the camera."""
        self._capture_timer.stop()
        self._processor.stop()
        if self._cap and self._cap.isOpened():
            self._cap.release()
            self._cap = None
        logger.info("Pipeline stopped")

    # ------------------------------------------------------------------
    # Mode / dispatcher controls
    # ------------------------------------------------------------------

    def set_mode(self, mode: ControlMode) -> None:
        self._mode = mode
        self._dispatcher.set_enabled(mode == ControlMode.TEMPLE_RUN)
        logger.info("Mode changed to %s", mode.name)

    @property
    def mode(self) -> ControlMode:
        return self._mode

    def set_dispatch_enabled(self, enabled: bool) -> None:
        """Pause/resume key dispatch without changing mode (e.g. settings open)."""
        self._dispatcher.set_enabled(enabled and self._mode == ControlMode.TEMPLE_RUN)

    def reset_all_gestures(self) -> None:
        """Clear stateful history for all gesture plugins (recalibration)."""
        for g in self._gestures:
            g.reset()
        self._processor.reset_smoother()
        logger.info("All gesture histories reset")

    # ------------------------------------------------------------------
    # Private — capture & processing
    # ------------------------------------------------------------------

    def _capture_tick(self) -> None:
        """Called every timer tick: grab a frame and enqueue it."""
        if self._cap is None or not self._cap.isOpened():
            return
        ret, frame = self._cap.read()
        if not ret:
            logger.warning("Camera read failed")
            return
        if self._config.camera.flip_horizontal:
            frame = cv.flip(frame, 1)
        self._processor.enqueue(frame)

    def _on_frame_ready(self, processed: ProcessedFrame) -> None:
        """Receive a processed frame from the worker; run gestures; update UI."""
        # FPS
        self.fps_updated.emit(processed.fps)

        # Face detection status change
        face_now = processed.face_detected
        if face_now != self._prev_face_detected:
            self.face_status_changed.emit(face_now)
            self._prev_face_detected = face_now

        # Gesture evaluation
        if processed.landmarks is not None:
            h, w = processed.frame.shape[:2]
            ctx = FrameContext(
                frame_width=w,
                frame_height=h,
                fps=processed.fps,
            )
            for gesture in self._gestures:
                result = gesture.detect(processed.landmarks, ctx)
                if result.detected:
                    if self._mode == ControlMode.TEMPLE_RUN:
                        self._dispatcher.dispatch(result)
                    self._voice.announce(result.name, result.name.replace("_", " ").title())
                    self.gesture_detected.emit(result)
                else:
                    # Emit non-detected results too so the UI can show live confidence
                    self.gesture_detected.emit(result)

        # Forward frame to UI
        self.frame_ready.emit(processed)


class _VoiceFeedback:
    """Thread-safe text-to-speech with per-action cooldown.

    Unchanged behaviour from the original main.py VoiceFeedback class.
    """

    COOLDOWN = 1.0   # seconds

    def __init__(self, enabled: bool = True) -> None:
        self._enabled = enabled
        self._last: dict[str, float] = {}
        self._engine: pyttsx3.Engine | None = None
        if enabled:
            try:
                self._engine = pyttsx3.init()
                self._engine.setProperty("rate", 200)
                self._engine.setProperty("volume", 0.8)
            except Exception as exc:
                logger.warning("pyttsx3 init failed: %s", exc)
                self._engine = None

    def announce(self, action: str, text: str) -> None:
        if not self._enabled or self._engine is None:
            return
        now = time.time()
        if now - self._last.get(action, 0.0) < self.COOLDOWN:
            return
        self._last[action] = now
        threading.Thread(target=self._speak, args=(text,), daemon=True).start()

    def _speak(self, text: str) -> None:
        try:
            self._engine.say(text)
            self._engine.runAndWait()
        except Exception as exc:
            logger.debug("pyttsx3 speak error: %s", exc)
