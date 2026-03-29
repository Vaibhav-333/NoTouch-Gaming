#!/usr/bin/env python3
"""
Standalone Avatar Demo
A simple demo to test the cartoon avatar without game controls
"""

import cv2 as cv
import numpy as np
import mediapipe as mp
import time
from constants import LEFT_EYE, RIGHT_EYE, LEFT_EYEBROW, RIGHT_EYEBROW, NOSE_INDEX
from utils import distance, blink_ratio
from avatar_renderer import CartoonAvatar, FaceCartoonFilter

def main():
    # Setup face mesh
    mp_face_mesh = mp.solutions.face_mesh
    face_mesh = mp_face_mesh.FaceMesh(
        max_num_faces=1,
        refine_landmarks=True,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    )

    # Initialize avatar and filter
    avatar = CartoonAvatar()
    cartoon_filter = FaceCartoonFilter()
    
    # Webcam feed
    cap = cv.VideoCapture(0)
    
    # Demo settings
    show_original = True
    show_cartoon_filter = False
    show_avatar = True
    
    print("Cartoon Avatar Demo")
    print("Controls:")
    print("  'q' - Quit")
    print("  'o' - Toggle original video")
    print("  'f' - Toggle cartoon filter")
    print("  'a' - Toggle avatar")
    print("  'r' - Reset avatar position")
    
    # Performance tracking
    frame_count = 0
    fps_start_time = time.time()
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame = cv.flip(frame, 1)
        rgb_frame = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
        h, w = frame.shape[:2]
        
        results = face_mesh.process(rgb_frame)
        
        # Calculate FPS
        frame_count += 1
        current_time = time.time()
        fps = frame_count / (current_time - fps_start_time)
        
        # Initialize default avatar values
        eyebrow_raise = 0
        blink_left_norm = 0
        blink_right_norm = 0
        head_turn = 0
        mouth_open = 0
        
        # Process face landmarks
        if results.multi_face_landmarks:
            mesh = results.multi_face_landmarks[0].landmark
            landmarks = np.array([(int(p.x * w), int(p.y * h)) for p in mesh])
            
            # Calculate facial expressions
            right_blink = blink_ratio(landmarks, RIGHT_EYE)
            left_blink = blink_ratio(landmarks, LEFT_EYE)
            eyebrow_dist = distance(landmarks[RIGHT_EYE][12], landmarks[RIGHT_EYEBROW][2])
            nose_x = landmarks[NOSE_INDEX][0]
            
            # Normalize values for avatar (0-1 range)
            eyebrow_raise = max(0, min(1, (eyebrow_dist - 25) / 15))
            blink_left_norm = max(0, min(1, (8 - left_blink) / 8))
            blink_right_norm = max(0, min(1, (8 - right_blink) / 8))
            
            # Head turn calculation (-1 to 1 range)
            center_x = w // 2
            head_turn = (nose_x - center_x) / center_x
            head_turn = max(-1, min(1, head_turn * 2))  # Amplify head movement
            
            # Dynamic mouth opening based on overall facial activity
            mouth_open = (eyebrow_raise + (blink_left_norm + blink_right_norm) / 4) * 0.6
            
            # Draw landmarks on original frame
            if show_original:
                # Key facial points
                cv.circle(frame, landmarks[RIGHT_EYE][12], 3, (0, 0, 255), -1)
                cv.circle(frame, landmarks[LEFT_EYE][12], 3, (0, 0, 255), -1)
                cv.circle(frame, landmarks[RIGHT_EYEBROW][2], 3, (255, 0, 0), -1)
                cv.circle(frame, landmarks[LEFT_EYEBROW][2], 3, (255, 0, 0), -1)
                cv.circle(frame, landmarks[NOSE_INDEX], 4, (0, 255, 255), -1)
                
                # Connection lines
                cv.line(frame, landmarks[RIGHT_EYE][12], landmarks[RIGHT_EYEBROW][2], (255, 255, 0), 2)
                cv.line(frame, landmarks[LEFT_EYE][12], landmarks[LEFT_EYEBROW][2], (255, 255, 0), 2)
        
        # Apply cartoon filter if enabled
        display_frame = frame.copy()
        if show_cartoon_filter and results.multi_face_landmarks:
            display_frame = cartoon_filter.apply_cartoon_filter(display_frame)
        
        # Add information overlay
        if show_original:
            # FPS and info
            cv.putText(display_frame, f"FPS: {fps:.1f}", (10, 30), 
                      cv.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Expression values
            info_text = [
                f"Eyebrow Raise: {eyebrow_raise:.2f}",
                f"Left Blink: {blink_left_norm:.2f}",
                f"Right Blink: {blink_right_norm:.2f}",
                f"Head Turn: {head_turn:.2f}",
                f"Mouth Open: {mouth_open:.2f}"
            ]
            
            for i, text in enumerate(info_text):
                cv.putText(display_frame, text, (10, 60 + i * 25), 
                          cv.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            
            # Status indicators
            status_y = h - 80
            statuses = [
                f"Original: {'ON' if show_original else 'OFF'}",
                f"Filter: {'ON' if show_cartoon_filter else 'OFF'}",
                f"Avatar: {'ON' if show_avatar else 'OFF'}"
            ]
            
            for i, status in enumerate(statuses):
                color = (0, 255, 0) if 'ON' in status else (0, 0, 255)
                cv.putText(display_frame, status, (10, status_y + i * 20), 
                          cv.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
            
            cv.imshow("Face Detection", display_frame)
        
        # Render avatar
        if show_avatar:
            avatar_canvas = avatar.render_avatar(
                eyebrow_raise, blink_left_norm, blink_right_norm, 
                head_turn, mouth_open
            )
            
            # Add title and info to avatar canvas
            cv.putText(avatar_canvas, "Cartoon Avatar", (10, 30), 
                      cv.FONT_HERSHEY_SIMPLEX, 0.8, (50, 50, 50), 2)
            
            cv.putText(avatar_canvas, f"FPS: {fps:.1f}", (10, avatar_canvas.shape[0] - 10), 
                      cv.FONT_HERSHEY_SIMPLEX, 0.5, (100, 100, 100), 1)
            
            cv.imshow("Avatar", avatar_canvas)
        
        # Handle key presses
        key = cv.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('o'):
            show_original = not show_original
            print(f"Original video: {'ON' if show_original else 'OFF'}")
            if not show_original:
                cv.destroyWindow("Face Detection")
        elif key == ord('f'):
            show_cartoon_filter = not show_cartoon_filter
            print(f"Cartoon filter: {'ON' if show_cartoon_filter else 'OFF'}")
        elif key == ord('a'):
            show_avatar = not show_avatar
            print(f"Avatar: {'ON' if show_avatar else 'OFF'}")
            if not show_avatar:
                cv.destroyWindow("Avatar")
        elif key == ord('r'):
            # Reset avatar smoothing
            avatar.prev_eyebrow_raise = 0
            avatar.prev_blink_left = 0
            avatar.prev_blink_right = 0
            avatar.prev_head_turn = 0
            avatar.prev_mouth_open = 0
            print("Avatar position reset")
    
    # Cleanup
    cap.release()
    cv.destroyAllWindows()
    print("Avatar demo stopped.")

if __name__ == "__main__":
    main()