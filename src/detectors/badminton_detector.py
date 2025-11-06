"""
Badminton Detection and Analysis Module
Contains logic for detecting badminton serves and real-time play analysis
"""

import numpy as np
from typing import Dict, List, Tuple, Optional
import cv2

from ..core.base_detector import BaseDetector
from ..utils.pose_utils import (
    PoseDetector,
    calculate_angle,
    calculate_distance,
    get_keypoint_coords,
    check_full_body_visible,
    get_average_keypoint,
)
from ..utils.visualization import (
    draw_skeleton,
    draw_angle_on_frame,
    put_text_with_background,
)
from ..config.constants import BadmintonState, FEEDBACK_MESSAGES, COLORS
from ..config.settings import BADMINTON_THRESHOLDS, FEEDBACK_THRESHOLDS


class BadmintonDetector(BaseDetector):
    """Main class for badminton detection and analysis."""
    
    def __init__(self, model_url: str, mode: str = "serve"):
        """
        Initialize the badminton detector.
        
        Args:
            model_url: TensorFlow Hub URL for MoveNet model
            mode: Detection mode - "serve" or "play"
        """
        super().__init__(model_url)
        self.pose_detector = PoseDetector(model_url)
        self.mode = mode  # "serve" or "play"
        self.reset_counter()
        self.logger.info(f"BadmintonDetector initialized in '{mode}' mode with logging")
        
        # Thresholds
        self.serve_height_ratio = BADMINTON_THRESHOLDS['serve_height_ratio']
        self.swing_speed_threshold = BADMINTON_THRESHOLDS['swing_speed_threshold']
        self.ready_stance_threshold = BADMINTON_THRESHOLDS['ready_stance_threshold']
        
        # State tracking
        self.current_state = BadmintonState.READY
        self.previous_state = BadmintonState.READY
        self.previous_wrist_position = None
        self.wrist_velocity = 0
        
        # Serve specific
        self.serve_valid = False
        self.racket_below_waist = False
        
    def reset_counter(self) -> None:
        """Reset counters and state."""
        self.count = 0  # Successful serves/shots
        self.incorrect_count = 0  # Failed serves/shots
        self.feedback_list = []
        self.current_state = BadmintonState.READY
        self.previous_state = BadmintonState.READY
        self.rep_data = []
        self.current_action_start_frame = None
        self.current_action_feedback = []
        self.previous_wrist_position = None
        self.logger.info("BadmintonDetector counter reset")
    
    def detect_pose(self, frame: np.ndarray) -> Optional[np.ndarray]:
        """
        Detect pose in frame.
        
        Args:
            frame: Input frame (BGR format)
            
        Returns:
            Keypoints array or None
        """
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        keypoints = self.pose_detector.detect(frame_rgb)
        return keypoints
    
    def analyze_serve(
        self,
        keypoints: np.ndarray,
        frame_shape: Tuple[int, int]
    ) -> Dict:
        """
        Analyze badminton serve form.
        
        Args:
            keypoints: Detected keypoints
            frame_shape: Shape of frame (height, width)
            
        Returns:
            Dictionary containing analysis results
        """
        height, width = frame_shape
        
        results = {
            'full_body_visible': False,
            'racket_height_valid': False,
            'ready_stance': False,
            'serve_quality': 'unknown',
            'feedback': [],
        }
        
        # Check full body visibility
        results['full_body_visible'] = check_full_body_visible(keypoints)
        
        if not results['full_body_visible']:
            results['feedback'].append("⚠️ Full body not detected")
            return results
        
        # Get wrist position (racket hand - assume right hand for now)
        wrist_x, wrist_y, wrist_conf = get_keypoint_coords(keypoints, 'right_wrist', frame_shape)
        
        # Get hip position to check serve height
        hip_x, hip_y, hip_conf = get_average_keypoint(
            keypoints, ['left_hip', 'right_hip'], frame_shape
        )
        
        # Check if racket is below waist (valid serve position)
        if wrist_conf > FEEDBACK_THRESHOLDS['confidence_threshold'] and hip_conf > FEEDBACK_THRESHOLDS['confidence_threshold']:
            if wrist_y > hip_y:  # Wrist below hip (lower on screen = higher y value)
                results['racket_height_valid'] = True
                results['feedback'].append("✅ Good serve position")
            else:
                results['feedback'].append("⚠️ Racket too high for serve")
        
        # Check ready stance (shoulder width, knees slightly bent)
        left_shoulder_x, left_shoulder_y, left_shoulder_conf = get_keypoint_coords(keypoints, 'left_shoulder', frame_shape)
        right_shoulder_x, right_shoulder_y, right_shoulder_conf = get_keypoint_coords(keypoints, 'right_shoulder', frame_shape)
        
        if left_shoulder_conf > FEEDBACK_THRESHOLDS['confidence_threshold'] and right_shoulder_conf > FEEDBACK_THRESHOLDS['confidence_threshold']:
            shoulder_distance = calculate_distance((left_shoulder_x, left_shoulder_y), (right_shoulder_x, right_shoulder_y))
            # Normalize by frame width
            shoulder_ratio = shoulder_distance / width
            
            if shoulder_ratio > 0.15:  # Reasonable shoulder width
                results['ready_stance'] = True
                results['feedback'].append("✅ Good ready stance")
        
        return results
    
    def analyze_play(
        self,
        keypoints: np.ndarray,
        frame_shape: Tuple[int, int]
    ) -> Dict:
        """
        Analyze badminton play (shots, movement).
        
        Args:
            keypoints: Detected keypoints
            frame_shape: Shape of frame (height, width)
            
        Returns:
            Dictionary containing analysis results
        """
        height, width = frame_shape
        
        results = {
            'full_body_visible': False,
            'shot_detected': False,
            'shot_type': 'unknown',
            'wrist_velocity': 0,
            'feedback': [],
        }
        
        # Check full body visibility
        results['full_body_visible'] = check_full_body_visible(keypoints)
        
        if not results['full_body_visible']:
            results['feedback'].append("⚠️ Full body not detected")
            return results
        
        # Get wrist position and calculate velocity
        wrist_x, wrist_y, wrist_conf = get_keypoint_coords(keypoints, 'right_wrist', frame_shape)
        
        if wrist_conf > FEEDBACK_THRESHOLDS['confidence_threshold']:
            if self.previous_wrist_position is not None:
                # Calculate velocity (simple Euclidean distance between frames)
                velocity = calculate_distance(
                    (wrist_x, wrist_y),
                    self.previous_wrist_position
                )
                self.wrist_velocity = velocity
                results['wrist_velocity'] = velocity
                
                # Detect shot based on velocity threshold
                if velocity > self.swing_speed_threshold:
                    results['shot_detected'] = True
                    results['feedback'].append("🎯 Shot detected!")
                    
                    # Determine shot type based on wrist height
                    shoulder_x, shoulder_y, shoulder_conf = get_keypoint_coords(keypoints, 'right_shoulder', frame_shape)
                    if wrist_y < shoulder_y:
                        results['shot_type'] = 'overhead'
                        results['feedback'].append("📈 Overhead shot")
                    else:
                        results['shot_type'] = 'underhand'
                        results['feedback'].append("📉 Underhand shot")
            
            # Update previous position
            self.previous_wrist_position = (wrist_x, wrist_y)
        
        return results
    
    def update_state(
        self,
        analysis: Dict,
        frame_number: int = 0,
        fps: float = 30.0
    ) -> Tuple[bool, bool]:
        """
        Update badminton action state.
        
        Args:
            analysis: Analysis results from serve or play
            frame_number: Current frame number
            fps: Frames per second
            
        Returns:
            Tuple of (action_completed, is_correct)
        """
        action_completed = False
        is_correct = True
        
        if self.mode == "serve":
            # Serve state machine
            if analysis['racket_height_valid'] and self.current_state == BadmintonState.READY:
                self.current_state = BadmintonState.BACKSWING
                self.current_action_start_frame = frame_number
                self.logger.debug(f"Serve started at frame {frame_number}")
            
            elif self.current_state == BadmintonState.BACKSWING and not analysis['racket_height_valid']:
                # Racket moved up - contact phase
                self.current_state = BadmintonState.CONTACT
            
            elif self.current_state == BadmintonState.CONTACT:
                # Follow through detected
                self.current_state = BadmintonState.FOLLOW_THROUGH
                action_completed = True
                
                if analysis['ready_stance']:
                    self.count += 1
                    is_correct = True
                    self.logger.info(f"Good serve #{self.count}")
                else:
                    self.incorrect_count += 1
                    is_correct = False
                    self.logger.info(f"Incorrect serve #{self.incorrect_count}")
                
                # Reset to ready
                self.current_state = BadmintonState.READY
        
        elif self.mode == "play":
            # Play mode - detect shots
            if analysis['shot_detected']:
                action_completed = True
                self.count += 1
                self.logger.info(f"Shot #{self.count} detected: {analysis['shot_type']}")
        
        self.previous_state = self.current_state
        return action_completed, is_correct
    
    def process_frame(
        self,
        frame: np.ndarray,
        frame_number: int = 0,
        fps: float = 30.0
    ) -> Tuple[np.ndarray, Dict]:
        """
        Process a single frame for badminton detection.
        
        Args:
            frame: Input frame (BGR)
            frame_number: Current frame number
            fps: Frames per second
            
        Returns:
            Tuple of (annotated frame, analysis dict)
        """
        frame_copy = frame.copy()
        
        # Detect pose
        keypoints = self.detect_pose(frame)
        
        if keypoints is None:
            return frame_copy, {
                'error': 'Pose detection failed',
                'feedback': ["⚠️ Cannot detect person in frame"]
            }
        
        # Analyze based on mode
        if self.mode == "serve":
            analysis = self.analyze_serve(keypoints, frame.shape[:2])
        else:  # play mode
            analysis = self.analyze_play(keypoints, frame.shape[:2])
        
        # Update state
        action_completed, is_correct = self.update_state(analysis, frame_number, fps)
        
        # Draw skeleton
        frame_copy = draw_skeleton(frame_copy, keypoints)
        
        # Add text overlay
        stats = self.get_statistics()
        
        # Mode display
        mode_text = f"Mode: {self.mode.upper()}"
        put_text_with_background(frame_copy, mode_text, (10, 30), font_scale=0.8)
        
        # Counter display
        if self.mode == "serve":
            counter_text = f"Serves: {stats['count']} | Failed: {stats['incorrect_count']}"
        else:
            counter_text = f"Shots: {stats['count']}"
        put_text_with_background(frame_copy, counter_text, (10, 70), font_scale=0.8)
        
        # State display
        state_text = f"State: {self.current_state}"
        put_text_with_background(frame_copy, state_text, (10, 110), font_scale=0.7)
        
        # Velocity display (play mode)
        if self.mode == "play":
            velocity_text = f"Velocity: {int(self.wrist_velocity)}"
            put_text_with_background(frame_copy, velocity_text, (10, 150), font_scale=0.7)
        
        # Add analysis to return dict
        analysis['state'] = self.current_state
        analysis['count'] = stats['count']
        analysis['incorrect_count'] = stats['incorrect_count']
        analysis['form_feedback'] = analysis.get('feedback', [])
        
        return frame_copy, analysis
    
    def _generate_recommendations(self) -> list:
        """
        Generate recommendations based on performance.
        
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        if self.mode == "serve":
            if self.incorrect_count > self.count:
                recommendations.append("Focus on keeping racket below waist at serve start")
                recommendations.append("Maintain a stable ready stance")
            
            if self.count > 5:
                recommendations.append("Good serve consistency! Keep it up!")
        
        elif self.mode == "play":
            if self.count > 20:
                recommendations.append("Great shot count! High activity level!")
            
            recommendations.append("Try to vary your shot types (overhead and underhand)")
        
        return recommendations


class BadmintonServeDetector(BadmintonDetector):
    """Specialized detector for badminton serves."""
    
    def __init__(self, model_url: str):
        super().__init__(model_url, mode="serve")
        self.logger.info("BadmintonServeDetector initialized")


class BadmintonPlayDetector(BadmintonDetector):
    """Specialized detector for badminton real-time play."""
    
    def __init__(self, model_url: str):
        super().__init__(model_url, mode="play")
        self.logger.info("BadmintonPlayDetector initialized")

