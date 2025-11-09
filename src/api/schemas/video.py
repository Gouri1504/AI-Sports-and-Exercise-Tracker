"""Video schemas."""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class VideoUpload(BaseModel):
    """Schema for video upload metadata."""
    workout_type: str = Field(..., description="Type of workout (pushup, badminton, etc.)")
    description: Optional[str] = None


class VideoResponse(BaseModel):
    """Schema for video response."""
    id: int
    filename: str
    original_filename: str
    file_size: int
    mime_type: str
    duration: Optional[int]
    fps: Optional[int]
    width: Optional[int]
    height: Optional[int]
    total_frames: Optional[int]
    is_processed: bool
    processing_status: str
    uploaded_at: datetime
    processed_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class VideoProcessRequest(BaseModel):
    """Schema for video processing request."""
    workout_type: str = Field(..., description="Type of workout (pushups, badminton, etc.)")
    options: Optional[dict] = Field(default=None, description="Additional processing options")

