"""
Streamlit Application for AI Badminton Tracker
Separate interface for badminton detection
"""

import streamlit as st
import cv2
import numpy as np
from PIL import Image
import time
import tempfile
import os
import json
from datetime import datetime
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.detectors.badminton_detector import BadmintonServeDetector, BadmintonPlayDetector
from src.config.settings import MODEL_CONFIG, STREAMLIT_CONFIG, CAMERA_CONFIG
from src.config.constants import FEEDBACK_MESSAGES, BadmintonState
from src.utils.logger import setup_logger, get_logger
from src.config.settings import LOGGING_CONFIG

# Initialize logging
setup_logger(config=LOGGING_CONFIG)
logger = get_logger("BadmintonApp")

# Page configuration
st.set_page_config(
    page_title="AI Badminton Tracker",
    page_icon="🏸",
    layout=STREAMLIT_CONFIG['layout'],
    initial_sidebar_state=STREAMLIT_CONFIG['sidebar_state']
)


def initialize_session_state():
    """Initialize session state variables."""
    if 'detector' not in st.session_state:
        st.session_state.detector = None
    if 'camera_active' not in st.session_state:
        st.session_state.camera_active = False
    if 'video_capture' not in st.session_state:
        st.session_state.video_capture = None
    if 'badminton_mode' not in st.session_state:
        st.session_state.badminton_mode = "serve"
    if 'input_mode' not in st.session_state:
        st.session_state.input_mode = "webcam"


def load_detector(mode: str):
    """Load the badminton detector model."""
    logger.info(f"Loading BadmintonDetector in '{mode}' mode")
    
    if mode == "serve":
        detector = BadmintonServeDetector(MODEL_CONFIG['url'])
    else:  # play mode
        detector = BadmintonPlayDetector(MODEL_CONFIG['url'])
    
    logger.info("Model loaded successfully")
    return detector


def main():
    """Main application function."""
    initialize_session_state()
    
    # Title and description
    st.title("🏸 AI Badminton Tracker v2.0")
    st.markdown("""
    AI-powered badminton analysis for serves and real-time play.
    
    **Features:**
    - 🏸 Serve detection & validation
    - 🎯 Shot tracking (overhead/underhand)
    - 📊 Real-time statistics
    - 📥 JSON export with detailed analytics
    - 📝 Comprehensive logging
    """)
    
    logger.info("Badminton application started")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Mode selection
        badminton_mode = st.radio(
            "Detection Mode",
            options=["Learn Serve", "Real-time Play"],
            index=0,
            help="Choose between serve practice or real-time play tracking"
        )
        st.session_state.badminton_mode = "serve" if "Serve" in badminton_mode else "play"
        
        # Input mode selection
        input_mode = st.radio(
            "Input Source",
            options=["Webcam", "Upload Video"],
            index=0,
            help="Choose between live webcam or video file"
        )
        st.session_state.input_mode = input_mode.lower().replace(" ", "_")
        
        # Camera selection (only for webcam mode)
        if input_mode == "Webcam":
            camera_index = st.selectbox(
                "Select Camera",
                options=[0, 1, 2],
                index=0,
                help="Select your camera device"
            )
        else:
            camera_index = 0
        
        # Video upload
        uploaded_file = None
        if input_mode == "Upload Video":
            uploaded_file = st.file_uploader(
                "Choose a video file",
                type=["mp4", "avi", "mov", "mkv"],
                help="Upload a video of your badminton practice"
            )
        
        st.markdown("---")
        
        # Instructions
        st.header("📋 Instructions")
        
        if st.session_state.badminton_mode == "serve":
            st.markdown("""
            **Serve Practice Mode:**
            1. Stand in serve position
            2. Keep full body visible
            3. Hold racket below waist at start
            4. Execute serve motion
            5. System validates each serve
            
            **Proper Serve:**
            - Racket starts below waist
            - Stable ready stance
            - Smooth upward motion
            - Good follow-through
            """)
        else:
            st.markdown("""
            **Real-time Play Mode:**
            1. Position yourself in frame
            2. Start playing/practicing
            3. System detects each shot
            4. Tracks shot types (overhead/underhand)
            
            **Tips:**
            - Keep full body visible
            - Side angle works best
            - Good lighting important
            - Natural playing motion
            """)
    
    # Main content area
    col1, col2 = st.columns([3, 1])
    
    with col1:
        # Video placeholder
        video_placeholder = st.empty()
        
        # Control buttons
        button_col1, button_col2, button_col3 = st.columns(3)
        
        with button_col1:
            if input_mode == "Webcam":
                start_button = st.button("🎥 Start Camera", type="primary")
            else:
                start_button = st.button("▶️ Process Video", type="primary",
                                       disabled=(uploaded_file is None))
        
        with button_col2:
            stop_button = st.button("⏹️ Stop")
        
        with button_col3:
            reset_button = st.button("🔄 Reset Counter")
    
    with col2:
        # Statistics panel
        st.header("📊 Statistics")
        count_placeholder = st.empty()
        state_placeholder = st.empty()
        feedback_placeholder = st.empty()
        
        # Real-time JSON Export
        st.markdown("---")
        st.header("📥 Real-time Export")
        json_placeholder = st.empty()
    
    # Handle start button
    if start_button:
        # Load detector
        detector = load_detector(st.session_state.badminton_mode)
        st.session_state.detector = detector
        detector.reset_counter()
        
        if input_mode == "Webcam":
            st.session_state.camera_active = True
            if st.session_state.video_capture is None:
                st.session_state.video_capture = cv2.VideoCapture(camera_index)
                st.session_state.video_capture.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_CONFIG['frame_width'])
                st.session_state.video_capture.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_CONFIG['frame_height'])
        else:  # Video upload
            if uploaded_file is not None:
                st.session_state.video_active = True
                tfile = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4')
                tfile.write(uploaded_file.read())
                tfile.close()
                if st.session_state.video_capture is None:
                    st.session_state.video_capture = cv2.VideoCapture(tfile.name)
    
    # Handle stop button
    if stop_button:
        st.session_state.camera_active = False
        st.session_state.video_active = False
        if st.session_state.video_capture is not None:
            st.session_state.video_capture.release()
            st.session_state.video_capture = None
    
    # Handle reset button
    if reset_button:
        if st.session_state.detector is not None:
            st.session_state.detector.reset_counter()
            st.success("Counter reset!")
    
    # Main video loop
    if (st.session_state.camera_active or getattr(st.session_state, 'video_active', False)) and st.session_state.video_capture is not None:
        detector = st.session_state.detector
        cap = st.session_state.video_capture
        
        frame_count = 0
        
        while st.session_state.camera_active or getattr(st.session_state, 'video_active', False):
            ret, frame = cap.read()
            
            if not ret:
                break
            
            frame_count += 1
            current_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
            
            # Process frame
            annotated_frame, analysis = detector.process_frame(frame, frame_count, current_fps)
            
            # Convert BGR to RGB for display
            frame_rgb = cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB)
            
            # Display video
            video_placeholder.image(frame_rgb, channels="RGB", use_column_width=True)
            
            # Update statistics
            stats = detector.get_statistics()
            
            with count_placeholder.container():
                if st.session_state.badminton_mode == "serve":
                    col_a, col_b = st.columns(2)
                    with col_a:
                        st.metric("✅ Good Serves", stats['count'])
                    with col_b:
                        st.metric("❌ Failed Serves", stats['incorrect_count'])
                    st.metric("📊 Total Attempts", stats['total'])
                else:  # play mode
                    st.metric("🎯 Shots Detected", stats['count'])
                    if 'wrist_velocity' in analysis:
                        st.metric("⚡ Current Velocity", int(analysis['wrist_velocity']))
            
            with state_placeholder.container():
                st.metric("Current State", analysis.get('state', 'READY'))
            
            # Display feedback
            if 'form_feedback' in analysis:
                with feedback_placeholder.container():
                    st.markdown("**Real-time Feedback:**")
                    for feedback in analysis['form_feedback']:
                        if '✅' in feedback:
                            st.success(feedback)
                        elif '⚠️' in feedback:
                            st.warning(feedback)
                        else:
                            st.info(feedback)
            
            # Real-time JSON Export
            with json_placeholder.container():
                if stats['total'] > 0:
                    detailed_report = detector.get_detailed_report()
                    
                    detailed_report['metadata'] = {
                        'mode': st.session_state.badminton_mode,
                        'session_type': st.session_state.input_mode,
                        'current_frame': frame_count,
                        'export_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    }
                    
                    json_string = json.dumps(detailed_report, indent=2)
                    
                    st.download_button(
                        label=f"📥 Download JSON ({stats['total']} actions)",
                        data=json_string,
                        file_name=f"badminton_{st.session_state.badminton_mode}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json",
                        key=f"badminton_json_{frame_count}"
                    )
                    
                    with st.expander("👁️ Preview JSON Data"):
                        st.json(detailed_report)
                else:
                    st.info("Start practice to enable export")
            
            # Small delay for webcam
            if st.session_state.camera_active:
                time.sleep(0.01)
    
    else:
        # Display placeholder
        with video_placeholder.container():
            st.info("👆 Click 'Start Camera' or upload a video to begin badminton tracking")
            
            st.markdown("""
            ### 🏸 Position Tips:
            - Full body should be visible
            - Side angle works best for serves
            - Front angle works for play mode
            - Ensure good lighting
            
            ### 🎯 Mode Descriptions:
            
            **Learn Serve:**
            - Practice proper serve technique
            - Get real-time validation
            - Track successful serves
            - Identify areas for improvement
            
            **Real-time Play:**
            - Track all shots during practice
            - Detect shot types (overhead/underhand)
            - Monitor activity level
            - Analyze playing patterns
            """)


if __name__ == "__main__":
    main()

