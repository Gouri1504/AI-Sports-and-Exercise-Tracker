"""
WebRTC Live Streaming for Real-time Workout Analysis
Uses streamlit-webrtc for real-time video processing.
"""

import streamlit as st
import cv2
import numpy as np
import json
from datetime import datetime
from typing import Optional
import av

try:
    from streamlit_webrtc import (
        webrtc_streamer,
        WebRtcMode,
        RTCConfiguration,
        VideoProcessorBase,
    )
    WEBRTC_AVAILABLE = True
except ImportError:
    WEBRTC_AVAILABLE = False

from ..detectors.pushup_detector import PushUpDetector
from ..detectors.badminton_detector import BadmintonPlayDetector, BadmintonServeDetector
from ..utils.logger import get_logger
from ..utils.pose_utils import PoseDetector


logger = get_logger(__name__)


# WebRTC Configuration
RTC_CONFIGURATION = RTCConfiguration(
    {"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]}
)


class WorkoutVideoProcessor(VideoProcessorBase):
    """
    Video processor for WebRTC stream.
    Performs real-time workout analysis on video frames.
    """
    
    def __init__(self):
        """Initialize video processor."""
        self.detector = None
        self.pose_detector = None
        self.workout_type = 'pushup'
        self.frame_count = 0
        self.fps = 30  # Default FPS
        self.logger = get_logger(self.__class__.__name__)
        
        # Initialize detectors
        self._initialize_detectors()
    
    def _initialize_detectors(self):
        """Initialize pose detector and workout detector."""
        try:
            self.pose_detector = PoseDetector()
            self.detector = PushUpDetector()
            self.logger.info("Detectors initialized successfully")
        except Exception as e:
            self.logger.error(f"Error initializing detectors: {str(e)}")
    
    def set_workout_type(self, workout_type: str):
        """Set the type of workout to detect."""
        self.workout_type = workout_type.lower()
        
        # Reinitialize detector based on workout type
        if workout_type == 'pushup':
            self.detector = PushUpDetector()
        elif workout_type == 'badminton_play':
            self.detector = BadmintonPlayDetector()
        elif workout_type == 'badminton_serve':
            self.detector = BadmintonServeDetector()
        
        self.logger.info(f"Workout type set to: {workout_type}")
    
    def reset(self):
        """Reset detector counters."""
        if self.detector:
            self.detector.reset_counter()
            self.frame_count = 0
            self.logger.info("Detector reset")
    
    def recv(self, frame):
        """
        Receive and process video frame.
        
        Args:
            frame: Video frame from WebRTC
            
        Returns:
            Processed frame with annotations
        """
        # Convert frame to numpy array
        img = frame.to_ndarray(format="bgr24")
        
        # Process frame
        if self.detector and self.pose_detector:
            try:
                self.frame_count += 1
                
                # Process frame with detector
                annotated_frame = self.detector.process_frame(
                    img,
                    self.pose_detector,
                    frame_number=self.frame_count,
                    fps=self.fps
                )
                
                # Add frame counter
                cv2.putText(
                    annotated_frame,
                    f"Frame: {self.frame_count}",
                    (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2
                )
                
                img = annotated_frame
                
            except Exception as e:
                self.logger.error(f"Error processing frame: {str(e)}")
        
        # Convert back to av.VideoFrame
        return av.VideoFrame.from_ndarray(img, format="bgr24")
    
    def get_statistics(self):
        """Get current workout statistics."""
        if self.detector:
            return self.detector.get_statistics()
        return {}
    
    def get_detailed_report(self):
        """Get detailed workout report."""
        if self.detector:
            return self.detector.get_detailed_report()
        return {}


def initialize_session_state():
    """Initialize Streamlit session state variables."""
    if 'webrtc_processor' not in st.session_state:
        st.session_state.webrtc_processor = None
    if 'workout_stats' not in st.session_state:
        st.session_state.workout_stats = {}
    if 'live_session_active' not in st.session_state:
        st.session_state.live_session_active = False


def main():
    """Main Streamlit application for WebRTC Live Streaming."""
    st.set_page_config(
        page_title="Live Workout Tracker",
        page_icon="📹",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    initialize_session_state()
    
    # Header
    st.title("📹 Live Workout Tracker")
    st.markdown("**Real-time workout analysis using your webcam**")
    st.markdown("---")
    
    # Check if WebRTC is available
    if not WEBRTC_AVAILABLE:
        st.error(
            "⚠️ streamlit-webrtc not installed!\n\n"
            "Please install it: `pip install streamlit-webrtc`"
        )
        return
    
    # Sidebar - Configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        workout_type = st.selectbox(
            "Workout Type",
            ["Push-ups", "Badminton Play", "Badminton Serve"],
            help="Select the type of workout to track"
        )
        
        # Map workout type to detector
        workout_map = {
            "Push-ups": "pushup",
            "Badminton Play": "badminton_play",
            "Badminton Serve": "badminton_serve"
        }
        
        st.markdown("---")
        
        # Display controls
        st.header("📊 Display Options")
        show_skeleton = st.checkbox("Show Skeleton", value=True)
        show_angles = st.checkbox("Show Angles", value=True)
        show_feedback = st.checkbox("Show Feedback", value=True)
        
        st.markdown("---")
        
        # Session controls
        st.header("🎮 Session Controls")
        
        if st.button("🔄 Reset Counter", type="secondary"):
            if st.session_state.webrtc_processor:
                st.session_state.webrtc_processor.reset()
                st.success("Counter reset!")
    
    # Main content
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📷 Live Camera Feed")
        
        # Create video processor
        ctx = webrtc_streamer(
            key="workout-tracker",
            mode=WebRtcMode.SENDRECV,
            rtc_configuration=RTC_CONFIGURATION,
            video_processor_factory=WorkoutVideoProcessor,
            media_stream_constraints={
                "video": {
                    "width": {"ideal": 1280},
                    "height": {"ideal": 720},
                },
                "audio": False
            },
            async_processing=True,
        )
        
        # Store processor reference
        if ctx.video_processor:
            st.session_state.webrtc_processor = ctx.video_processor
            ctx.video_processor.set_workout_type(workout_map[workout_type])
            st.session_state.live_session_active = True
        
        # Instructions
        with st.expander("ℹ️ How to use"):
            st.markdown("""
            ### Instructions:
            1. **Click START** to begin camera access
            2. **Position yourself** so your full body is visible
            3. **Start your workout** - the system will automatically track
            4. **View real-time stats** in the sidebar
            5. **Download report** when finished
            
            ### Tips:
            - Ensure good lighting
            - Keep your full body in frame
            - Maintain some distance from the camera
            - Wear contrasting clothing for better detection
            """)
    
    with col2:
        st.subheader("📈 Live Statistics")
        
        # Statistics display area
        stats_placeholder = st.empty()
        
        # Update statistics in real-time
        if st.session_state.live_session_active and st.session_state.webrtc_processor:
            processor = st.session_state.webrtc_processor
            
            try:
                stats = processor.get_statistics()
                
                if stats:
                    with stats_placeholder.container():
                        # Metrics
                        if workout_type == "Push-ups":
                            correct = stats.get('correct_count', 0)
                            incorrect = stats.get('incorrect_count', 0)
                            total = stats.get('total', 0)
                            
                            st.metric("✅ Correct Reps", correct)
                            st.metric("❌ Incorrect Reps", incorrect)
                            st.metric("📊 Total Attempts", total)
                            
                            if total > 0:
                                accuracy = (correct / total) * 100
                                st.metric("🎯 Form Accuracy", f"{accuracy:.1f}%")
                            
                            # Current state
                            state = stats.get('current_state', 'UNKNOWN')
                            st.info(f"Current State: **{state}**")
                            
                            # Form feedback
                            feedback = stats.get('current_feedback', [])
                            if feedback:
                                st.warning("⚠️ Form Issues:")
                                for issue in feedback:
                                    st.write(f"- {issue}")
                        
                        elif "Badminton" in workout_type:
                            shot_count = stats.get('shot_count', 0)
                            st.metric("🏸 Shots Detected", shot_count)
                            
                            current_shot = stats.get('current_shot_type', 'None')
                            st.info(f"Current Shot: **{current_shot}**")
            
            except Exception as e:
                logger.error(f"Error updating statistics: {str(e)}")
                st.error("Error updating statistics")
        else:
            stats_placeholder.info("👈 Start the camera to see live statistics")
        
        # Download report button
        st.markdown("---")
        
        if st.button("📥 Download Session Report", type="primary"):
            if st.session_state.webrtc_processor:
                try:
                    report = st.session_state.webrtc_processor.get_detailed_report()
                    
                    if report:
                        # Add timestamp
                        report['session_end'] = datetime.now().isoformat()
                        
                        # Convert to JSON
                        report_json = json.dumps(report, indent=2)
                        
                        # Download button
                        st.download_button(
                            label="💾 Download JSON Report",
                            data=report_json,
                            file_name=f"live_workout_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json"
                        )
                        
                        st.success("✅ Report generated successfully!")
                    else:
                        st.warning("No workout data to report")
                
                except Exception as e:
                    logger.error(f"Error generating report: {str(e)}")
                    st.error(f"Error generating report: {str(e)}")
            else:
                st.warning("Please start the camera first")
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: gray;'>
        <p>💡 <strong>Tip:</strong> For best results, ensure your full body is visible in the frame</p>
        </div>
        """,
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()

