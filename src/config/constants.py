"""
Application constants
Immutable values used throughout the application
"""

# MoveNet Keypoint Indices
KEYPOINT_DICT = {
    'nose': 0,
    'left_eye': 1,
    'right_eye': 2,
    'left_ear': 3,
    'right_ear': 4,
    'left_shoulder': 5,
    'right_shoulder': 6,
    'left_elbow': 7,
    'right_elbow': 8,
    'left_wrist': 9,
    'right_wrist': 10,
    'left_hip': 11,
    'right_hip': 12,
    'left_knee': 13,
    'right_knee': 14,
    'left_ankle': 15,
    'right_ankle': 16
}

# Body Connections for Skeleton Visualization
POSE_CONNECTIONS = [
    ('left_ear', 'left_eye'),
    ('left_eye', 'nose'),
    ('nose', 'right_eye'),
    ('right_eye', 'right_ear'),
    ('left_shoulder', 'right_shoulder'),
    ('left_shoulder', 'left_elbow'),
    ('left_elbow', 'left_wrist'),
    ('right_shoulder', 'right_elbow'),
    ('right_elbow', 'right_wrist'),
    ('left_shoulder', 'left_hip'),
    ('right_shoulder', 'right_hip'),
    ('left_hip', 'right_hip'),
    ('left_hip', 'left_knee'),
    ('left_knee', 'left_ankle'),
    ('right_hip', 'right_knee'),
    ('right_knee', 'right_ankle'),
]

# Exercise Types
class ExerciseType:
    PUSHUP = "pushup"
    SQUAT = "squat"
    PLANK = "plank"
    BADMINTON = "badminton"

# Exercise States
class PushUpState:
    UP = "UP"
    DOWN = "DOWN"
    TRANSITION = "TRANSITION"

class BadmintonState:
    READY = "READY"
    BACKSWING = "BACKSWING"
    CONTACT = "CONTACT"
    FOLLOW_THROUGH = "FOLLOW_THROUGH"

# Feedback Messages
FEEDBACK_MESSAGES = {
    # Push-up feedback
    'good_form': "✅ Perfect Form!",
    'feet_too_wide': "⚠️ Bring feet closer together",
    'feet_good': "✅ Feet position good",
    'elbow_angle_good': "✅ 90° reached",
    'elbow_angle_insufficient': "⚠️ Go deeper (90°)",
    'body_not_straight': "⚠️ Keep body straight",
    'body_straight': "✅ Body alignment good",
    'low_confidence': "⚠️ Full body not detected",
    'ready': "Ready to start",
    
    # Badminton feedback
    'serve_good': "✅ Good serve position",
    'serve_too_high': "⚠️ Racket too high for serve",
    'racket_ready': "✅ Ready stance",
    'follow_through_good': "✅ Good follow-through",
}

# Colors (BGR format for OpenCV)
COLORS = {
    'skeleton': (0, 255, 0),
    'keypoint': (255, 0, 0),
    'warning': (0, 165, 255),
    'error': (0, 0, 255),
    'success': (0, 255, 0),
    'text_bg': (0, 0, 0),
    'text': (255, 255, 255),
}

