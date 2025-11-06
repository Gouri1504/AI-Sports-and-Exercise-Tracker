"""Video model."""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, BigInteger
from sqlalchemy.orm import relationship
from datetime import datetime

from ..core.database import Base


class Video(Base):
    """Uploaded video file."""
    
    __tablename__ = "videos"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign key
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # File info
    filename = Column(String, nullable=False)
    original_filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_size = Column(BigInteger, nullable=False)  # bytes
    mime_type = Column(String, nullable=False)
    
    # Video metadata
    duration = Column(Integer, nullable=True)  # seconds
    fps = Column(Integer, nullable=True)
    width = Column(Integer, nullable=True)
    height = Column(Integer, nullable=True)
    total_frames = Column(Integer, nullable=True)
    
    # Processing status
    is_processed = Column(Boolean, default=False)
    processing_status = Column(String, default="uploaded")  # uploaded, queued, processing, completed, failed
    
    # Timestamps
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="videos")
    sessions = relationship("WorkoutSession", back_populates="video")
    
    def __repr__(self):
        return f"<Video {self.filename}>"

