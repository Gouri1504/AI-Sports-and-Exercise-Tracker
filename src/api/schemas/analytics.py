"""Analytics schemas."""

from pydantic import BaseModel
from typing import List, Dict, Any
from datetime import datetime


class AnalyticsResponse(BaseModel):
    """Schema for analytics response."""
    user_id: int
    total_sessions: int
    total_workouts: int
    total_reps: int
    correct_reps: int
    incorrect_reps: int
    average_accuracy: float
    favorite_workout: str
    recent_sessions: List[Dict[str, Any]]
    progress_chart: Dict[str, Any]


class SessionAnalytics(BaseModel):
    """Schema for individual session analytics."""
    session_id: int
    workout_type: str
    date: datetime
    duration: float
    reps: int
    accuracy: float
    feedback: List[str]

