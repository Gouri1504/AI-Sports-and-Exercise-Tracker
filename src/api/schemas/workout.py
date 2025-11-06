"""Workout schemas."""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class WorkoutBase(BaseModel):
    """Base workout schema."""
    name: str
    display_name: str
    description: Optional[str] = None


class WorkoutCreate(WorkoutBase):
    """Schema for creating a workout."""
    pass


class WorkoutResponse(WorkoutBase):
    """Schema for workout response."""
    id: int
    
    class Config:
        from_attributes = True


class RepResponse(BaseModel):
    """Schema for rep response."""
    id: int
    rep_number: int
    status: str
    start_frame: Optional[int]
    end_frame: Optional[int]
    start_time: Optional[float]
    end_time: Optional[float]
    duration: Optional[float]
    angles: Optional[Dict[str, Any]]
    feedback: Optional[List[str]]
    
    class Config:
        from_attributes = True


class WorkoutSessionCreate(BaseModel):
    """Schema for creating a workout session."""
    workout_id: int
    video_id: Optional[int] = None
    session_type: str = Field("video", pattern="^(video|live|webcam)$")


class WorkoutSessionResponse(BaseModel):
    """Schema for workout session response."""
    id: int
    workout_id: int
    video_id: Optional[int]
    session_type: str
    start_time: datetime
    end_time: Optional[datetime]
    duration_seconds: Optional[float]
    total_reps: int
    correct_reps: int
    incorrect_reps: int
    form_accuracy: Optional[float]
    status: str
    task_id: Optional[str]
    analysis_data: Optional[Dict[str, Any]]
    feedback: Optional[List[str]]
    created_at: datetime
    reps: Optional[List[RepResponse]] = []
    
    class Config:
        from_attributes = True


class WorkoutSessionUpdate(BaseModel):
    """Schema for updating a workout session."""
    status: Optional[str] = None
    total_reps: Optional[int] = None
    correct_reps: Optional[int] = None
    incorrect_reps: Optional[int] = None
    form_accuracy: Optional[float] = None
    analysis_data: Optional[Dict[str, Any]] = None
    feedback: Optional[List[str]] = None

