import math

def distance(point1, point2):
    """Calculate Euclidean distance between two points."""
    x1, y1 = point1
    x2, y2 = point2
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)

def blink_ratio(landmarks, eye_indices):
    """Compute blink ratio for an eye."""
    right = landmarks[eye_indices[0]]
    left = landmarks[eye_indices[8]]
    top = landmarks[eye_indices[12]]
    bottom = landmarks[eye_indices[4]]

    horizontal = distance(right, left)
    vertical = distance(top, bottom) + 0.001  # avoid divide-by-zero

    return horizontal / vertical
