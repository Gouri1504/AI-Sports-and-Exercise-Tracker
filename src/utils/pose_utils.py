"""
Pose detection and analysis utilities
"""

import numpy as np
import tensorflow as tf
import tensorflow_hub as hub
from typing import Tuple, Optional

from ..config.constants import KEYPOINT_DICT
from ..config.settings import FEEDBACK_THRESHOLDS
from .logger import LoggerMixin


class PoseDetector(LoggerMixin):
    """Handles pose detection using MoveNet model."""
    
    def __init__(self, model_url: str):
        """
        Initialize the pose detector.
        
        Args:
            model_url: TensorFlow Hub URL for MoveNet model
        """
        self.logger.info(f"Initializing PoseDetector with model: {model_url}")
        try:
            self.model = hub.load(model_url)
            self.movenet = self.model.signatures['serving_default']
            self.logger.info("PoseDetector initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to load model: {e}")
            raise
    
    def detect(self, frame: np.ndarray) -> Optional[np.ndarray]:
        """
        Detect pose keypoints in a frame.
        
        Args:
            frame: Input image as numpy array (RGB)
            
        Returns:
            Array of shape (17, 3) containing [y, x, confidence] for each keypoint,
            or None if detection fails
        """
        try:
            # Resize and prepare image
            img = tf.image.resize_with_pad(
                tf.expand_dims(frame, axis=0), 192, 192
            )
            img = tf.cast(img, dtype=tf.int32)
            
            # Run inference
            outputs = self.movenet(img)
            keypoints = outputs['output_0'].numpy()
            
            # Reshape to (17, 3)
            keypoints = keypoints.reshape((17, 3))
            
            return keypoints
        except Exception as e:
            self.logger.error(f"Error during pose detection: {e}")
            return None


def calculate_angle(
    point1: Tuple[float, float],
    point2: Tuple[float, float],
    point3: Tuple[float, float]
) -> float:
    """
    Calculate the angle between three points.
    
    Args:
        point1: First point (x, y)
        point2: Middle point (vertex) (x, y)
        point3: Third point (x, y)
        
    Returns:
        Angle in degrees
    """
    # Convert to numpy arrays
    p1 = np.array(point1)
    p2 = np.array(point2)
    p3 = np.array(point3)
    
    # Calculate vectors
    vector1 = p1 - p2
    vector2 = p3 - p2
    
    # Calculate angle using dot product
    cosine_angle = np.dot(vector1, vector2) / (
        np.linalg.norm(vector1) * np.linalg.norm(vector2) + 1e-6
    )
    
    # Clip to avoid numerical errors
    cosine_angle = np.clip(cosine_angle, -1.0, 1.0)
    angle = np.arccos(cosine_angle)
    
    return np.degrees(angle)


def calculate_distance(
    point1: Tuple[float, float],
    point2: Tuple[float, float]
) -> float:
    """
    Calculate Euclidean distance between two points.
    
    Args:
        point1: First point (x, y)
        point2: Second point (x, y)
        
    Returns:
        Distance between points
    """
    return np.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)


def get_keypoint_coords(
    keypoints: np.ndarray,
    keypoint_name: str,
    frame_shape: Tuple[int, int]
) -> Tuple[int, int, float]:
    """
    Get pixel coordinates and confidence for a keypoint.
    
    Args:
        keypoints: Array of shape (17, 3) with [y, x, confidence]
        keypoint_name: Name of the keypoint
        frame_shape: Shape of frame (height, width)
        
    Returns:
        Tuple of (x, y, confidence)
    """
    idx = KEYPOINT_DICT[keypoint_name]
    y, x, confidence = keypoints[idx]
    
    # Convert normalized coordinates to pixel coordinates
    height, width = frame_shape
    x_pixel = int(x * width)
    y_pixel = int(y * height)
    
    return x_pixel, y_pixel, confidence


def check_full_body_visible(keypoints: np.ndarray, threshold: float = 0.3) -> bool:
    """
    Check if the full body is visible in the frame.
    
    Args:
        keypoints: Array of shape (17, 3) with [y, x, confidence]
        threshold: Minimum confidence threshold
        
    Returns:
        True if all important keypoints are visible
    """
    important_keypoints = [
        'left_shoulder', 'right_shoulder',
        'left_elbow', 'right_elbow',
        'left_wrist', 'right_wrist',
        'left_hip', 'right_hip',
        'left_ankle', 'right_ankle'
    ]
    
    for keypoint_name in important_keypoints:
        idx = KEYPOINT_DICT[keypoint_name]
        confidence = keypoints[idx][2]
        if confidence < threshold:
            return False
    
    return True


def get_average_keypoint(
    keypoints: np.ndarray,
    keypoint_names: list,
    frame_shape: Tuple[int, int]
) -> Tuple[int, int, float]:
    """
    Get average position of multiple keypoints.
    
    Args:
        keypoints: Array of shape (17, 3)
        keypoint_names: List of keypoint names to average
        frame_shape: Shape of frame (height, width)
        
    Returns:
        Average (x, y, confidence)
    """
    coords = []
    confidences = []
    
    for name in keypoint_names:
        x, y, conf = get_keypoint_coords(keypoints, name, frame_shape)
        coords.append((x, y))
        confidences.append(conf)
    
    avg_x = int(np.mean([c[0] for c in coords]))
    avg_y = int(np.mean([c[1] for c in coords]))
    avg_conf = np.mean(confidences)
    
    return avg_x, avg_y, avg_conf

