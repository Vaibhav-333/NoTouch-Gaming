import streamlit as st
import pandas as pd
import cv2
import numpy as np
import mediapipe as mp
from constants import LEFT_EYE, RIGHT_EYE, LEFT_EYEBROW, RIGHT_EYEBROW, NOSE_INDEX
from utils import distance, blink_ratio

# Page configuration
st.set_page_config(
    page_title="Temple Run Face Controller",
    page_icon="🎮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern styling
st.markdown("""
<style>
.main-header {
    font-size: 3rem;
    font-weight: bold;
    background: linear-gradient(90deg, #ff6b6b, #4ecdc4, #45b7d1);
    background-size: 200% 200%;
    animation: gradient 3s ease infinite;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-align: center;
    margin-bottom: 2rem;
}

@keyframes gradient {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

.tagline {
    text-align: center;
    font-size: 1.5rem;
    color: #666;
    margin-bottom: 3rem;
}

.feature-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 2rem;
    border-radius: 15px;
    color: white;
    margin: 1rem 0;
    box-shadow: 0 8px 32px rgba(0,0,0,0.3);
}

.tech-badge {
    display: inline-block;
    background: linear-gradient(135deg, #667eea, #764ba2);
    color: white;
    padding: 0.5rem 1rem;
    border-radius: 20px;
    margin: 0.25rem;
    font-weight: bold;
}

.gesture-table {
    background: #f8f9fa;
    border-radius: 10px;
    padding: 1rem;
    margin: 1rem 0;
}

.demo-container {
    background: #1a1a1a;
    border-radius: 15px;
    padding: 2rem;
    margin: 2rem 0;
    text-align: center;
}

.contact-section {
    background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 50%, #fecfef 100%);
    padding: 2rem;
    border-radius: 15px;
    text-align: center;
    margin: 2rem 0;
}
</style>
""", unsafe_allow_html=True)

# Hero Section
st.markdown('<h1 class="main-header">🎮 Temple Run Face Controller</h1>', unsafe_allow_html=True)
st.markdown('<p class="tagline">Control games with just your facial expressions using AI and Computer Vision!</p>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.image("https://via.placeholder.com/200x150/4ecdc4/white?text=Face+Control", width=200)
    st.markdown("### 🎯 Project Features")
    st.markdown("- Real-time facial gesture detection")
    st.markdown("- Voice feedback system")
    st.markdown("- OpenCV + MediaPipe integration")
    st.markdown("- PyAutoGUI game control")
    st.markdown("- Cross-platform compatibility")
    
    st.markdown("### 🛠️ Technologies Used")
    technologies = ["OpenCV", "MediaPipe", "PyAutoGUI", "pyttsx3", "NumPy", "Python"]
    for tech in technologies:
        st.markdown(f'<span class="tech-badge">{tech}</span>', unsafe_allow_html=True)

# Main content
col1, col2 = st.columns([2, 1])

with col1:
    # Project Overview
    with st.expander("📖 Project Overview", expanded=True):
        st.markdown("""
        This innovative project combines **computer vision** and **machine learning** to create a hands-free gaming experience. 
        Using facial landmark detection, players can control Temple Run 2 through natural facial gestures.
        
        The system uses **MediaPipe's Face Mesh** to track 468 facial landmarks in real-time, analyzing specific 
        gestures like eyebrow raises, eye blinks, and head movements to translate them into game controls.
        """)
    
    # Gesture Controls Table
    st.markdown("### 🎮 Gesture Controls")
    
    st.markdown("### 🎭 Cartoon Avatar Features")
    
    avatar_col1, avatar_col2 = st.columns(2)
    
    with avatar_col1:
        st.markdown("#### 🎨 Avatar Capabilities")
        st.markdown("""
        - **Real-time Expression Mirroring**: Avatar mimics your facial expressions instantly
        - **Smooth Animation System**: Prevents jittery movements with intelligent smoothing
        - **Multi-feature Tracking**: Eyebrows, eyes, head movement, and mouth expressions
        - **Cartoon Filters**: Apply anime/cartoon style filters to your actual face
        - **Customizable Appearance**: Adjustable colors, sizes, and styling options
        """)
    
    with avatar_col2:
        st.markdown("#### ⚙️ Technical Implementation")
        st.markdown("""
        - **468 Facial Landmarks**: High-precision face mesh tracking
        - **OpenCV Drawing**: Custom rendering using geometric shapes
        - **Expression Normalization**: Converts landmark data to 0-1 ranges
        - **Threading Support**: Non-blocking avatar rendering
        - **Multi-window Display**: Separate avatar and main video windows
        """)
    
    # Avatar gesture mapping
    st.markdown("#### 🎯 Avatar Expression Mapping")
    avatar_data = {
        "User Expression": [
            "😤 Raise Eyebrows",
            "😑 Blink Left Eye",
            "😑 Blink Right Eye",
            "🙄 Turn Head Left/Right",
            "😮 Facial Activity"
        ],
        "Avatar Response": [
            "Eyebrows lift up dynamically",
            "Left eye closes smoothly",
            "Right eye closes smoothly",
            "Head turns and pupils shift",
            "Mouth opens proportionally"
        ],
        "Visual Effect": [
            "Surprise/excitement expression",
            "Natural blinking animation",
            "Winking capability",
            "3D head movement illusion",
            "Speaking/surprised mouth"
        ]
    }
    
    avatar_df = pd.DataFrame(avatar_data)
    st.dataframe(avatar_df, use_container_width=True)

with col2:
    # Quick Stats
    st.markdown("### 📊 Project Stats")
    col_stat1, col_stat2 = st.columns(2)
    
    with col_stat1:
        st.metric("Facial Landmarks", "468", delta="High Precision")
        st.metric("Detection FPS", "30+", delta="Real-time")
        st.metric("Avatar Features", "6", delta="Expressions")
    
    with col_stat2:
        st.metric("Gestures", "4", delta="Core Controls")
        st.metric("Latency", "<100ms", delta="Responsive")
        st.metric("Filter Types", "3", delta="Visual Effects")

# Demo Video Section
st.markdown("### 🎬 Project Demo & Avatar Showcase")

demo_col1, demo_col2, demo_col3 = st.columns([1, 2, 1])
with demo_col2:
    st.markdown('<div class="demo-container">', unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(["🎥 Main Demo", "🎭 Avatar Demo", "📊 Features"])
    
    with tab1:
        st.markdown("#### 🎮 Temple Run Controller Demo")
        # Placeholder for main video
        st.info("📹 Upload your main demo video showing game control!")
        uploaded_video = st.file_uploader("Upload Main Demo Video", type=['mp4', 'avi', 'mov'], key="main_demo")
        if uploaded_video is not None:
            st.video(uploaded_video)
        else:
            st.markdown("*Main demo video will be displayed here*")
    
    with tab2:
        st.markdown("#### 🎭 Cartoon Avatar Demo")
        st.info("📹 Upload avatar demo video showing facial expression mirroring!")
        uploaded_avatar_video = st.file_uploader("Upload Avatar Demo Video", type=['mp4', 'avi', 'mov'], key="avatar_demo")
        if uploaded_avatar_video is not None:
            st.video(uploaded_avatar_video)
        else:
            st.markdown("*Avatar demo video will be displayed here*")
    
    with tab3:
        st.markdown("#### 🎨 Avatar Features")
        avatar_features = {
            "Feature": [
                "🤨 Eyebrow Animation",
                "👁️ Eye Blinking", 
                "👤 Head Movement",
                "👄 Mouth Expression",
                "🎨 Cartoon Filters",
                "✨ Smooth Transitions"
            ],
            "Description": [
                "Eyebrows raise and lower with user's expressions",
                "Eyes blink synchronously with user's blinks",
                "Head turns left/right following user movement",
                "Mouth opens with facial activity",
                "Real-time cartoon-style video filters",
                "Smooth animations prevent jittery movements"
            ]
        }
        avatar_df = pd.DataFrame(avatar_features)
        st.dataframe(avatar_df, use_container_width=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

# Technical Details
with st.expander("🔧 Technical Implementation", expanded=False):
    st.markdown("""
    ### Architecture Overview
    
    1. **Face Detection & Tracking**: MediaPipe Face Mesh detects 468 facial landmarks
    2. **Gesture Recognition**: Custom algorithms analyze landmark positions and movements
    3. **Action Mapping**: Gestures are mapped to specific keyboard inputs
    4. **Voice Feedback**: pyttsx3 provides audio confirmation with cooldown prevention
    5. **Game Integration**: PyAutoGUI sends keyboard commands to Temple Run 2
    
    ### Key Features
    - **Real-time Processing**: 30+ FPS landmark detection
    - **Noise Reduction**: Moving averages and thresholds prevent false triggers
    - **Calibration System**: Adaptive thresholds based on user's facial structure
    - **Multi-threading**: Separate threads for voice feedback to prevent blocking
    """)

# Live Calibration Section (Optional)
st.markdown("### 📹 Live Webcam Preview")

if st.checkbox("Enable Webcam Preview (Experimental)"):
    st.warning("⚠️ This feature requires additional setup with streamlit-webrtc")
    st.info("For full webcam integration, install: `pip install streamlit-webrtc`")
    
    # Placeholder for webcam integration
    st.markdown("""
    ```python
    # Example implementation with streamlit-webrtc
    from streamlit_webrtc import webrtc_streamer
    import av
    
    def video_frame_callback(frame):
        img = frame.to_ndarray(format="bgr24")
        # Add your face mesh processing here
        return av.VideoFrame.from_ndarray(img, format="bgr24")
    
    webrtc_streamer(key="face-detection", 
                   video_frame_callback=video_frame_callback)
    ```
    """)

# Installation & Setup Guide
with st.expander("⚙️ Installation & Setup Guide", expanded=False):
    st.markdown("""
    ### Prerequisites
    ```bash
    Python 3.7+
    Webcam access
    BlueStacks (for Temple Run 2)
    ```
    
    ### Installation Steps
    ```bash
    # 1. Clone the repository
    git clone https://github.com/yourusername/temple-run-controller
    cd temple-run-controller
    
    # 2. Install dependencies
    pip install -r requirements.txt
    
    # 3. Additional package for voice feedback
    pip install pyttsx3
    
    # 4. Run the controller
    python main.py
    ```
    
    ### BlueStacks Setup
    1. Install BlueStacks Android Emulator
    2. Install Temple Run 2 from Google Play Store
    3. Start the game and focus the BlueStacks window
    4. Run the face controller script
    5. Position your face in the webcam frame
    """)

# Performance Tips
with st.expander("⚡ Performance Optimization Tips", expanded=False):
    st.markdown("""
    ### For Better Performance:
    
    - **Lighting**: Ensure good, even lighting on your face
    - **Camera Position**: Keep camera at eye level, 2-3 feet away
    - **Background**: Use a plain background for better face detection
    - **System**: Close unnecessary applications to free up CPU resources
    - **Calibration**: Adjust thresholds in `constants.py` for your setup
    
    ### Troubleshooting:
    - **Low FPS**: Reduce camera resolution or close other applications
    - **False Triggers**: Increase gesture thresholds in constants.py
    - **No Detection**: Check camera permissions and lighting
    - **Audio Issues**: Ensure pyttsx3 is properly installed
    """)

# Footer with contact information
st.markdown("---")

contact_col1, contact_col2, contact_col3 = st.columns(3)

with contact_col1:
    st.markdown("### 🔗 Links")
    st.markdown("""
    [🐙 GitHub Repository](https://github.com/yourusername/temple-run-controller)
    
    [📺 Demo Video](https://youtube.com/watch?v=demo)
    
    [📝 Documentation](https://github.com/yourusername/temple-run-controller/wiki)
    """)

with contact_col2:
    st.markdown("### 👨‍💻 Developer")
    st.markdown("""
    **Your Name**
    
    📧 your.email@domain.com
    
    💼 [LinkedIn Profile](https://linkedin.com/in/yourprofile)
    
    🐦 [@yourusername](https://twitter.com/yourusername)
    """)

with contact_col3:
    st.markdown("### 🚀 Future Enhancements")
    st.markdown("""
    - Multiple game support
    - Mobile app version
    - Gesture customization
    - Multi-player support
    - VR integration
    """)

# Call to action
st.markdown('<div class="contact-section">', unsafe_allow_html=True)
st.markdown("### 🌟 Like this project? Give it a star on GitHub!")
col_cta1, col_cta2, col_cta3 = st.columns([1, 2, 1])
with col_cta2:
    if st.button("⭐ Star on GitHub", type="primary"):
        st.balloons()
        st.success("Thank you for your interest! Don't forget to actually star the repo on GitHub 😄")

st.markdown('</div>', unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666;'>"
    "Built with ❤️ using Streamlit, OpenCV, and MediaPipe | "
    f"© 2024 Temple Run Face Controller"
    "</div>", 
    unsafe_allow_html=True
)