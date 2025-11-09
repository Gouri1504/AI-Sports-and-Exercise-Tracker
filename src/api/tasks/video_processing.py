"""
Video Processing Tasks
Async tasks for video analysis using Celery.
"""

import cv2
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any
import asyncio

from .celery_app import celery_app
from ...detectors.pushup_detector import PushUpDetector
from ...detectors.badminton_detector import BadmintonPlayDetector, BadmintonServeDetector
from ...config.settings import MODEL_CONFIG


logger = logging.getLogger(__name__)


@celery_app.task(bind=True, name="process_video_task")
def process_video_task(self, video_id: int, workout_type: str, user_id: int, options: Dict[str, Any] = None):
    """
    Process workout video asynchronously.
    
    Args:
        video_id: ID of the video to process
        workout_type: Type of workout (pushup, badminton, etc.)
        user_id: ID of the user
        options: Optional processing options
        
    Returns:
        Dict with processing results
    """
    
    try:
        logger.info(f"Starting video processing: video_id={video_id}, workout_type={workout_type}")
        
        # Update task progress
        self.update_state(state='PROGRESS', meta={'progress': 0, 'status': 'Initializing...'})
        
        # Get video from database (using sync connection)
        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker
        from ...api.core.config import settings as api_settings
        from ...api.models.video import Video
        from ...api.models.workout import WorkoutSession, Rep, Workout
        
        # Create sync engine
        sync_db_url = api_settings.DATABASE_URL.replace("+aiosqlite", "")
        engine = create_engine(sync_db_url)
        Session = sessionmaker(bind=engine)
        db = Session()
        
        # Get video
        video = db.query(Video).filter(Video.id == video_id).first()
        if not video:
            raise ValueError(f"Video {video_id} not found")
        
        # Update video status
        video.processing_status = "processing"
        db.commit()
        
        # Initialize detector (detector will initialize its own PoseDetector internally)
        self.update_state(state='PROGRESS', meta={'progress': 10, 'status': 'Loading model...'})
        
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
        self.update_state(state='PROGRESS', meta={'progress': 20, 'status': 'Opening video...'})
        
        cap = cv2.VideoCapture(video.file_path)
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {video.file_path}")
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        logger.info(f"Video opened: {total_frames} frames @ {fps} FPS")
        
        # Create workout session
        workout = db.query(Workout).filter(Workout.name == workout_type).first()
        if not workout:
            # Create workout type if doesn't exist
            workout = Workout(
                name=workout_type,
                display_name=workout_type.title().replace("_", " ")
            )
            db.add(workout)
            db.commit()
        
        session = WorkoutSession(
            user_id=user_id,
            workout_id=workout.id,
            video_id=video_id,
            session_type="video",
            status="processing",
            task_id=self.request.id
        )
        db.add(session)
        db.commit()
        db.refresh(session)
        
        logger.info(f"Session created: {session.id}")
        
        # Process video frames
        frame_count = 0
        last_progress = 0
        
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
            
            # Update progress
            progress = int(20 + (frame_count / total_frames) * 60)
            if progress > last_progress + 5:
                self.update_state(
                    state='PROGRESS',
                    meta={
                        'progress': progress,
                        'status': f'Processing frame {frame_count}/{total_frames}',
                        'current_reps': detector.get_statistics().get('total', 0)
                    }
                )
                last_progress = progress
        
        cap.release()
        
        logger.info(f"Video processing complete: {frame_count} frames processed")
        
        # Get final statistics
        self.update_state(state='PROGRESS', meta={'progress': 85, 'status': 'Generating report...'})
        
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
        
        db.commit()
        
        logger.info(f"Results saved: session_id={session.id}, reps={session.total_reps}")
        
        # Final update
        self.update_state(state='SUCCESS', meta={'progress': 100, 'status': 'Complete!'})
        
        result = {
            'video_id': video_id,
            'session_id': session.id,
            'status': 'completed',
            'total_reps': session.total_reps,
            'correct_reps': session.correct_reps,
            'incorrect_reps': session.incorrect_reps,
            'form_accuracy': session.form_accuracy,
            'duration': session.duration_seconds
        }
        
        db.close()
        
        return result
    
    except Exception as e:
        logger.error(f"Error processing video {video_id}: {str(e)}", exc_info=True)
        
        # Update video and session status to failed
        try:
            from sqlalchemy import create_engine
            from sqlalchemy.orm import sessionmaker
            from ...api.core.config import settings as api_settings
            from ...api.models.video import Video
            from ...api.models.workout import WorkoutSession
            
            sync_db_url = api_settings.DATABASE_URL.replace("+aiosqlite", "")
            engine = create_engine(sync_db_url)
            Session = sessionmaker(bind=engine)
            db = Session()
            
            video = db.query(Video).filter(Video.id == video_id).first()
            if video:
                video.processing_status = "failed"
                db.commit()
            
            session = db.query(WorkoutSession).filter(
                WorkoutSession.video_id == video_id,
                WorkoutSession.task_id == self.request.id
            ).first()
            if session:
                session.status = "failed"
                db.commit()
            
            db.close()
        except Exception:
            pass
        
        # Re-raise the exception
        raise


@celery_app.task(name="cleanup_old_videos")
def cleanup_old_videos():
    """
    Periodic task to cleanup old processed videos.
    Runs every hour.
    """
    
    try:
        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker
        from ...api.core.config import settings as api_settings
        from ...api.models.video import Video
        import os
        
        logger.info("Starting cleanup of old videos")
        
        # Create sync engine
        sync_db_url = api_settings.DATABASE_URL.replace("+aiosqlite", "")
        engine = create_engine(sync_db_url)
        Session = sessionmaker(bind=engine)
        db = Session()
        
        # Find videos older than 30 days
        cutoff_date = datetime.utcnow() - timedelta(days=30)
        old_videos = db.query(Video).filter(
            Video.uploaded_at < cutoff_date,
            Video.is_processed == True
        ).all()
        
        deleted_count = 0
        for video in old_videos:
            # Delete file
            if os.path.exists(video.file_path):
                try:
                    os.remove(video.file_path)
                    logger.info(f"Deleted file: {video.file_path}")
                except Exception as e:
                    logger.error(f"Error deleting file {video.file_path}: {e}")
            
            # Delete database record
            db.delete(video)
            deleted_count += 1
        
        db.commit()
        db.close()
        
        logger.info(f"Cleanup complete: {deleted_count} videos deleted")
        
        return {"deleted": deleted_count}
    
    except Exception as e:
        logger.error(f"Error in cleanup task: {str(e)}", exc_info=True)
        raise

