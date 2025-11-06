"""
Streamlit Application for AI Push-up Tracker.
Main entry point for the web interface.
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

from src.detectors.pushup_detector import PushUpDetector
from src.config.settings import MODEL_CONFIG, STREAMLIT_CONFIG, CAMERA_CONFIG
from src.config.constants import FEEDBACK_MESSAGES
from src.utils.logger import setup_logger, get_logger
from src.config.settings import LOGGING_CONFIG

# Initialize logging
setup_logger(config=LOGGING_CONFIG)
logger = get_logger("StreamlitApp")


# Page configuration
st.set_page_config(
    page_title=STREAMLIT_CONFIG['page_title'],
    page_icon=STREAMLIT_CONFIG['page_icon'],
    layout=STREAMLIT_CONFIG['layout'],
    initial_sidebar_state=STREAMLIT_CONFIG['sidebar_state']
)


def initialize_session_state():
    """Initialize Streamlit session state variables."""
    if 'detector' not in st.session_state:
        st.session_state.detector = None
    if 'camera_active' not in st.session_state:
        st.session_state.camera_active = False
    if 'video_active' not in st.session_state:
        st.session_state.video_active = False
    if 'video_capture' not in st.session_state:
        st.session_state.video_capture = None
    if 'input_mode' not in st.session_state:
        st.session_state.input_mode = "webcam"  # webcam or video


def load_detector():
    """Load the push-up detector model."""
    if st.session_state.detector is None:
        with st.spinner("Loading AI model..."):
            logger.info("Loading PushUpDetector model")
            st.session_state.detector = PushUpDetector(MODEL_CONFIG['url'])
            logger.info("Model loaded successfully")
    return st.session_state.detector


def main():
    """Main application function."""
    initialize_session_state()
    
    # Title and description
    st.title("💪 AI Push-up Tracker v2.0")
    st.markdown("""
    This application uses AI to track your push-ups and provide real-time feedback on your form.
    
    **Features:**
    - ✅ Real-time push-up counting
    - ✅ Form analysis (90° elbow angle, body alignment)
    - ✅ Feet position feedback
    - ✅ Full body detection
    - 🆕 **Real-time JSON export** (NEW in v2.0!)
    - 🆕 **Comprehensive logging** (NEW in v2.0!)
    """)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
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
            camera_index = 0  # Default, won't be used
        
        # Video upload (only for video mode)
        uploaded_file = None
        if input_mode == "Upload Video":
            uploaded_file = st.file_uploader(
                "Choose a video file",
                type=["mp4", "avi", "mov", "mkv"],
                help="Upload a video of your push-up workout"
            )
            
            # Playback speed control
            playback_speed = st.slider(
                "Playback Speed",
                min_value=0.25,
                max_value=4.0,
                value=1.0,
                step=0.25,
                help="1.0 = normal speed, 2.0 = 2x faster, 0.5 = half speed"
            )
            STREAMLIT_CONFIG['video_playback_speed'] = playback_speed
        
        st.markdown("---")
        
        # Instructions
        st.header("📋 Instructions")
        st.markdown("""
        1. Click **Start Camera** button
        2. Position yourself so your full body is visible
        3. Start doing push-ups!
        4. Follow the real-time feedback
        
        **Tips for best results:**
        - Ensure good lighting
        - Wear contrasting clothes
        - Keep full body in frame
        - Position camera at side angle
        """)
        
        st.markdown("---")
        
        # Form guidelines
        st.header("✅ Proper Form")
        st.markdown("""
        - **Hands**: Shoulder-width apart
        - **Feet**: Close together
        - **Body**: Straight line (plank position)
        - **Depth**: Elbows at 90° at bottom
        - **Movement**: Controlled up and down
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
            if input_mode == "Webcam":
                stop_button = st.button("⏹️ Stop Camera")
            else:
                stop_button = st.button("⏹️ Stop Processing")
        
        with button_col3:
            reset_button = st.button("🔄 Reset Counter")
    
    with col2:
        # Statistics panel
        st.header("📊 Statistics")
        count_placeholder = st.empty()
        state_placeholder = st.empty()
        feedback_placeholder = st.empty()
        
        # Real-time JSON Export section
        st.markdown("---")
        st.header("📥 Real-time Export")
        json_placeholder = st.empty()
    
    # Handle start button
    if start_button:
        # Load detector
        detector = load_detector()
        
        # Reset counter when starting new session
        if detector is not None:
            detector.reset_counter()
        
        if input_mode == "Webcam":
            st.session_state.camera_active = True
            # Initialize video capture
            if st.session_state.video_capture is None:
                st.session_state.video_capture = cv2.VideoCapture(camera_index)
                st.session_state.video_capture.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_CONFIG['frame_width'])
                st.session_state.video_capture.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_CONFIG['frame_height'])
        else:  # Video upload mode
            if uploaded_file is not None:
                st.session_state.video_active = True
                # Save uploaded file to temporary location
                tfile = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4')
                tfile.write(uploaded_file.read())
                tfile.close()
                # Initialize video capture from file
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
    
    # Main video loop (for both webcam and video file)
    if (st.session_state.camera_active or st.session_state.video_active) and st.session_state.video_capture is not None:
        detector = st.session_state.detector
        cap = st.session_state.video_capture
        
        # FPS calculation
        fps_time = time.time()
        fps = 0
        
        # Progress bar for video files
        if st.session_state.video_active:
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            video_fps = cap.get(cv2.CAP_PROP_FPS)
            playback_speed = STREAMLIT_CONFIG.get('video_playback_speed', 1.0)
            frame_delay = (1.0 / video_fps) / playback_speed  # Delay adjusted for playback speed
            progress_bar = st.progress(0)
            progress_text = st.empty()
        
        frame_count = 0
        last_frame_time = time.time()
        
        while st.session_state.camera_active or st.session_state.video_active:
            ret, frame = cap.read()
            
            if not ret:
                if st.session_state.video_active:
                    # Video finished - generate JSON report
                    final_stats = detector.get_statistics()
                    detailed_report = detector.get_detailed_report()
                    
                    # Add metadata to report
                    detailed_report['metadata'] = {
                        'total_frames': total_frames,
                        'fps': video_fps,
                        'duration': round(total_frames / video_fps, 2),
                        'processed_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    }
                    
                    # Store in session state for download
                    st.session_state.json_report = json.dumps(detailed_report, indent=2)
                    
                    st.success(f"✅ Video processing complete!")
                    st.info(f"Correct: {final_stats['count']} | Incorrect: {final_stats['incorrect_count']} | Total: {final_stats['total']}")
                    
                    # Download button for JSON
                    col1, col2 = st.columns(2)
                    with col1:
                        st.download_button(
                            label="📥 Download JSON Report",
                            data=st.session_state.json_report,
                            file_name=f"pushup_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json"
                        )
                    with col2:
                        if st.button("📊 View Report"):
                            st.json(detailed_report)
                    
                    st.session_state.video_active = False
                    if st.session_state.video_capture is not None:
                        st.session_state.video_capture.release()
                        st.session_state.video_capture = None
                else:
                    st.error("Failed to read from camera. Please check your camera connection.")
                break
            
            frame_count += 1
            
            # Process frame with frame number and FPS for tracking
            current_fps = cap.get(cv2.CAP_PROP_FPS) if st.session_state.video_active else 30.0
            annotated_frame, analysis = detector.process_frame(frame, frame_count, current_fps)
            
            # Calculate FPS
            current_time = time.time()
            fps = 1 / (current_time - fps_time + 1e-6)
            fps_time = current_time
            
            # Add FPS to frame
            cv2.putText(
                annotated_frame,
                f"FPS: {int(fps)}",
                (annotated_frame.shape[1] - 150, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )
            
            # Convert BGR to RGB for display
            frame_rgb = cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB)
            
            # Display video
            video_placeholder.image(frame_rgb, channels="RGB", use_column_width=True)
            
            # Update progress for video files
            if st.session_state.video_active:
                # Prevent division by zero if total_frames is 0
                if total_frames > 0:
                progress = min(frame_count / total_frames, 1.0)
                progress_bar.progress(progress)
                progress_text.text(f"Processing: Frame {frame_count}/{total_frames}")
                else:
                    progress_bar.progress(0.5)
                    progress_text.text(f"Processing: Frame {frame_count}")
                
                # Delay to play video at normal speed
                elapsed = time.time() - last_frame_time
                if elapsed < frame_delay:
                    time.sleep(frame_delay - elapsed)
                last_frame_time = time.time()
            
            # Update statistics
            stats = detector.get_statistics()
            
            with count_placeholder.container():
                col_a, col_b = st.columns(2)
                with col_a:
                    st.metric("✅ Correct", stats['count'], delta=None)
                with col_b:
                    st.metric("❌ Incorrect", stats['incorrect_count'], delta=None)
                st.metric("📊 Total Attempts", stats['total'])
            
            with state_placeholder.container():
                state_emoji = "🔽" if stats['state'] == "DOWN" else "🔼"
                st.metric("Current State", f"{state_emoji} {stats['state']}")
            
            # Display feedback
            if analysis and 'form_feedback' in analysis:
                with feedback_placeholder.container():
                    st.markdown("**Real-time Feedback:**")
                    for feedback in analysis['form_feedback']:
                        if '✅' in feedback:
                            st.success(feedback)
                        elif '⚠️' in feedback:
                            st.warning(feedback)
                        else:
                            st.info(feedback)
            
            # Real-time JSON Export (Task 1 Implementation!)
            with json_placeholder.container():
                if stats['total'] > 0:
                    # Get current detailed report
                    detailed_report = detector.get_detailed_report()
                    
                    # Add session metadata
                    detailed_report['metadata'] = {
                        'session_type': st.session_state.input_mode,
                        'current_frame': frame_count,
                        'export_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    }
                    
                    # Generate JSON string
                    json_string = json.dumps(detailed_report, indent=2)
                    
                    # Download button - updates in real-time!
                    st.download_button(
                        label=f"📥 Download JSON ({stats['total']} reps)",
                        data=json_string,
                        file_name=f"workout_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json",
                        key=f"realtime_json_{frame_count}"  # Unique key per frame
                    )
                    
                    # Preview expandable
                    with st.expander("👁️ Preview JSON Data"):
                        st.json(detailed_report)
                    
                    # Log the export availability
                    if frame_count % 30 == 0:  # Log every 30 frames to avoid spam
                        logger.debug(f"Real-time JSON available: {stats['total']} reps, frame {frame_count}")
                else:
                    st.info("Start workout to enable export")
            
            # Small delay to reduce CPU usage (only for webcam, not for video processing)
            if st.session_state.camera_active:
                time.sleep(0.01)
    
    else:
        # Display placeholder when camera/video is off
        with video_placeholder.container():
            if input_mode == "Webcam":
                st.info("👆 Click 'Start Camera' to begin tracking your push-ups")
            else:
                st.info("👆 Upload a video file and click 'Process Video' to analyze your push-ups")
            
            # Display example image or instructions
            st.markdown("""
            ### 🎯 Position yourself correctly:
            - Stand or get in push-up position where the camera can see your full body
            - Best angle: Side view (camera positioned to your left or right)
            - Ensure good lighting and clear background
            
            ### 📹 Video Upload Tips:
            - Supported formats: MP4, AVI, MOV, MKV
            - Ensure full body is visible throughout the video
            - Side angle works best for accurate detection
            """)


if __name__ == "__main__":
    main()

