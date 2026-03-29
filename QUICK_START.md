# 🚀 Quick Start Guide

## 📦 Installation (5 minutes)

### 1. Prerequisites
```bash
# Check Python version (3.7+ required)
python --version

# Ensure pip is updated
pip install --upgrade pip
```

### 2. Install Dependencies
```bash
# Install all required packages
pip install opencv-python mediapipe numpy pyautogui pyttsx3 streamlit pandas scikit-learn

# Or use requirements file
pip install -r requirements.txt
```

### 3. Test Installation
```bash
# Quick test
python -c "import cv2, mediapipe, pyttsx3; print('✅ All dependencies installed!')"
```

## 🎮 Running the Applications

### Option 1: Full Temple Run Controller
```bash
# Run complete game controller with avatar
python main.py

# Controls:
# - q: Quit
# - a: Toggle avatar display
# - f: Toggle cartoon filter
# - c: Clear calibration
```

### Option 2: Avatar Demo Only
```bash
# Test just the avatar without game controls
python avatar_demo.py

# Controls:
# - q: Quit
# - o: Toggle original video
# - a: Toggle avatar
# - f: Toggle filters
# - r: Reset avatar
```

### Option 3: Web Showcase
```bash
# Launch Streamlit web app
streamlit run streamlit_app.py

# Will open in browser at http://localhost:8501
```

## 🎯 First Time Setup

### 1. Camera Position
- Place camera at eye level
- Sit 2-3 feet from camera
- Ensure good, even lighting
- Use plain background for best detection

### 2. BlueStacks Setup (for game control)
```bash
# Download BlueStacks: https://www.bluestacks.com/
# Install Temple Run 2 from Google Play Store
# Start the game
# Focus BlueStacks window
# Run python main.py
```

### 3. Calibration
- Run the controller
- Look straight at camera
- Press 'c' to clear calibration if gestures aren't detected properly
- Adjust thresholds in `constants.py` if needed

## 🔧 Troubleshooting

### Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| "No module named cv2" | `pip install opencv-python` |
| "No module named mediapipe" | `pip install mediapipe` |
| Camera not working | Check camera permissions, try camera index 1 or 2 |
| Avatar not showing | Press 'a' to toggle avatar display |
| False gesture triggers | Increase thresholds in `constants.py` |
| Low FPS | Close other applications, reduce camera resolution |
| No voice feedback | `pip install pyttsx3`, check system audio |

### Performance Optimization
```python
# Edit constants.py for your face:
BLINK_THRESHOLD = 11        # Increase if too sensitive
EYEBROW_THRESHOLD = 35      # Increase if false triggers
HEAD_TURN_THRESHOLD = 25    # Adjust for head movement sensitivity
```

## 🎨 Customizing the Avatar

### Colors & Appearance
Edit `avatar_renderer.py`:
```python
# In CartoonAvatar.__init__():
self.skin_color = (255, 220, 177)  # Change skin tone
self.eye_color = (255, 255, 255)   # Change eye color
self.eyebrow_color = (101, 67, 33) # Change eyebrow color
```

### Avatar Size
```python
# Adjust avatar dimensions:
self.head_size = 120        # Larger/smaller head
self.eye_size = 25         # Eye size
self.eyebrow_length = 40   # Eyebrow length
```

## 📊 Understanding the Output

### Main Window
- **Green circles**: Eye reference points
- **Red circles**: Eyebrow reference points  
- **Yellow circle**: Nose tracking point
- **Yellow lines**: Eye-eyebrow connections
- **Top-left**: FPS and debug info
- **Top-right**: Control instructions

### Avatar Window
- Real-time cartoon representation
- Smooth animations mirror your expressions
- Shows: eyebrow raises, blinks, head turns, mouth movements

### Debug Information
- **FPS**: Frames per second (aim for 25+)
- **Eyebrow Distance**: Higher = raised eyebrows
- **Eye Ratios**: Lower = more closed eyes
- **Head Turn**: -1 (left) to +1 (right)

## 🎮 Game Control Tips

### For Best Accuracy:
1. **Eyebrow Raise (Jump)**: Raise both eyebrows clearly
2. **Eye Blinks (Slide)**: Close both eyes completely
3. **Head Turns (Move)**: Turn head smoothly left/right
4. **Timing**: Wait between gestures for recognition

### Gesture Practice:
- Start with exaggerated movements
- Practice each gesture individually
- Watch debug values to understand sensitivity
- Adjust thresholds if needed

## 🚀 Next Steps

### Enhancements You Can Make:
1. **Custom Gestures**: Add new facial expressions
2. **Multiple Games**: Adapt for other games
3. **Improved Avatar**: Add more facial features
4. **Mobile Version**: Create mobile app
5. **Multiplayer**: Add multiple face tracking

### Advanced Features:
- **Machine Learning**: Train custom gesture models
- **3D Avatar**: Implement 3D character models  
- **Voice Commands**: Combine with speech recognition
- **VR Integration**: Connect to VR headsets

## 📞 Getting Help

### Resources:
- **GitHub Issues**: Report bugs and feature requests
- **Documentation**: Check README.md for detailed info  
- **Demo Videos**: Watch example usage
- **Streamlit App**: Interactive feature showcase

### Community:
- Share your improvements
- Contribute to the project
- Help others with setup issues
- Create your own variations

---

🎉 **You're all set! Enjoy controlling games with your face!** 🎉

**Pro Tip**: Start with the avatar demo to get familiar with the facial tracking before trying the full game controller.