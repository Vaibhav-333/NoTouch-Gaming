"""Background-threaded MediaPipe frame processor.

The heavy FaceMesh inference runs in a worker thread so the main Qt event
loop is never blocked.  Frames are queued with a drop-oldest strategy to
prevent latency from building up.
"""

from __future__ import annotations

import logging
import queue
import threading
import time
from dataclasses import dataclass, field

import cv2 as cv
import mediapipe as mp
import numpy as np
from PyQt6.QtCore import QObject, pyqtSignal

from face_controller.config.schema import AppConfig
from face_controller.core.landmark_smoother import LandmarkSmoother

logger = logging.getLogger(__name__)


@dataclass
class ProcessedFrame:
    """Output of the worker thread for each processed frame."""
    frame: np.ndarray                          # Original BGR frame
    landmarks: np.ndarray | None               # (468, 2) int array or None
    fps: float = 0.0
    timestamp: float = field(default_factory=time.time)

    @property
    def face_detected(self) -> bool:
        return self.landmarks is not None


class FrameProcessor(QObject):
    """Worker that runs MediaPipe FaceMesh in a background thread.

    Usage::

        processor = FrameProcessor(config)
        processor.frame_ready.connect(some_slot)
        processor.start()
        ...
        processor.enqueue(frame)          # call from main thread
        ...
        processor.stop()
    """

    # Emitted from the worker thread; connects to UI slots via Qt queued connection
    frame_ready: pyqtSignal = pyqtSignal(object)

    def __init__(self, config: AppConfig, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._config        = config
        self._queue: queue.Queue[np.ndarray] = queue.Queue(maxsize=2)
        self._stop_event    = threading.Event()
        self._thread        = threading.Thread(
            target=self._worker, name="face-mesh-worker", daemon=True
        )
        self._fps_counter   = _FPSCounter()

    # ------------------------------------------------------------------
    # Public API (call from main thread)
    # ------------------------------------------------------------------

    def start(self) -> None:
        logger.info("FrameProcessor: starting worker thread")
        self._stop_event.clear()
        self._thread.start()

    def stop(self) -> None:
        logger.info("FrameProcessor: stopping worker thread")
        self._stop_event.set()
        self._thread.join(timeout=3.0)
        if self._thread.is_alive():
            logger.warning("FrameProcessor: worker thread did not exit cleanly")

    def enqueue(self, frame: np.ndarray) -> None:
        """Push a new frame for processing.  Drops the oldest frame if the queue is full."""
        if self._queue.full():
            try:
                self._queue.get_nowait()    # discard stale frame
            except queue.Empty:
                pass
        try:
            self._queue.put_nowait(frame)
        except queue.Full:
            pass                            # shouldn't happen after get, but be safe

    def reset_smoother(self) -> None:
        """Signal the worker to reset its EMA smoother (called on recalibration)."""
        self._reset_smoother = True

    # ------------------------------------------------------------------
    # Worker thread
    # ------------------------------------------------------------------

    def _worker(self) -> None:
        cfg = self._config
        face_mesh = mp.solutions.face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=cfg.mediapipe.refine_landmarks,
            min_detection_confidence=cfg.mediapipe.min_detection_confidence,
            min_tracking_confidence=cfg.mediapipe.min_tracking_confidence,
        )
        smoother = LandmarkSmoother(alpha=cfg.camera.smoothing_alpha)
        self._reset_smoother = False
        logger.info("FaceMesh initialised (detection=%.2f, tracking=%.2f)",
                    cfg.mediapipe.min_detection_confidence,
                    cfg.mediapipe.min_tracking_confidence)

        while not self._stop_event.is_set():
            # Check for reset request
            if self._reset_smoother:
                smoother.reset()
                self._reset_smoother = False
                logger.debug("LandmarkSmoother reset")

            try:
                frame = self._queue.get(timeout=0.05)
            except queue.Empty:
                continue

            rgb = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
            results = face_mesh.process(rgb)

            landmarks: np.ndarray | None = None
            if results.multi_face_landmarks:
                h, w = frame.shape[:2]
                raw = np.array(
                    [
                        (int(p.x * w), int(p.y * h))
                        for p in results.multi_face_landmarks[0].landmark
                    ],
                    dtype=np.int32,
                )
                landmarks = smoother.update(raw)

            fps = self._fps_counter.tick()
            processed = ProcessedFrame(frame=frame, landmarks=landmarks, fps=fps)
            self.frame_ready.emit(processed)

        face_mesh.close()
        logger.info("FaceMesh closed")


class _FPSCounter:
    """Simple rolling FPS estimator."""

    def __init__(self, window: int = 30) -> None:
        self._times: list[float] = []
        self._window = window

    def tick(self) -> float:
        now = time.perf_counter()
        self._times.append(now)
        if len(self._times) > self._window:
            self._times.pop(0)
        if len(self._times) < 2:
            return 0.0
        elapsed = self._times[-1] - self._times[0]
        return (len(self._times) - 1) / elapsed if elapsed > 0 else 0.0
