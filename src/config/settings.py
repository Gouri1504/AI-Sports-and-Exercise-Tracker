"""
Application settings and configuration
Centralized configuration management
"""

import os
from pathlib import Path

# Base directories
BASE_DIR = Path(__file__).resolve().parent.parent.parent
SRC_DIR = BASE_DIR / "src"
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"
MODELS_DIR = DATA_DIR / "models"

# Create directories if they don't exist
for directory in [DATA_DIR, LOGS_DIR, MODELS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Model Configuration
MODEL_CONFIG = {
    "name": "movenet_lightning",
    "url": "https://tfhub.dev/google/movenet/singlepose/lightning/4",
    "input_size": 192,
}

# Push-up Detection Thresholds
PUSHUP_THRESHOLDS = {
    "down_angle": 90,
    "up_angle": 160,
    "angle_tolerance": 10,
    "body_alignment_threshold": 20,
}

# Badminton Detection Thresholds
BADMINTON_THRESHOLDS = {
    "serve_height_ratio": 0.5,  # Racket should be below waist
    "swing_speed_threshold": 50,  # Minimum speed for shot detection
    "ready_stance_threshold": 0.8,  # Body alignment for ready position
}

# Feedback Thresholds
FEEDBACK_THRESHOLDS = {
    "feet_distance_ratio": 0.15,
    "body_straight_threshold": 15,
    "depth_threshold": 85,
    "confidence_threshold": 0.3,
}

# Visualization Settings
VISUALIZATION = {
    "line_thickness": 2,
    "circle_radius": 5,
    "font_scale": 0.6,
    "font_thickness": 2,
    "text_color": (255, 255, 255),
    "success_color": (0, 255, 0),
    "warning_color": (0, 165, 255),
    "error_color": (0, 0, 255),
}

# Streamlit Configuration
STREAMLIT_CONFIG = {
    "page_title": "AI Sports Tracker",
    "page_icon": "🏃",
    "layout": "wide",
    "sidebar_state": "expanded",
    "video_playback_speed": 1.0,
}

# Camera Settings
CAMERA_CONFIG = {
    "default_camera": 0,
    "frame_width": 640,
    "frame_height": 480,
    "fps": 30,
}

# Logging Configuration
LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "detailed": {
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s"
        },
        "simple": {
            "format": "%(levelname)s - %(message)s"
        }
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "level": "INFO",
            "formatter": "simple",
            "stream": "ext://sys.stdout"
        },
        "file": {
            "class": "logging.handlers.RotatingFileHandler",
            "level": "DEBUG",
            "formatter": "detailed",
            "filename": str(LOGS_DIR / "app.log"),
            "maxBytes": 10485760,  # 10MB
            "backupCount": 5
        }
    },
    "root": {
        "level": "DEBUG",
        "handlers": ["console", "file"]
    }
}

# Export settings
JSON_EXPORT_CONFIG = {
    "auto_save": True,
    "include_metadata": True,
    "pretty_print": True,
    "real_time_updates": True,
}

