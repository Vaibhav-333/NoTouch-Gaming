# prompt.md — Future Extension Prompts

This file contains ready-to-use prompts for extending Face Controller with AI assistance.

---

## Adding a New Gesture

```
I want to add a new gesture to Face Controller called "[GESTURE_NAME]".

Context:
- The project is at src/face_controller/gestures/
- Each gesture inherits BaseGesture from gestures/base.py
- MediaPipe Face Mesh provides 468 landmarks as a (468, 2) numpy array of pixel coords
- Landmark index constants are in src/face_controller/constants.py
- The gesture must implement detect(landmarks, ctx) → GestureResult
- It must implement get_default_config() → GestureConfig
- Thresholds live in config/default.yaml, never hardcoded

The gesture should:
- Detect [DESCRIPTION OF MOVEMENT]
- Map to key "[KEY]"
- Have a cooldown of [X] seconds
- Guard against [FALSE TRIGGER CONDITION] if applicable

Please:
1. Create src/face_controller/gestures/[name].py
2. Add the import and registration to gestures/__init__.py
3. Add a YAML stanza to config/default.yaml
4. Add tests in tests/test_gestures/test_[name].py
5. Add an entry to the gesture panel meta in ui/gesture_panel.py
```

---

## Improving Gesture Accuracy

```
The [GESTURE_NAME] gesture in Face Controller fires too often / not reliably enough.

Current implementation: src/face_controller/gestures/[name].py
Current threshold: [VALUE]
Current symptoms: [DESCRIBE THE PROBLEM]

Please analyse the detection logic and suggest improvements:
1. Better landmark combinations to measure
2. Multi-frame confirmation (require N consecutive positive frames)
3. Adaptive thresholds based on baseline calibration
4. Guard conditions to prevent false triggers
5. Hysteresis to prevent bouncing

Do not change any other gesture — only modify [name].py and its config stanza.
```

---

## Adding ML-Based Gesture Recognition

```
I want to replace the threshold-based gesture system with a lightweight ML classifier.

Current system: rule-based, one file per gesture
Desired system: scikit-learn or ONNX model trained on recorded landmark sequences

Please:
1. Design a data collection mechanism (record landmark sequences + labels to CSV)
   - Add a "Record" mode to the UI (separate from Temple Run / Demo / Custom)
   - Label each frame with the active gesture or "neutral"
2. Create a training script at scripts/train_gesture_model.py
   - Features: raw landmark coords + derived features (distances, ratios)
   - Model: RandomForest or SVM (lightweight, no GPU needed)
3. Create a MLGestureDetector class that:
   - Loads the model at startup
   - Implements the same BaseGesture interface
   - Replaces individual gesture classes transparently
4. Ensure the old rule-based system remains as a fallback (config flag)
```

---

## Multi-Game Support

```
Face Controller currently maps to fixed keys (arrows).
I want to add profiles for multiple games.

Please add a "Game Profile" system:
1. Create src/face_controller/config/profiles/ directory
2. Add built-in profiles for:
   - temple_run.yaml (current: up/down/left/right)
   - subway_surfers.yaml (up/down/left/right — same but different cooldowns)
   - jetpack_joyride.yaml (space to flap, no left/right)
   - crossy_road.yaml (up=forward, down=back, left/right)
3. Add a "Game Profile" selector to the Mode Switcher in the UI
4. Profiles override only the action_key fields; thresholds stay per-user
5. Allow users to create custom profiles saved in ~/.face_controller/profiles/
```

---

## Webcam-less Demo / Simulation Mode

```
I want a simulation mode that works without a camera for showcasing/testing.

Please add a SimulatedCamera class:
1. Reads frames from a pre-recorded video file (e.g. sample_face.mp4)
2. Loops the video indefinitely
3. Passes frames through the same FrameProcessor pipeline
4. Add a "Demo Video" option in Settings → Camera (alongside camera index 0/1/2)
5. Bundle a sample 30-second face video in assets/sample_face.mp4
6. Update main.py to accept --demo flag that auto-selects the simulation camera
```

---

## Calibration Auto-Tuning

```
The CalibrationWizard currently just counts down without actually measuring landmarks.

Please implement real measurement:
1. During Page 1 (Neutral Face):
   - Collect 90 frames (3 seconds × 30 FPS) of landmark data
   - Compute mean eyebrow_dist, mean blink_ratios, mean nose position
   - Store as baseline in AppConfig
2. During Page 2 (Gesture Test):
   - For each gesture, show a 3-second countdown
   - Collect max values during that window
   - Compute threshold as (neutral_baseline + 0.5 * (max - baseline))
3. Write computed thresholds to user.yaml on Finish
4. Add a "Reset Calibration" button in Settings that deletes user thresholds
```

---

## Background Service (system tray)

```
I want Face Controller to run as a Windows system tray application.

Please:
1. Add QSystemTrayIcon with app_icon.png
2. Tray menu: Start, Stop, Settings, Quit
3. Minimise to tray instead of closing when X is clicked
4. Show/hide main window from tray double-click
5. Show a tray notification when a gesture is detected (optional, toggleable)
6. Add "Start minimised" option to Settings → Interface
7. Add a --tray flag to main.py for headless tray-only startup
```

---

## Export Gesture Log

```
I want to log every gesture event to a CSV file for analysis.

Please:
1. Add a GestureLogger class in src/face_controller/core/gesture_logger.py
2. Log: timestamp, gesture_name, confidence, raw_value, action_key, mode
3. Write to ~/.face_controller/logs/gesture_log_YYYYMMDD.csv (new file per day)
4. Add a toggle in Settings → Interface: "Log gesture events"
5. Add a "View Gesture Log" menu item in Help that opens the CSV in the default app
6. Add a stats widget to the right panel showing daily gesture counts per type
```
