"""
Synchronous Video Processing Endpoint
Designed for Cloud Run deployment (no Celery required).
"""

import cv2
import logging
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Dict, Any
import asyncio
from datetime import datetime

from ..core.database import get_db
from ..core.security import get_current_user
from ..models.video import Video
from ..models.workout import WorkoutSession, Rep, Workout
from ..schemas.video import VideoProcessRequest
from ...detectors.pushup_detector import PushUpDetector
from ...detectors.badminton_detector import BadmintonPlayDetector, BadmintonServeDetector
from ...config.settings import MODEL_CONFIG


router = APIRouter()
logger = logging.getLogger(__name__)


async def process_video_sync(
    video_id: int,
    workout_type: str,
    user_id: int,
    options: Dict[str, Any],
    db: AsyncSession
):
    """
    Process video synchronously (for Cloud Run).
    
    This runs in the same process/thread as the web server, suitable for
    Cloud Run where long-running background workers aren't supported.
    """
    
    try:
        logger.info(f"Starting sync video processing: video_id={video_id}, workout_type={workout_type}")
        
        # Get video
        result = await db.execute(
            select(Video).where(Video.id == video_id)
        )
        video = result.scalar_one_or_none()
        
        if not video:
            raise ValueError(f"Video {video_id} not found")
        
        # Update video status
        video.processing_status = "processing"
        await db.commit()
        
        # Initialize detector (runs in same thread/process)
        model_url = MODEL_CONFIG['url']
        if workout_type == "pushup":
            detector = PushUpDetector(model_url=model_url)
        elif workout_type == "badminton_play":
            detector = BadmintonPlayDetector(model_url=model_url)
        elif workout_type == "badminton_serve":
            detector = BadmintonServeDetector(model_url=model_url)
        else:
            raise ValueError(f"Unknown workout_type: {workout_type}")
        
        logger.info(f"Detector initialized: {workout_type}")
        
        # Open video file
        cap = cv2.VideoCapture(video.file_path)
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {video.file_path}")
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        logger.info(f"Video opened: {total_frames} frames @ {fps} FPS")
        
        # Create workout session
        result = await db.execute(
            select(Workout).where(Workout.name == workout_type)
        )
        workout = result.scalar_one_or_none()
        
        if not workout:
            # Create workout type if doesn't exist
            workout = Workout(
                name=workout_type,
                display_name=workout_type.title().replace("_", " ")
            )
            db.add(workout)
            await db.commit()
            await db.refresh(workout)
        
        session = WorkoutSession(
            user_id=user_id,
            workout_id=workout.id,
            video_id=video_id,
            session_type="video",
            status="processing"
        )
        db.add(session)
        await db.commit()
        await db.refresh(session)
        
        logger.info(f"Session created: {session.id}")
        
        # Process video frames
        frame_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # Process frame
            detector.process_frame(
                frame,
                frame_number=frame_count,
                fps=fps
            )
            
            # Log progress every 50 frames
            if frame_count % 50 == 0:
                logger.info(f"Processed {frame_count}/{total_frames} frames")
        
        cap.release()
        
        logger.info(f"Video processing complete: {frame_count} frames processed")
        
        # Get final statistics
        stats = detector.get_statistics()
        detailed_report = detector.get_detailed_report()
        
        # Update session with results
        session.end_time = datetime.utcnow()
        session.duration_seconds = frame_count / fps if fps > 0 else None
        session.total_reps = stats.get('total', 0)
        session.correct_reps = stats.get('correct_count', 0)
        session.incorrect_reps = stats.get('incorrect_count', 0)
        session.form_accuracy = stats.get('accuracy', 0.0)
        session.status = "completed"
        session.analysis_data = detailed_report
        
        # Save individual reps
        if 'reps' in detailed_report:
            for rep_data in detailed_report['reps']:
                rep = Rep(
                    session_id=session.id,
                    rep_number=rep_data.get('rep_number'),
                    status=rep_data.get('status'),
                    start_frame=rep_data.get('start_frame'),
                    end_frame=rep_data.get('end_frame'),
                    start_time=rep_data.get('start_time'),
                    end_time=rep_data.get('end_time'),
                    duration=rep_data.get('duration'),
                    angles=rep_data.get('angles'),
                    feedback=rep_data.get('feedback')
                )
                db.add(rep)
        
        # Update video
        video.is_processed = True
        video.processing_status = "completed"
        video.processed_at = datetime.utcnow()
        
        await db.commit()
        
        logger.info(f"Results saved: session_id={session.id}, reps={session.total_reps}")
        
        return {
            'video_id': video_id,
            'session_id': session.id,
            'status': 'completed',
            'total_reps': session.total_reps,
            'correct_reps': session.correct_reps,
            'incorrect_reps': session.incorrect_reps,
            'form_accuracy': session.form_accuracy,
            'duration': session.duration_seconds
        }
    
    except Exception as e:
        logger.error(f"Error processing video {video_id}: {str(e)}", exc_info=True)
        
        # Update video and session status to failed
        try:
            result = await db.execute(
                select(Video).where(Video.id == video_id)
            )
            video = result.scalar_one_or_none()
            
            if video:
                video.processing_status = "failed"
                await db.commit()
            
            result = await db.execute(
                select(WorkoutSession).where(
                    WorkoutSession.video_id == video_id,
                    WorkoutSession.status == "processing"
                ).order_by(WorkoutSession.created_at.desc())
            )
            session = result.scalar_one_or_none()
            
            if session:
                session.status = "failed"
                await db.commit()
        except Exception:
            pass
        
        raise


@router.post("/{video_id}/process-sync")
async def process_video_synchronously(
    video_id: int,
    process_request: VideoProcessRequest,
    background_tasks: BackgroundTasks,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Process video synchronously (Cloud Run compatible).
    
    This endpoint processes the video in the background but returns immediately.
    Suitable for Cloud Run where Celery workers aren't available.
    
    For very long videos, consider using the async Celery endpoint instead.
    """
    
    # Verify video exists and belongs to user
    result = await db.execute(
        select(Video).where(
            Video.id == video_id,
            Video.user_id == int(current_user["user_id"])
        )
    )
    video = result.scalar_one_or_none()
    
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found"
        )
    
    # Add processing task to background
    background_tasks.add_task(
        process_video_sync,
        video_id=video_id,
        workout_type=process_request.workout_type,
        user_id=int(current_user["user_id"]),
        options=process_request.options or {},
        db=db
    )
    
    # Update status to queued
    video.processing_status = "queued"
    await db.commit()
    
    return {
        "message": "Video queued for processing (sync mode)",
        "video_id": video_id,
        "mode": "synchronous",
        "status_url": f"/api/v1/videos/{video_id}/status",
        "note": "Processing happens in background. Check status endpoint for updates."
    }

