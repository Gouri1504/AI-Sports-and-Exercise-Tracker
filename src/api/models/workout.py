"""Workout models."""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime

from ..core.database import Base


class Workout(Base):
    """Workout type definition (push-ups, badminton, etc.)."""
    
    __tablename__ = "workouts"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)  # pushup, badminton, etc.
    display_name = Column(String, nullable=False)  # Push-ups, Badminton
    description = Column(String, nullable=True)
    
    # Relationships
    sessions = relationship("WorkoutSession", back_populates="workout")
    
    def __repr__(self):
        return f"<Workout {self.name}>"


class WorkoutSession(Base):
    """A workout session (one video/live session)."""
    
    __tablename__ = "workout_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign keys
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    workout_id = Column(Integer, ForeignKey("workouts.id"), nullable=False)
    video_id = Column(Integer, ForeignKey("videos.id"), nullable=True)
    
    # Session info
    session_type = Column(String, default="video")  # video, live, webcam
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime, nullable=True)
    duration_seconds = Column(Float, nullable=True)
    
    # Results
    total_reps = Column(Integer, default=0)
    correct_reps = Column(Integer, default=0)
    incorrect_reps = Column(Integer, default=0)
    form_accuracy = Column(Float, nullable=True)
    
    # Status
    status = Column(String, default="pending")  # pending, processing, completed, failed
    task_id = Column(String, nullable=True)  # Celery task ID
    
    # Analysis data (JSON)
    analysis_data = Column(JSON, nullable=True)
    feedback = Column(JSON, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="workouts")
    workout = relationship("Workout", back_populates="sessions")
    video = relationship("Video", back_populates="sessions")
    reps = relationship("Rep", back_populates="session", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<WorkoutSession {self.id} - {self.workout.name if self.workout else 'Unknown'}>"


class Rep(Base):
    """Individual rep within a workout session."""
    
    __tablename__ = "reps"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign key
    session_id = Column(Integer, ForeignKey("workout_sessions.id"), nullable=False)
    
    # Rep info
    rep_number = Column(Integer, nullable=False)
    status = Column(String, default="correct")  # correct, incorrect, incomplete
    
    # Timing
    start_frame = Column(Integer, nullable=True)
    end_frame = Column(Integer, nullable=True)
    start_time = Column(Float, nullable=True)
    end_time = Column(Float, nullable=True)
    duration = Column(Float, nullable=True)
    
    # Metrics
    angles = Column(JSON, nullable=True)  # {min, max, average}
    feedback = Column(JSON, nullable=True)  # List of feedback messages
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    session = relationship("WorkoutSession", back_populates="reps")
    
    def __repr__(self):
        return f"<Rep {self.rep_number} - {self.status}>"

