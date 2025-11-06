"""
Visualization utilities for pose and feedback display
"""

import cv2
import numpy as np
from typing import Tuple

from ..config.constants import KEYPOINT_DICT, POSE_CONNECTIONS, COLORS
from ..config.settings import VISUALIZATION


def draw_skeleton(
    frame: np.ndarray,
    keypoints: np.ndarray,
    confidence_threshold: float = 0.3
) -> np.ndarray:
    """
    Draw skeleton on the frame.
    
    Args:
        frame: Input frame
        keypoints: Array of shape (17, 3) with [y, x, confidence]
        confidence_threshold: Minimum confidence to draw
        
    Returns:
        Frame with skeleton drawn
    """
    height, width = frame.shape[:2]
    frame_copy = frame.copy()
    
    # Draw connections
    for connection in POSE_CONNECTIONS:
        start_name, end_name = connection
        start_idx = KEYPOINT_DICT[start_name]
        end_idx = KEYPOINT_DICT[end_name]
        
        start_conf = keypoints[start_idx][2]
        end_conf = keypoints[end_idx][2]
        
        if start_conf > confidence_threshold and end_conf > confidence_threshold:
            start_y, start_x = keypoints[start_idx][:2]
            end_y, end_x = keypoints[end_idx][:2]
            
            start_point = (int(start_x * width), int(start_y * height))
            end_point = (int(end_x * width), int(end_y * height))
            
            cv2.line(
                frame_copy, start_point, end_point,
                COLORS['skeleton'], VISUALIZATION['line_thickness']
            )
    
    # Draw keypoints
    for i, (y, x, conf) in enumerate(keypoints):
        if conf > confidence_threshold:
            point = (int(x * width), int(y * height))
            cv2.circle(
                frame_copy, point,
                VISUALIZATION['circle_radius'],
                COLORS['keypoint'], -1
            )
    
    return frame_copy


def draw_angle_on_frame(
    frame: np.ndarray,
    point1: Tuple[int, int],
    point2: Tuple[int, int],
    point3: Tuple[int, int],
    angle: float,
    color: Tuple[int, int, int] = None
) -> None:
    """
    Draw angle visualization on frame.
    
    Args:
        frame: Input frame
        point1: First point
        point2: Vertex point
        point3: Third point
        angle: Angle value in degrees
        color: Color for visualization
    """
    if color is None:
        color = COLORS['text']
    
    # Draw angle arc
    cv2.circle(frame, point2, 30, color, 2)
    
    # Draw angle text
    text = f"{int(angle)}°"
    text_pos = (point2[0] + 10, point2[1] - 10)
    
    cv2.putText(
        frame, text, text_pos,
        cv2.FONT_HERSHEY_SIMPLEX,
        VISUALIZATION['font_scale'],
        color,
        VISUALIZATION['font_thickness']
    )


def put_text_with_background(
    frame: np.ndarray,
    text: str,
    position: Tuple[int, int],
    font_scale: float = 0.7,
    color: Tuple[int, int, int] = None,
    bg_color: Tuple[int, int, int] = None,
    thickness: int = 2
) -> None:
    """
    Draw text with background rectangle on frame.
    
    Args:
        frame: Input frame
        text: Text to draw
        position: Position (x, y)
        font_scale: Font scale
        color: Text color
        bg_color: Background color
        thickness: Text thickness
    """
    if color is None:
        color = COLORS['text']
    if bg_color is None:
        bg_color = COLORS['text_bg']
    
    font = cv2.FONT_HERSHEY_SIMPLEX
    
    # Get text size
    (text_width, text_height), baseline = cv2.getTextSize(
        text, font, font_scale, thickness
    )
    
    # Draw background rectangle
    x, y = position
    cv2.rectangle(
        frame,
        (x, y - text_height - 10),
        (x + text_width + 10, y + baseline),
        bg_color,
        -1
    )
    
    # Draw text
    cv2.putText(
        frame, text, (x + 5, y - 5),
        font, font_scale, color, thickness
    )

