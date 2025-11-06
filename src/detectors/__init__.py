"""Exercise detector modules"""
from .pushup_detector import PushUpDetector
from .badminton_detector import (
    BadmintonDetector,
    BadmintonServeDetector,
    BadmintonPlayDetector
)

__all__ = [
    'PushUpDetector',
    'BadmintonDetector',
    'BadmintonServeDetector',
    'BadmintonPlayDetector',
]

