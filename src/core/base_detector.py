"""
Base Detector Class
Abstract base class for all exercise detectors
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Tuple
import numpy as np

from ..utils.logger import LoggerMixin
from ..utils.json_manager import JSONManager


class BaseDetector(ABC, LoggerMixin):
    """
    Abstract base class for exercise detection.
    All exercise detectors should inherit from this class.
    """
    
    def __init__(self, model_url: str):
        """
        Initialize base detector.
        
        Args:
            model_url: URL for the pose detection model
        """
        self.model_url = model_url
        self.count = 0
        self.incorrect_count = 0
        self.json_manager = JSONManager()
        self.logger.info(f"{self.__class__.__name__} initialized")
    
    @abstractmethod
    def process_frame(
        self,
        frame: np.ndarray,
        frame_number: int = 0,
        fps: float = 30.0
    ) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        Process a single frame.
        
        Args:
            frame: Input frame
            frame_number: Current frame number
            fps: Frames per second
            
        Returns:
            Tuple of (annotated frame, analysis dict)
        """
        pass
    
    @abstractmethod
    def reset_counter(self) -> None:
        """Reset counters and state."""
        pass
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get current statistics.
        
        Returns:
            Dictionary with statistics
        """
        return {
            'count': self.count,
            'incorrect_count': self.incorrect_count,
            'total': self.count + self.incorrect_count,
        }
    
    def get_detailed_report(self) -> Dict[str, Any]:
        """
        Get detailed JSON report.
        
        Returns:
            Complete workout analysis
        """
        stats = self.get_statistics()
        total = stats['total']
        accuracy = (stats['count'] / total * 100) if total > 0 else 0
        
        report = {
            'summary': {
                'correct_reps': stats['count'],
                'incorrect_reps': stats['incorrect_count'],
                'total_attempts': total,
                'form_accuracy': round(accuracy, 1),
            },
            'reps': getattr(self, 'rep_data', []),
            'recommendations': self._generate_recommendations(),
        }
        
        return report
    
    def _generate_recommendations(self) -> list:
        """
        Generate recommendations based on performance.
        Override in subclasses for specific recommendations.
        
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        if self.incorrect_count > self.count:
            recommendations.append("Focus on maintaining proper form throughout each rep")
        
        if self.incorrect_count == 0 and self.count > 0:
            recommendations.append("Great form! Keep it up!")
        
        return recommendations

