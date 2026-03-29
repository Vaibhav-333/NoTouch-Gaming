import cv2 as cv
import numpy as np
import math
from utils import distance

class CartoonAvatar:
    def __init__(self, canvas_size=(400, 400)):
        self.canvas_size = canvas_size
        self.canvas_center = (canvas_size[0] // 2, canvas_size[1] // 2)
        
        # Avatar properties
        self.head_size = 120
        self.eye_size = 25
        self.eyebrow_length = 40
        self.mouth_width = 60
        
        # Animation smoothing
        self.smooth_factor = 0.3
        self.prev_eyebrow_raise = 0
        self.prev_blink_left = 0
        self.prev_blink_right = 0
        self.prev_head_turn = 0
        self.prev_mouth_open = 0
        
        # Colors
        self.skin_color = (255, 220, 177)  # Light skin tone
        self.eye_color = (255, 255, 255)   # White
        self.pupil_color = (50, 50, 50)    # Dark gray
        self.eyebrow_color = (101, 67, 33) # Brown
        self.mouth_color = (200, 100, 100) # Pink
        self.outline_color = (0, 0, 0)     # Black
        
    def smooth_value(self, current, previous, factor=None):
        """Apply smoothing to avoid jittery animations"""
        if factor is None:
            factor = self.smooth_factor
        return previous + (current - previous) * factor
    
    def draw_head(self, canvas, head_turn=0):
        """Draw the main head shape"""
        center_x = self.canvas_center[0] + int(head_turn * 30)
        center_y = self.canvas_center[1]
        
        # Head shadow (depth effect)
        shadow_offset = 5
        cv.ellipse(canvas, 
                   (center_x + shadow_offset, center_y + shadow_offset),
                   (self.head_size + 10, self.head_size + 20),
                   0, 0, 360, (200, 200, 200), -1)
        
        # Main head
        cv.ellipse(canvas, 
                   (center_x, center_y),
                   (self.head_size, self.head_size + 20),
                   0, 0, 360, self.skin_color, -1)
        
        # Head outline
        cv.ellipse(canvas, 
                   (center_x, center_y),
                   (self.head_size, self.head_size + 20),
                   0, 0, 360, self.outline_color, 3)
        
        return center_x, center_y
    
    def draw_eyes(self, canvas, center_x, center_y, blink_left=0, blink_right=0, head_turn=0):
        """Draw animated eyes with blinking"""
        eye_y = center_y - 30
        left_eye_x = center_x - 35 + int(head_turn * 10)
        right_eye_x = center_x + 35 + int(head_turn * 10)
        
        # Eye sizes based on blink state
        left_eye_height = max(5, self.eye_size - int(blink_left * 20))
        right_eye_height = max(5, self.eye_size - int(blink_right * 20))
        
        # Left eye
        # Eye white
        cv.ellipse(canvas, (left_eye_x, eye_y), 
                   (self.eye_size, left_eye_height), 
                   0, 0, 360, self.eye_color, -1)
        
        # Eye outline
        cv.ellipse(canvas, (left_eye_x, eye_y), 
                   (self.eye_size, left_eye_height), 
                   0, 0, 360, self.outline_color, 2)
        
        # Pupil (moves with head turn)
        if left_eye_height > 10:  # Don't draw pupil when eye is mostly closed
            pupil_x = left_eye_x + int(head_turn * 5)
            cv.circle(canvas, (pupil_x, eye_y), 
                     int(left_eye_height * 0.6), self.pupil_color, -1)
            
            # Eye shine
            shine_x = pupil_x - 3
            shine_y = eye_y - 3
            cv.circle(canvas, (shine_x, shine_y), 3, (255, 255, 255), -1)
        
        # Right eye
        # Eye white
        cv.ellipse(canvas, (right_eye_x, eye_y), 
                   (self.eye_size, right_eye_height), 
                   0, 0, 360, self.eye_color, -1)
        
        # Eye outline
        cv.ellipse(canvas, (right_eye_x, eye_y), 
                   (self.eye_size, right_eye_height), 
                   0, 0, 360, self.outline_color, 2)
        
        # Pupil
        if right_eye_height > 10:
            pupil_x = right_eye_x + int(head_turn * 5)
            cv.circle(canvas, (pupil_x, eye_y), 
                     int(right_eye_height * 0.6), self.pupil_color, -1)
            
            # Eye shine
            shine_x = pupil_x - 3
            shine_y = eye_y - 3
            cv.circle(canvas, (shine_x, shine_y), 3, (255, 255, 255), -1)
    
    def draw_eyebrows(self, canvas, center_x, center_y, eyebrow_raise=0, head_turn=0):
        """Draw animated eyebrows"""
        eyebrow_y = center_y - 60 - int(eyebrow_raise * 15)
        left_eyebrow_x = center_x - 35 + int(head_turn * 10)
        right_eyebrow_x = center_x + 35 + int(head_turn * 10)
        
        # Eyebrow thickness based on raise level
        thickness = max(3, 8 - int(eyebrow_raise * 3))
        
        # Left eyebrow
        left_start = (left_eyebrow_x - self.eyebrow_length//2, eyebrow_y)
        left_end = (left_eyebrow_x + self.eyebrow_length//2, eyebrow_y - int(eyebrow_raise * 5))
        cv.line(canvas, left_start, left_end, self.eyebrow_color, thickness)
        
        # Right eyebrow
        right_start = (right_eyebrow_x - self.eyebrow_length//2, eyebrow_y - int(eyebrow_raise * 5))
        right_end = (right_eyebrow_x + self.eyebrow_length//2, eyebrow_y)
        cv.line(canvas, right_start, right_end, self.eyebrow_color, thickness)
    
    def draw_nose(self, canvas, center_x, center_y, head_turn=0):
        """Draw a simple cartoon nose"""
        nose_x = center_x + int(head_turn * 15)
        nose_y = center_y + 5
        
        # Simple triangular nose
        nose_points = np.array([
            [nose_x, nose_y - 10],
            [nose_x - 8, nose_y + 5],
            [nose_x + 8, nose_y + 5]
        ], np.int32)
        
        cv.fillPoly(canvas, [nose_points], self.skin_color)
        cv.polylines(canvas, [nose_points], True, self.outline_color, 2)
        
        # Nostrils
        cv.circle(canvas, (nose_x - 4, nose_y + 2), 2, self.outline_color, -1)
        cv.circle(canvas, (nose_x + 4, nose_y + 2), 2, self.outline_color, -1)
    
    def draw_mouth(self, canvas, center_x, center_y, mouth_open=0, head_turn=0):
        """Draw animated mouth"""
        mouth_x = center_x + int(head_turn * 12)
        mouth_y = center_y + 50
        
        mouth_height = max(5, 15 + int(mouth_open * 20))
        
        if mouth_open > 0.3:
            # Open mouth (surprised/speaking)
            cv.ellipse(canvas, (mouth_x, mouth_y), 
                       (self.mouth_width//2, mouth_height), 
                       0, 0, 360, (50, 50, 50), -1)  # Mouth interior
            cv.ellipse(canvas, (mouth_x, mouth_y), 
                       (self.mouth_width//2, mouth_height), 
                       0, 0, 360, self.outline_color, 2)
            
            # Teeth
            if mouth_height > 20:
                teeth_y = mouth_y - mouth_height//3
                for i in range(-2, 3):
                    tooth_x = mouth_x + i * 8
                    cv.rectangle(canvas, 
                               (tooth_x - 2, teeth_y - 5), 
                               (tooth_x + 2, teeth_y + 5), 
                               (255, 255, 255), -1)
        else:
            # Closed mouth (smile)
            mouth_points = np.array([
                [mouth_x - self.mouth_width//2, mouth_y],
                [mouth_x - self.mouth_width//4, mouth_y + 8],
                [mouth_x, mouth_y + 10],
                [mouth_x + self.mouth_width//4, mouth_y + 8],
                [mouth_x + self.mouth_width//2, mouth_y]
            ], np.int32)
            
            cv.fillPoly(canvas, [mouth_points], self.mouth_color)
            cv.polylines(canvas, [mouth_points], False, self.outline_color, 3)
    
    def draw_hair(self, canvas, center_x, center_y, head_turn=0):
        """Draw simple cartoon hair"""
        hair_color = (101, 67, 33)  # Brown
        
        # Hair strands
        hair_points = []
        for i in range(-60, 61, 20):
            x = center_x + i + int(head_turn * 20)
            y = center_y - self.head_size - 10 + abs(i) // 8
            hair_points.append([x, y])
        
        # Draw hair as connected curves
        if len(hair_points) > 2:
            hair_array = np.array(hair_points, np.int32)
            cv.polylines(canvas, [hair_array], False, hair_color, 8)
    
    def add_cartoon_effects(self, canvas):
        """Add cartoon-style effects and decorations"""
        # Add sparkles or other decorative elements
        sparkle_positions = [(50, 50), (350, 80), (80, 350), (320, 320)]
        
        for pos in sparkle_positions:
            # Draw sparkle
            cv.line(canvas, (pos[0]-5, pos[1]), (pos[0]+5, pos[1]), (255, 255, 0), 2)
            cv.line(canvas, (pos[0], pos[1]-5), (pos[0], pos[1]+5), (255, 255, 0), 2)
            cv.circle(canvas, pos, 3, (255, 255, 255), -1)
    
    def render_avatar(self, eyebrow_raise, blink_left, blink_right, head_turn, mouth_open=0):
        """Main method to render the complete avatar"""
        # Create canvas
        canvas = np.ones((self.canvas_size[1], self.canvas_size[0], 3), dtype=np.uint8) * 255
        
        # Smooth animations
        self.prev_eyebrow_raise = self.smooth_value(eyebrow_raise, self.prev_eyebrow_raise)
        self.prev_blink_left = self.smooth_value(blink_left, self.prev_blink_left)
        self.prev_blink_right = self.smooth_value(blink_right, self.prev_blink_right)
        self.prev_head_turn = self.smooth_value(head_turn, self.prev_head_turn, 0.2)
        self.prev_mouth_open = self.smooth_value(mouth_open, self.prev_mouth_open)
        
        # Draw avatar components
        center_x, center_y = self.draw_head(canvas, self.prev_head_turn)
        self.draw_hair(canvas, center_x, center_y, self.prev_head_turn)
        self.draw_eyebrows(canvas, center_x, center_y, self.prev_eyebrow_raise, self.prev_head_turn)
        self.draw_eyes(canvas, center_x, center_y, self.prev_blink_left, self.prev_blink_right, self.prev_head_turn)
        self.draw_nose(canvas, center_x, center_y, self.prev_head_turn)
        self.draw_mouth(canvas, center_x, center_y, self.prev_mouth_open, self.prev_head_turn)
        
        # Add cartoon effects
        self.add_cartoon_effects(canvas)
        
        # Add border
        cv.rectangle(canvas, (0, 0), (self.canvas_size[0]-1, self.canvas_size[1]-1), (100, 100, 100), 2)
        
        return canvas

class FaceCartoonFilter:
    """Apply cartoon filters to the actual face"""
    
    @staticmethod
    def apply_cartoon_filter(frame):
        """Apply cartoon-style filter to the input frame"""
        # Bilateral filter for smoothing while keeping edges sharp
        smooth = cv.bilateralFilter(frame, 15, 50, 50)
        
        # Create edge mask
        gray = cv.cvtColor(smooth, cv.COLOR_BGR2GRAY)
        gray_blur = cv.GaussianBlur(gray, (7, 7), 0)
        edges = cv.adaptiveThreshold(gray_blur, 255, cv.ADAPTIVE_THRESH_MEAN_C, 
                                   cv.THRESH_BINARY, 7, 7)
        edges = cv.cvtColor(edges, cv.COLOR_GRAY2BGR)
        
        # Combine smooth image with edges
        cartoon = cv.bitwise_and(smooth, edges)
        
        # Enhance colors
        cartoon = cv.addWeighted(cartoon, 0.8, smooth, 0.2, 0)
        
        return cartoon
    
    @staticmethod
    def apply_anime_filter(frame):
        """Apply anime-style filter"""
        # Reduce colors using kmeans
        data = frame.reshape((-1, 3))
        data = np.float32(data)
        
        criteria = (cv.TERM_CRITERIA_EPS + cv.TERM_CRITERIA_MAX_ITER, 20, 1.0)
        k = 8  # Number of color clusters
        
        _, labels, centers = cv.kmeans(data, k, None, criteria, 10, cv.KMEANS_RANDOM_CENTERS)
        centers = np.uint8(centers)
        
        # Map each pixel to its cluster center
        anime_data = centers[labels.flatten()]
        anime_frame = anime_data.reshape(frame.shape)
        
        # Add edge enhancement
        gray = cv.cvtColor(anime_frame, cv.COLOR_BGR2GRAY)
        edges = cv.adaptiveThreshold(gray, 255, cv.ADAPTIVE_THRESH_MEAN_C, 
                                   cv.THRESH_BINARY, 5, 5)
        edges = cv.cvtColor(edges, cv.COLOR_GRAY2BGR)
        
        # Combine
        result = cv.bitwise_and(anime_frame, edges)
        
        return result