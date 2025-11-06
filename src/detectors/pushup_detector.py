"""
Push-up Detection and Analysis Module.
Contains the main logic for detecting push-ups and providing real-time feedback.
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
from ..config.constants import PushUpState, FEEDBACK_MESSAGES, COLORS
from ..config.settings import PUSHUP_THRESHOLDS, FEEDBACK_THRESHOLDS


class PushUpDetector(BaseDetector):
    """Main class for push-up detection and analysis."""
    
    def __init__(self, model_url: str):
        """
        Initialize the push-up detector.
        
        Args:
            model_url: TensorFlow Hub URL for MoveNet model
        """
        super().__init__(model_url)
        self.pose_detector = PoseDetector(model_url)
        self.reset_counter()
        self.logger.info("PushUpDetector initialized with logging")
        
        # Thresholds
        self.down_angle = PUSHUP_THRESHOLDS['down_angle']
        self.up_angle = PUSHUP_THRESHOLDS['up_angle']
        self.angle_tolerance = PUSHUP_THRESHOLDS['angle_tolerance']
        
        # State tracking
        self.current_state = PushUpState.UP
        self.previous_state = PushUpState.UP
        self.was_down = False  # Track if we've been in DOWN state
        self.reached_good_depth = False  # Track if good depth was achieved
        self.down_count = 0  # Count how many times we go down without coming up
    
    def reset_counter(self):
        """Reset push-up counter and related metrics."""
        self.count = 0
        self.incorrect_count = 0
        self.feedback_list = []
        self.current_state = PushUpState.UP
        self.previous_state = PushUpState.UP
        self.was_down = False
        self.rep_data = []  # Store detailed data for each rep
        self.current_rep_start_frame = None
        self.current_rep_angles = []
        self.current_rep_feedback = []
    
    def detect_pose(self, frame: np.ndarray) -> Optional[np.ndarray]:
        """
        Detect pose in frame.
        
        Args:
            frame: Input frame (BGR format)
            
        Returns:
            Keypoints array or None
        """
        # Convert BGR to RGB for model
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        keypoints = self.pose_detector.detect(frame_rgb)
        return keypoints
    
    def analyze_push_up(
        self,
        keypoints: np.ndarray,
        frame_shape: Tuple[int, int]
    ) -> Dict:
        """
        Analyze push-up form and provide feedback.
        
        Args:
            keypoints: Detected keypoints
            frame_shape: Shape of frame (height, width)
            
        Returns:
            Dictionary containing analysis results
        """
        height, width = frame_shape
        
        # Initialize results
        results = {
            'full_body_visible': False,
            'elbow_angle_left': 0,
            'elbow_angle_right': 0,
            'avg_elbow_angle': 0,
            'body_straight': False,
            'feet_position_good': False,
            'form_feedback': [],
            'state': self.current_state,
            'keypoint_coords': {}
        }
        
        # Check if full body is visible
        full_body_visible = check_full_body_visible(
            keypoints, FEEDBACK_THRESHOLDS['confidence_threshold']
        )
        results['full_body_visible'] = full_body_visible
        
        if not full_body_visible:
            results['form_feedback'].append(FEEDBACK_MESSAGES['low_confidence'])
            return results
        
        # Get keypoint coordinates
        coords = {}
        keypoint_names = [
            'left_shoulder', 'right_shoulder',
            'left_elbow', 'right_elbow',
            'left_wrist', 'right_wrist',
            'left_hip', 'right_hip',
            'left_knee', 'right_knee',
            'left_ankle', 'right_ankle'
        ]
        
        for name in keypoint_names:
            x, y, conf = get_keypoint_coords(keypoints, name, (height, width))
            coords[name] = (x, y, conf)
        
        results['keypoint_coords'] = coords
        
        # Calculate elbow angles (shoulder-elbow-wrist)
        left_elbow_angle = calculate_angle(
            coords['left_shoulder'][:2],
            coords['left_elbow'][:2],
            coords['left_wrist'][:2]
        )
        
        right_elbow_angle = calculate_angle(
            coords['right_shoulder'][:2],
            coords['right_elbow'][:2],
            coords['right_wrist'][:2]
        )
        
        avg_elbow_angle = (left_elbow_angle + right_elbow_angle) / 2
        
        results['elbow_angle_left'] = left_elbow_angle
        results['elbow_angle_right'] = right_elbow_angle
        results['avg_elbow_angle'] = avg_elbow_angle
        
        # Check body alignment (shoulder-hip-ankle should be straight)
        left_body_angle = calculate_angle(
            coords['left_shoulder'][:2],
            coords['left_hip'][:2],
            coords['left_ankle'][:2]
        )
        
        right_body_angle = calculate_angle(
            coords['right_shoulder'][:2],
            coords['right_hip'][:2],
            coords['right_ankle'][:2]
        )
        
        avg_body_angle = (left_body_angle + right_body_angle) / 2
        body_straight = abs(180 - avg_body_angle) < FEEDBACK_THRESHOLDS['body_straight_threshold']
        results['body_straight'] = body_straight
        
        # Check feet position (should be close together)
        feet_distance = calculate_distance(
            coords['left_ankle'][:2],
            coords['right_ankle'][:2]
        )
        
        shoulder_distance = calculate_distance(
            coords['left_shoulder'][:2],
            coords['right_shoulder'][:2]
        )
        
        feet_ratio = feet_distance / (shoulder_distance + 1e-6)
        feet_position_good = feet_ratio < FEEDBACK_THRESHOLDS['feet_distance_ratio']
        results['feet_position_good'] = feet_position_good
        
        # Generate feedback
        feedback = []
        
        if not body_straight:
            feedback.append(FEEDBACK_MESSAGES['body_not_straight'])
        else:
            feedback.append(FEEDBACK_MESSAGES['body_straight'])
        
        if not feet_position_good:
            feedback.append(FEEDBACK_MESSAGES['feet_too_wide'])
        else:
            feedback.append(FEEDBACK_MESSAGES['feet_good'])
        
        # Check depth feedback
        if self.current_state == PushUpState.DOWN:
            if avg_elbow_angle <= FEEDBACK_THRESHOLDS['depth_threshold']:
                feedback.append(FEEDBACK_MESSAGES['elbow_angle_good'])
            else:
                feedback.append(FEEDBACK_MESSAGES['elbow_angle_insufficient'])
        
        results['form_feedback'] = feedback
        
        return results
    
    def update_state(self, avg_elbow_angle: float, good_depth: bool, frame_number: int = 0, fps: float = 30.0) -> tuple:
        """
        Update push-up state and count.
        
        Args:
            avg_elbow_angle: Average elbow angle
            good_depth: Whether good depth was achieved in DOWN position
            frame_number: Current frame number for tracking
            fps: Frames per second for time calculation
            
        Returns:
            Tuple of (rep_completed, is_correct)
        """
        rep_completed = False
        is_correct = True
        
        # Determine current state based on elbow angle
        new_state = None
        if avg_elbow_angle < (self.down_angle + self.angle_tolerance):
            new_state = PushUpState.DOWN
        elif avg_elbow_angle > (self.up_angle - self.angle_tolerance):
            new_state = PushUpState.UP
        else:
            new_state = PushUpState.TRANSITION
        
        # CORNER CASE: Detect incomplete rep (DOWN -> TRANSITION -> DOWN without going UP)
        # Track if user goes back to DOWN after starting to go up but not completing
        if new_state == PushUpState.DOWN and self.previous_state != PushUpState.DOWN and self.was_down:
            # User went DOWN -> something else -> DOWN again without completing rep
            # This means they started coming up but went back down without reaching UP state
            if self.current_rep_start_frame is not None and (frame_number - self.current_rep_start_frame) > fps * 0.5:  # At least 0.5 seconds
                # This is likely an incomplete/failed rep
                self.incorrect_count += 1
                rep_completed = True
                is_correct = False
                
                # Save rep data for JSON export
                self._save_rep_data(frame_number, fps, False, "Incomplete rep - returned to DOWN without reaching UP")
                
                # Reset for next attempt
                self.was_down = False
                self.reached_good_depth = False
                self.current_rep_start_frame = frame_number  # Start new rep tracking
        
        # Update state
        self.current_state = new_state
        
        # Track when rep starts (first time going down)
        if self.current_state == PushUpState.DOWN and not self.was_down:
            self.current_rep_start_frame = frame_number
            self.current_rep_angles = []
            self.current_rep_feedback = []
        
        # Mark that we've been in DOWN state
        if self.current_state == PushUpState.DOWN:
            self.was_down = True
            # Check if we achieved good depth
            if good_depth:
                self.reached_good_depth = True
        
        # Count rep when returning to UP after having been DOWN
        # This handles DOWN -> UP and DOWN -> TRANSITION -> UP
        if self.current_state == PushUpState.UP and self.was_down and not rep_completed:
            if self.reached_good_depth:
                self.count += 1
                is_correct = True
                self._save_rep_data(frame_number, fps, True, "Good form and depth achieved")
            else:
                self.incorrect_count += 1
                is_correct = False
                self._save_rep_data(frame_number, fps, False, "Insufficient depth - did not reach 90° angle")
            
            rep_completed = True
            self.was_down = False  # Reset the flag
            self.reached_good_depth = False  # Reset depth tracking for next rep
        
        self.previous_state = self.current_state
        
        return rep_completed, is_correct
    
    def process_frame(self, frame: np.ndarray, frame_number: int = 0, fps: float = 30.0) -> Tuple[np.ndarray, Dict]:
        """
        Process a single frame for push-up detection.
        
        Args:
            frame: Input frame (BGR format)
            
        Returns:
            Tuple of (annotated frame, results dictionary)
        """
        height, width = frame.shape[:2]
        
        # Detect pose
        keypoints = self.detect_pose(frame)
        
        if keypoints is None:
            # Return original frame with error message
            put_text_with_background(
                frame, "Pose detection failed", (10, 30),
                color=COLORS['error']
            )
            return frame, {}
        
        # Analyze push-up form
        analysis = self.analyze_push_up(keypoints, (height, width))
        
        # Draw skeleton
        frame = draw_skeleton(frame, keypoints)
        
        # Check if good depth is achieved (elbow angle <= 90° threshold)
        good_depth = False
        if analysis['full_body_visible']:
            # Good depth means elbow angle is at or below the target
            avg_angle = analysis.get('avg_elbow_angle', 180)
            good_depth = avg_angle <= (self.down_angle + self.angle_tolerance)
        
        # Track angles and feedback for JSON export
        if analysis['full_body_visible'] and self.current_rep_start_frame is not None:
            self.current_rep_angles.append(analysis.get('avg_elbow_angle', 0))
            if not analysis.get('body_straight', True):
                self.current_rep_feedback.append('body_not_straight')
            if not analysis.get('feet_position_good', True):
                self.current_rep_feedback.append('feet_too_wide')
        
        # Update state and count with frame tracking
        if analysis['full_body_visible']:
            rep_completed, is_correct = self.update_state(analysis['avg_elbow_angle'], good_depth, frame_number, fps)
            analysis['rep_completed'] = rep_completed
            analysis['is_correct'] = is_correct
        else:
            analysis['rep_completed'] = False
            analysis['is_correct'] = True
        
        # Visualize angles on elbows
        if analysis['full_body_visible']:
            coords = analysis['keypoint_coords']
            
            # Draw left elbow angle
            draw_angle_on_frame(
                frame,
                coords['left_shoulder'][:2],
                coords['left_elbow'][:2],
                coords['left_wrist'][:2],
                analysis['elbow_angle_left'],
                COLORS['warning']
            )
            
            # Draw right elbow angle
            draw_angle_on_frame(
                frame,
                coords['right_shoulder'][:2],
                coords['right_elbow'][:2],
                coords['right_wrist'][:2],
                analysis['elbow_angle_right'],
                COLORS['warning']
            )
        
        # Display push-up counts
        correct_text = f"Correct: {self.count}"
        put_text_with_background(
            frame, correct_text, (10, 40),
            font_scale=1.0, thickness=2,
            color=COLORS['success']
        )
        
        incorrect_text = f"Incorrect: {self.incorrect_count}"
        put_text_with_background(
            frame, incorrect_text, (10, 80),
            font_scale=1.0, thickness=2,
            color=COLORS['error']
        )
        
        total_text = f"Total: {self.count + self.incorrect_count}"
        put_text_with_background(
            frame, total_text, (10, 120),
            font_scale=0.8, thickness=2,
            color=COLORS['text']
        )
        
        # Display state
        state_text = f"State: {self.current_state}"
        state_color = COLORS['success'] if self.current_state == PushUpState.DOWN else COLORS['text']
        put_text_with_background(
            frame, state_text, (10, 160),
            font_scale=0.8, color=state_color
        )
        
        # Display feedback
        if analysis['full_body_visible']:
            y_offset = 210
            for i, feedback in enumerate(analysis['form_feedback']):
                color = COLORS['success'] if '✅' in feedback else COLORS['warning']
                put_text_with_background(
                    frame, feedback, (10, y_offset + i * 40),
                    font_scale=0.6, color=color
                )
        
        # Show notification for completed rep
        if analysis.get('rep_completed', False):
            rep_type = "CORRECT! ✅" if analysis.get('is_correct', True) else "INCORRECT! ❌"
            notification_color = COLORS['success'] if analysis.get('is_correct', True) else COLORS['error']
            # Display in top-right corner
            put_text_with_background(
                frame, rep_type, (width - 250, 40),
                font_scale=1.0, thickness=3,
                color=notification_color
            )
        
        # Add analysis to results
        analysis['count'] = self.count
        
        return frame, analysis
    
    def _save_rep_data(self, end_frame: int, fps: float, is_correct: bool, reason: str):
        """
        Save detailed data for a completed rep.
        
        Args:
            end_frame: Frame number when rep completed
            fps: Frames per second
            is_correct: Whether rep was correct
            reason: Reason for correct/incorrect classification
        """
        if self.current_rep_start_frame is None:
            return
        
        duration = (end_frame - self.current_rep_start_frame) / fps
        
        rep_info = {
            'rep_number': self.count + self.incorrect_count,
            'status': 'correct' if is_correct else 'incorrect',
            'reason': reason,
            'start_frame': self.current_rep_start_frame,
            'end_frame': end_frame,
            'start_time': round(self.current_rep_start_frame / fps, 2),
            'end_time': round(end_frame / fps, 2),
            'duration': round(duration, 2),
            'angles': {
                'min': round(min(self.current_rep_angles), 1) if self.current_rep_angles else 0,
                'max': round(max(self.current_rep_angles), 1) if self.current_rep_angles else 0,
                'avg': round(sum(self.current_rep_angles) / len(self.current_rep_angles), 1) if self.current_rep_angles else 0,
            },
            'feedback': list(set(self.current_rep_feedback)),  # Unique feedback items
        }
        
        self.rep_data.append(rep_info)
        
        # Reset for next rep
        self.current_rep_start_frame = None
        self.current_rep_angles = []
        self.current_rep_feedback = []
    
    def get_statistics(self) -> Dict:
        """
        Get current statistics.
        
        Returns:
            Dictionary containing statistics
        """
        return {
            'count': self.count,
            'incorrect_count': self.incorrect_count,
            'total': self.count + self.incorrect_count,
            'state': self.current_state,
        }
    
    def get_detailed_report(self) -> Dict:
        """
        Get detailed report with all rep data for JSON export.
        
        Returns:
            Dictionary containing complete workout analysis
        """
        total_reps = self.count + self.incorrect_count
        accuracy = (self.count / total_reps * 100) if total_reps > 0 else 0
        
        return {
            'summary': {
                'correct_reps': self.count,
                'incorrect_reps': self.incorrect_count,
                'total_attempts': total_reps,
                'form_accuracy': round(accuracy, 1),
            },
            'reps': self.rep_data,
            'recommendations': self._generate_recommendations(),
        }
    
    def _generate_recommendations(self) -> List[str]:
        """
        Generate improvement recommendations based on rep data.
        
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        if self.incorrect_count > self.count:
            recommendations.append("Focus on achieving proper depth - elbows should reach 90° at the bottom")
        
        if self.incorrect_count > 0:
            recommendations.append("Maintain controlled movement throughout the entire range of motion")
        
        # Analyze feedback patterns
        all_feedback = []
        for rep in self.rep_data:
            all_feedback.extend(rep.get('feedback', []))
        
        feedback_counts = {}
        for feedback in all_feedback:
            feedback_counts[feedback] = feedback_counts.get(feedback, 0) + 1
        
        # Most common issues
        if 'body_not_straight' in feedback_counts and feedback_counts['body_not_straight'] > len(self.rep_data) * 0.3:
            recommendations.append("Keep your body in a straight line from head to heels")
        
        if 'feet_too_wide' in feedback_counts and feedback_counts['feet_too_wide'] > len(self.rep_data) * 0.3:
            recommendations.append("Bring your feet closer together for better form")
        
        if not recommendations:
            recommendations.append("Great form! Keep maintaining proper technique")
        
        return recommendations

