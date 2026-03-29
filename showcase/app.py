"""Face Controller — Streamlit showcase page.

Run: streamlit run showcase/app.py
"""

import sys
from pathlib import Path

import streamlit as st

# Allow imports from src/ when running from the project root
_SRC = Path(__file__).parent.parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Face Controller — Temple Run Edition",
    page_icon="🎮",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Custom CSS
# ---------------------------------------------------------------------------

st.markdown(
    """
<style>
.main-header {
    font-size: 2.8rem;
    font-weight: bold;
    background: linear-gradient(90deg, #89b4fa, #cba6f7, #f38ba8);
    background-size: 200% 200%;
    animation: gradient 4s ease infinite;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-align: center;
    margin-bottom: 0.4rem;
}
@keyframes gradient {
    0%   { background-position: 0%   50%; }
    50%  { background-position: 100% 50%; }
    100% { background-position: 0%   50%; }
}
.tagline {
    text-align: center;
    font-size: 1.15rem;
    color: #888;
    margin-bottom: 2rem;
}
.feature-card {
    background: linear-gradient(135deg, #313244, #1e1e2e);
    padding: 1.2rem 1.6rem;
    border-radius: 12px;
    border: 1px solid #45475a;
    margin: 0.5rem 0;
}
.tech-badge {
    display: inline-block;
    background: #313244;
    color: #89b4fa;
    padding: 0.3rem 0.8rem;
    border-radius: 20px;
    margin: 0.2rem;
    font-weight: bold;
    font-size: 0.85rem;
    border: 1px solid #45475a;
}
.gesture-row {
    font-size: 1.1rem;
    margin: 0.3rem 0;
}
</style>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Hero
# ---------------------------------------------------------------------------

st.markdown(
    '<h1 class="main-header">Face Controller — Temple Run Edition</h1>',
    unsafe_allow_html=True,
)
st.markdown(
    '<p class="tagline">Control games with your face. No hands required. '
    'Powered by MediaPipe Face Mesh + PyQt6.</p>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

with st.sidebar:
    st.markdown("### Features")
    features = [
        "Real-time face tracking at 30+ FPS",
        "7 built-in gesture plugins",
        "Professional PyQt6 dark-theme UI",
        "Calibration wizard",
        "Settings dialog (no code edits needed)",
        "Animated cartoon avatar",
        "Config-driven (YAML)",
        "pytest test suite",
        "PyInstaller packaging",
    ]
    for f in features:
        st.markdown(f"- {f}")

    st.markdown("---")
    st.markdown("### Technologies")
    techs = ["Python 3.10+", "MediaPipe", "OpenCV", "PyQt6",
             "PyAutoGUI", "pyttsx3", "PyYAML", "pytest"]
    for t in techs:
        st.markdown(f'<span class="tech-badge">{t}</span>', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Main columns
# ---------------------------------------------------------------------------

col1, col2 = st.columns([3, 1])

with col1:

    # Overview
    with st.expander("Project Overview", expanded=True):
        st.markdown(
            """
This project transforms a webcam into a game controller using **facial gestures**.
MediaPipe's Face Mesh tracks **468 landmarks** per frame; a modular gesture pipeline
maps head and face movements to keyboard presses, letting you play Temple Run 2
(or any game) hands-free.

**Architecture:**
- `GesturePipeline` orchestrates capture, inference, and dispatch
- `FrameProcessor` runs MediaPipe in a background thread (no UI blocking)
- `LandmarkSmoother` applies EMA smoothing for stable, jitter-free tracking
- `ActionDispatcher` sends keys via PyAutoGUI
- All thresholds/settings live in `config/default.yaml` — no code edits needed
"""
        )

    # Gesture table
    st.markdown("### Gesture Reference")

    import pandas as pd

    gesture_df = pd.DataFrame(
        {
            "Gesture": [
                "Raise Eyebrows",
                "Blink Both Eyes",
                "Turn Head Left",
                "Turn Head Right",
                "Open Mouth (opt.)",
                "Nod Up (opt.)",
                "Nod Down (opt.)",
            ],
            "Movement": [
                "Raise both eyebrows",
                "Close both eyes firmly",
                "Turn head left",
                "Turn head right",
                "Open mouth wide",
                "Tilt chin upward",
                "Tilt chin downward",
            ],
            "Default Key": ["↑", "↓", "←", "→", "Space", "Shift", "Ctrl"],
            "Game Action": [
                "Jump",
                "Slide / Duck",
                "Move Left",
                "Move Right",
                "Boost (custom)",
                "Custom",
                "Custom",
            ],
            "Status": [
                "Enabled",
                "Enabled",
                "Enabled",
                "Enabled",
                "Optional",
                "Optional",
                "Optional",
            ],
        }
    )
    st.dataframe(gesture_df, use_container_width=True, hide_index=True)

    # Avatar features
    st.markdown("### Cartoon Avatar")
    av1, av2 = st.columns(2)
    with av1:
        st.markdown(
            """
**Capabilities**
- Real-time expression mirroring
- EMA-smoothed animation (no jitter)
- Eyebrow raise, eye blink, head turn, mouth open
- Cartoon & anime video filters
"""
        )
    with av2:
        st.markdown(
            """
**Technical Details**
- 468-landmark MediaPipe mesh
- Pure OpenCV drawing (no external assets)
- Normalised 0–1 input range
- Runs in the main Qt thread via QLabel
"""
        )

    # Demo
    st.markdown("### Demo Videos")
    t1, t2 = st.tabs(["Game Control Demo", "Avatar Demo"])
    with t1:
        st.info("Upload a screen recording of you controlling the game.")
        vid = st.file_uploader("Upload demo video", type=["mp4", "avi", "mov"], key="demo1")
        if vid:
            st.video(vid)
        else:
            st.caption("No video uploaded yet.")
    with t2:
        st.info("Upload a video showing the avatar mirroring your expressions.")
        vid2 = st.file_uploader("Upload avatar demo", type=["mp4", "avi", "mov"], key="demo2")
        if vid2:
            st.video(vid2)
        else:
            st.caption("No video uploaded yet.")

    # Technical details
    with st.expander("Technical Implementation", expanded=False):
        st.markdown(
            """
### Processing Pipeline

```
Webcam frame
  └─► FrameProcessor (worker thread)
        └─► MediaPipe FaceMesh (468 landmarks)
        └─► LandmarkSmoother (EMA, alpha=0.4)
  └─► GesturePipeline (main thread, via Qt signal)
        └─► EyebrowRaiseGesture.detect()
        └─► DoubleBlink.detect()
        └─► HeadTurnLeft.detect()
        └─► HeadTurnRight.detect()
  └─► ActionDispatcher
        └─► pyautogui.press(key)
```

### Key Design Decisions

| Decision | Rationale |
|----------|-----------|
| Worker thread for MediaPipe | Prevents UI blocking; ~30 ms inference per frame |
| Drop-oldest queue (maxsize=2) | Prevents latency accumulation under CPU load |
| EMA smoothing | Removes landmark jitter without adding perceptible lag |
| Normalised thresholds | Head-turn threshold is a fraction of frame width → works at any resolution |
| Per-gesture cooldown | Prevents key-flooding while gesture is held; one trigger per event |
| YAML config + user override | Users tune thresholds without touching code |
"""
        )

    # Setup guide
    with st.expander("Installation & Setup", expanded=False):
        st.markdown(
            """
```bash
git clone https://github.com/yourusername/TempleRunController.git
cd TempleRunController
python -m venv .venv
.venv\\Scripts\\activate   # Windows
pip install -r requirements.txt
python main.py
```

**BlueStacks (Temple Run):**
1. Install BlueStacks 5
2. Install Temple Run 2 from Google Play
3. Open the game in landscape mode
4. Make sure BlueStacks is the focused window
5. Click Start in Face Controller
"""
        )

with col2:
    st.markdown("### Stats")
    st.metric("Facial Landmarks", "468", delta="per frame")
    st.metric("Target FPS", "30+", delta="real-time")
    st.metric("Built-in Gestures", "7", delta="4 enabled")
    st.metric("Lines of Source", "~2,500")
    st.metric("Test Cases", "20+")

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------

st.markdown("---")
fc1, fc2, fc3 = st.columns(3)

with fc1:
    st.markdown(
        """
### Links
- [GitHub Repository](https://github.com/yourusername/TempleRunController)
- [Report a Bug](https://github.com/yourusername/TempleRunController/issues)
- [README](https://github.com/yourusername/TempleRunController#readme)
"""
    )

with fc2:
    st.markdown(
        """
### Run Locally
```bash
# Main desktop app (PyQt6)
python main.py

# This showcase page
streamlit run showcase/app.py
```
"""
    )

with fc3:
    st.markdown(
        """
### Future Roadmap
- ML-based gesture classifier
- Multi-game profile support
- System tray background mode
- Gesture event logger / analytics
- Auto-calibration from video
"""
    )

st.markdown(
    "<div style='text-align:center;color:#555;padding:12px;'>"
    "Built with MediaPipe · PyQt6 · OpenCV · Python"
    "</div>",
    unsafe_allow_html=True,
)
