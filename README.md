# Face Controller — Temple Run Edition

> Control games with your face. No hands required.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10%2B-green?logo=google)
![PyQt6](https://img.shields.io/badge/UI-PyQt6-informational)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## What Is This?

**Face Controller** is a gesture-based game controller that maps **head and face movements** to keyboard inputs using your webcam — no additional hardware needed.

Built with **MediaPipe Face Mesh** (468 landmarks tracked at 30 FPS), it recognises four core gestures to control Temple Run 2 out of the box, with a fully extensible plugin system for adding more.

---

## Demo

```
Raise eyebrows  ──►  ↑  Jump
Blink both eyes ──►  ↓  Slide / Duck
Turn head left  ──►  ←  Move Left
Turn head right ──►  →  Move Right
```

---

## Features

- **Real-time face tracking** at 30+ FPS via MediaPipe Face Mesh
- **Professional PyQt6 UI** with dark theme, live camera feed, and gesture status panel
- **Plugin-based gesture system** — drop in a new `.py` file to add a gesture
- **7 built-in gestures** (4 enabled by default, 3 optional)
- **Calibration Wizard** — auto-tuned thresholds for your face
- **Settings Dialog** — tune thresholds, cooldowns, and key mappings without editing code
- **3 control modes**: Temple Run (live keys), Demo (visual only), Custom
- **Animated cartoon avatar** that mirrors your expressions
- **Voice feedback** (pyttsx3, toggleable)
- **Logging** with rotating log files
- **Config-driven** via `config/default.yaml` + user overrides
- **Test suite** with pytest
- **PyInstaller-ready** for one-file executable packaging

---

## Architecture

```
main.py  ──► MainWindow (PyQt6)
               ├── CameraWidget          (live video feed)
               ├── GestureStatusPanel    (LED + confidence bars)
               ├── AvatarWidget          (cartoon avatar)
               ├── ModeSwitcher
               └── AppStatusBar (FPS + face LED)

GesturePipeline
  ├── FrameProcessor (background thread)
  │     └── MediaPipe FaceMesh + LandmarkSmoother (EMA)
  ├── GestureRegistry
  │     └── [EyebrowRaise, DoubleBlink, HeadTurnLeft, HeadTurnRight, ...]
  └── ActionDispatcher  ──► pyautogui.press(key)
```

---

## Installation

### Prerequisites

- Python 3.10 or later
- A working webcam
- (For Temple Run) BlueStacks 5 with Temple Run 2 installed

### Steps

```bash
git clone https://github.com/yourusername/TempleRunController.git
cd TempleRunController
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux
pip install -r requirements.txt
python main.py
```

---

## Quick Start

1. **Launch the app**: `python main.py`
2. **Click Start** (▶) — your webcam will open
3. **Run the Calibration Wizard** (Help → Calibration Wizard) on first run
4. **Open BlueStacks**, launch Temple Run 2, and click inside the game window
5. **Select Temple Run mode** and start playing with your face!

---

## Gesture Reference

| Gesture | Movement | Default Key | Game Action |
|---------|----------|-------------|-------------|
| Eyebrow Raise | Raise both eyebrows | `↑` | Jump |
| Double Blink | Close both eyes hard | `↓` | Slide / Duck |
| Head Turn Left | Turn head to the left | `←` | Move Left |
| Head Turn Right | Turn head to the right | `→` | Move Right |
| Mouth Open *(optional)* | Open mouth wide | `Space` | Boost |
| Head Nod Up *(optional)* | Tilt chin upward | `Shift` | Custom |
| Head Nod Down *(optional)* | Tilt chin down | `Ctrl` | Custom |

Enable optional gestures in `config/default.yaml` or via Settings → Gestures.

---

## Configuration

All settings live in `config/default.yaml`. Create `~/.face_controller/user.yaml` to override any value without touching the defaults:

```yaml
# ~/.face_controller/user.yaml
gestures:
  eyebrow_raise:
    threshold: 30.0      # Lower = more sensitive
    cooldown_seconds: 0.4

camera:
  index: 1               # Switch to a different webcam
  smoothing_alpha: 0.5   # Higher = more responsive, less stable
```

---

## Adding a New Gesture

1. Create `src/face_controller/gestures/my_gesture.py`
2. Subclass `BaseGesture`, implement `detect()` and `get_default_config()`
3. Import it in `src/face_controller/gestures/__init__.py`
4. Add a config entry in `config/default.yaml`

See `CLAUDE.md` for a complete walkthrough.

---

## Project Structure

```
TempleRunController/
├── src/face_controller/         # Main package
│   ├── core/                    # Pipeline, processor, smoother, dispatcher
│   ├── gestures/                # Gesture plugins (one file per gesture)
│   ├── ui/                      # PyQt6 windows and widgets
│   ├── avatar/                  # Cartoon avatar renderer
│   ├── config/                  # YAML loader and schema
│   └── utils/                   # Geometry helpers, logging
├── config/default.yaml          # Default configuration
├── tests/                       # pytest test suite
├── showcase/app.py              # Streamlit showcase page
├── scripts/build_exe.py         # PyInstaller packaging
├── main.py                      # Entry point
├── requirements.txt
└── README.md
```

---

## Running Tests

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

---

## Building an Executable

```bash
pip install pyinstaller
python scripts/build_exe.py
# Output: dist/TempleRunController.exe
```

---

## BlueStacks Setup (for Temple Run)

1. Install [BlueStacks 5](https://www.bluestacks.com/)
2. Install **Temple Run 2** from the Google Play Store inside BlueStacks
3. Open the game in landscape mode
4. Make sure the BlueStacks window is focused when you start the controller

---

## Performance Tips

- Use good lighting (face should be well-lit from the front)
- Keep your face within 40–80 cm of the camera
- If gestures are too sensitive: increase `threshold` values
- If gestures are too slow to trigger: decrease `threshold` values
- For smoother tracking: decrease `smoothing_alpha` (e.g. 0.3)
- For more responsive tracking: increase `smoothing_alpha` (e.g. 0.7)

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Camera not found | Change `camera.index` in settings |
| Gestures fire too easily | Increase threshold in Settings → Gestures |
| Gestures don't fire | Decrease threshold in Settings → Gestures |
| Keys not reaching game | Make sure the game window is focused |
| Avatar is choppy | Decrease `smoothing_alpha` in settings |
| High CPU usage | Lower camera resolution in Settings → Camera |

---

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-gesture`
3. Add your gesture plugin in `src/face_controller/gestures/`
4. Add tests in `tests/test_gestures/`
5. Submit a pull request

---

## License

MIT — see [LICENSE](LICENSE)

---

*Built with MediaPipe, PyQt6, OpenCV, and Python.*
