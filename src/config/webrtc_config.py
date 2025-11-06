"""
WebRTC Configuration for Live Streaming
Defines STUN/TURN servers and streaming parameters.
"""

# WebRTC Configuration
WEBRTC_CONFIG = {
    "iceServers": [
        # Google's public STUN server
        {"urls": ["stun:stun.l.google.com:19302"]},
        {"urls": ["stun:stun1.l.google.com:19302"]},
        {"urls": ["stun:stun2.l.google.com:19302"]},
        {"urls": ["stun:stun3.l.google.com:19302"]},
        {"urls": ["stun:stun4.l.google.com:19302"]},
        
        # Additional STUN servers for better connectivity
        {"urls": ["stun:stun.stunprotocol.org:3478"]},
        {"urls": ["stun:stun.voip.blackberry.com:3478"]},
    ]
}

# Video stream constraints
VIDEO_CONSTRAINTS = {
    "video": {
        "width": {"ideal": 1280, "max": 1920},
        "height": {"ideal": 720, "max": 1080},
        "frameRate": {"ideal": 30, "max": 60}
    },
    "audio": False  # Audio not needed for workout tracking
}

# Processing parameters
PROCESSING_CONFIG = {
    "async_processing": True,  # Enable async processing for better performance
    "frame_skip": 1,  # Process every Nth frame (1 = process all frames)
    "buffer_size": 10,  # Frame buffer size
}

# Display settings
DISPLAY_CONFIG = {
    "show_fps": True,
    "show_skeleton": True,
    "show_angles": True,
    "show_feedback": True,
    "font_scale": 0.6,
    "line_thickness": 2,
}

