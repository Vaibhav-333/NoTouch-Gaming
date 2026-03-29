# CLAUDE.md — System Architecture & Design Decisions

This document is intended for AI assistants, maintainers, and contributors who want to understand the system deeply before making changes.

---

## Overview

**Face Controller** is a real-time gesture recognition system that maps facial expressions and head movements to keyboard inputs for game control. It uses MediaPipe Face Mesh to track 468 facial landmarks per frame.

---

## Directory Structure

```
src/face_controller/
├── __init__.py
├── constants.py             # MediaPipe landmark index constants ONLY
├── core/
│   ├── pipeline.py          # GesturePipeline — top-level orchestrator
│   ├── frame_processor.py   # FrameProcessor — MediaPipe in a worker thread
│   ├── landmark_smoother.py # LandmarkSmoother — EMA per landmark
│   └── action_dispatcher.py # ActionDispatcher — pyautogui.press(key)
├── gestures/
│   ├── __init__.py          # build_gesture_list() registry
│   ├── base.py              # BaseGesture, GestureResult, FrameContext
│   ├── eyebrow_raise.py     # EyebrowRaiseGesture → UP key
│   ├── double_blink.py      # DoubleBlink → DOWN key
│   ├── head_turn_left.py    # HeadTurnLeft → LEFT key
│   ├── head_turn_right.py   # HeadTurnRight → RIGHT key
│   ├── mouth_open.py        # MouthOpen → configurable (disabled)
│   ├── head_nod_up.py       # HeadNodUp → configurable (disabled)
│   └── head_nod_down.py     # HeadNodDown → configurable (disabled)
├── ui/
│   ├── main_window.py       # MainWindow(QMainWindow)
│   ├── camera_widget.py     # CameraWidget(QLabel)
│   ├── gesture_panel.py     # GestureStatusPanel + GestureIndicator
│   ├── settings_dialog.py   # SettingsDialog(QDialog)
│   ├── calibration_wizard.py # CalibrationWizard(QWizard)
│   ├── onboarding_overlay.py # OnboardingOverlay
│   ├── mode_switcher.py     # ModeSwitcher widget
│   ├── status_bar.py        # AppStatusBar
│   ├── avatar_widget.py     # AvatarWidget(QWidget)
│   └── styles/dark_theme.qss
├── avatar/
│   ├── cartoon_avatar.py    # CartoonAvatar — draws 2D face on numpy canvas
│   └── cartoon_filter.py    # FaceCartoonFilter — bilateral + edge effects
├── config/
│   ├── loader.py            # ConfigLoader — YAML merge logic
│   └── schema.py            # AppConfig dataclasses
└── utils/
    ├── geometry.py          # distance(), blink_ratio(), normalize_value()
    └── logging_setup.py     # configure_logging()
```

---

## Data Flow

```
Webcam
  │
  │  cap.read() every ~1ms (QTimer on main thread)
  ▼
FrameProcessor.enqueue(frame)
  │  Drop-oldest queue (maxsize=2) prevents lag accumulation
  ▼
Worker Thread
  │  cv.cvtColor(BGR→RGB)
  │  face_mesh.process(rgb)
  │  LandmarkSmoother.update(raw_landmarks)   ← EMA per landmark coord
  ▼
ProcessedFrame(frame, landmarks, fps)
  │  Emitted via Qt signal (thread-safe crossing to main thread)
  ▼
GesturePipeline._on_frame_ready()
  │  For each enabled gesture plugin:
  │    result = gesture.detect(landmarks, FrameContext)
  │    if result.detected and mode == TEMPLE_RUN:
  │      ActionDispatcher.dispatch(result)  → pyautogui.press(key)
  │    emit gesture_detected(result)        → GestureStatusPanel
  │  emit frame_ready(processed)            → CameraWidget, AvatarWidget
  ▼
Qt UI updates (main thread)
```

---

## Threading Model

- **Main thread**: Qt event loop, all UI updates, QTimer-driven camera capture
- **Worker thread** (`face-mesh-worker`): Owns `FaceMesh` instance; processes frames from the queue
- **Voice thread** (daemon): pyttsx3 speech runs in throwaway daemon threads to avoid blocking
- **Communication**: Qt signals/slots with automatic queued connection across thread boundaries

The frame queue (`maxsize=2`) implements a drop-oldest strategy: if the worker is slow, old frames are discarded rather than building a latency queue. This keeps the visual display current even under load.

---

## Gesture Plugin System

Every gesture is a self-contained class that inherits `BaseGesture`:

```python
class MyGesture(BaseGesture):
    def detect(self, landmarks: np.ndarray, ctx: FrameContext) -> GestureResult:
        # ... compute raw_value from landmarks ...
        detected = raw_value > self.config.threshold and not self.is_on_cooldown()
        if detected:
            self.mark_triggered()
        return GestureResult(
            name="my_gesture",
            detected=detected,
            confidence=...,
            raw_value=raw_value,
            action_key=self.config.action_key,
        )

    @classmethod
    def get_default_config(cls) -> GestureConfig:
        return GestureConfig(name="my_gesture", threshold=25.0, action_key="space")
```

Key invariants:
- `detect()` is called every frame from the main thread
- `is_on_cooldown()` prevents key-flooding while gesture is held
- `reset()` clears any stateful history (deque, etc.)
- All thresholds come from `self.config` — never hardcoded

### Adding a Gesture

1. Create `src/face_controller/gestures/my_gesture.py`
2. Subclass `BaseGesture`; implement `detect()` and `get_default_config()`
3. Add `from .my_gesture import MyGesture` to `gestures/__init__.py`
4. Add `"my_gesture"` to `_GESTURE_CLASSES` dict in `__init__.py`
5. Add a YAML stanza in `config/default.yaml`

---

## Configuration System

Config is a two-layer merge:

1. `config/default.yaml` — bundled read-only defaults
2. `~/.face_controller/user.yaml` — user overrides (auto-created on first save)

`ConfigLoader._deep_merge()` recursively merges user overrides on top of defaults, so users only need to specify fields they want to change. All values are type-checked via the `AppConfig` dataclass hierarchy.

**To add a new config field:**
1. Add it to the appropriate dataclass in `config/schema.py`
2. Add a default value in `config/default.yaml`
3. Parse it in `ConfigLoader._build_app_config()`

---

## Landmark Smoother

`LandmarkSmoother` applies Exponential Moving Average to the (468, 2) landmark array:

```
smoothed[t] = alpha * raw[t] + (1 - alpha) * smoothed[t-1]
```

- `alpha = 1.0`: No smoothing — raw values pass through
- `alpha = 0.4` (default): Mild smoothing, 30 ms additional latency at 30 FPS
- `alpha = 0.2`: Heavy smoothing, very stable but laggy

The smoother lives in the worker thread alongside FaceMesh, so it adds zero latency to the main thread.

---

## Gesture Detection Details

### EyebrowRaiseGesture
- Measures: `distance(RIGHT_EYE[12], RIGHT_EYEBROW[2])` in pixels
- Guard: neither eye blink ratio >= 6.0 (prevents false trigger during blink)
- Threshold: 35.0 px (original value, unchanged)
- Confidence: `(dist - threshold) / threshold`, clamped to [0, 1]

### DoubleBlink
- Measures: `blink_ratio` for both LEFT_EYE and RIGHT_EYE
- Blink ratio = horizontal_distance / vertical_distance (high = closed)
- Both eyes must exceed threshold (6.0) simultaneously
- Trigger: once per blink event (cooldown prevents key-flooding)

### HeadTurnLeft / HeadTurnRight
- Maintains a `deque(maxlen=5)` of nose X pixel positions
- Delta = `(nose_history[-1] - nose_history[0]) / frame_width`
- Normalising by `frame_width` makes the threshold resolution-independent
- Threshold: 0.04 (4% of frame width = ~51 px at 1280 width)
- After detection, history is cleared to prevent repeated triggers

### MouthOpen
- Measures: `distance(landmarks[UPPER_LIP], landmarks[LOWER_LIP])`
- Disabled by default; useful for a 5th game action

### HeadNodUp / HeadNodDown
- Tracks nose Y position across 5 frames
- Negative delta = nose moved up on screen = chin tilted up
- Disabled by default

---

## UI Architecture

The UI uses a single `QSplitter` layout:
- **Left (weight 3)**: `CameraWidget` — displays the live BGR frame as a `QPixmap`
- **Right (weight 1)**: Control panel — `ModeSwitcher`, `GestureStatusPanel`, `AvatarWidget`

Frame-to-QImage conversion (zero-copy): `BGR → RGB copy → QImage(buffer) → QPixmap → scaled`

`GestureIndicator` LEDs use a `QTimer` for fade-out: the LED turns bright on detection, then automatically dims after 400 ms.

The `OnboardingOverlay` is a frameless `QWidget` child of `MainWindow` that fills its parent rect. It uses `QPainter.fillRect` with an alpha-blended dark background.

---

## Performance Considerations

| Bottleneck | Mitigation |
|------------|------------|
| MediaPipe latency (~30 ms) | Worker thread + drop-oldest queue |
| Frame copy overhead | Single `frame.copy()` only if landmarks overlay enabled |
| QImage allocation per frame | Re-uses `QImage(data.buffer, ...)` without copying pixel data |
| pyttsx3 blocking | Daemon thread; cooldown prevents spam |
| Gesture eval per frame | All gestures run in O(1); no heavy computation |

---

## Testing

Tests use `pytest` with shared fixtures in `conftest.py`:
- `fake_landmarks_*` functions return constructed numpy arrays
- No camera, no Qt, no MediaPipe required for gesture unit tests
- Config tests use `tmp_path` for isolation

Run: `pytest tests/ -v`

---

## Packaging

`scripts/build_exe.py` wraps PyInstaller to produce a single `.exe`:
- `--onefile` bundles everything
- `--windowed` suppresses the console window
- `--add-data=config;config` bundles the YAML config
- `--add-data=assets;assets` bundles icons/sounds

The resulting `dist/TempleRunController.exe` runs without a Python installation.
