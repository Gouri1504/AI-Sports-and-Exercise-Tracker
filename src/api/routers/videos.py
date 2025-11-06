"""Video upload and processing endpoints."""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import os
import uuid
import cv2

from ..core.database import get_db
from ..core.security import get_current_user
from ..core.config import settings
from ..models.video import Video
from ..schemas.video import VideoResponse, VideoProcessRequest
from ..tasks.video_processing import process_video_task


router = APIRouter()


@router.post("/upload", response_model=VideoResponse, status_code=status.HTTP_201_CREATED)
async def upload_video(
    file: UploadFile = File(...),
    workout_type: str = Form(...),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Upload a workout video.
    
    - **file**: Video file (MP4, AVI, MOV)
    - **workout_type**: Type of workout (pushup, badminton, etc.)
    """
    
    # Validate file extension
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in settings.ALLOWED_VIDEO_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type. Allowed: {', '.join(settings.ALLOWED_VIDEO_EXTENSIONS)}"
        )
    
    # Generate unique filename
    unique_filename = f"{uuid.uuid4()}{file_ext}"
    file_path = os.path.join(settings.UPLOAD_DIR, unique_filename)
    
    # Save file
    try:
        content = await file.read()
        
        # Check file size
        if len(content) > settings.MAX_UPLOAD_SIZE:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File too large. Max size: {settings.MAX_UPLOAD_SIZE / (1024*1024)}MB"
            )
        
        with open(file_path, "wb") as f:
            f.write(content)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error saving file: {str(e)}"
        )
    
    # Extract video metadata
    try:
        cap = cv2.VideoCapture(file_path)
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = int(total_frames / fps) if fps > 0 else None
        cap.release()
    except Exception:
        fps = None
        width = None
        height = None
        total_frames = None
        duration = None
    
    # Create database record
    video = Video(
        user_id=int(current_user["user_id"]),
        filename=unique_filename,
        original_filename=file.filename,
        file_path=file_path,
        file_size=len(content),
        mime_type=file.content_type,
        duration=duration,
        fps=fps,
        width=width,
        height=height,
        total_frames=total_frames,
        processing_status="uploaded"
    )
    
    db.add(video)
    await db.commit()
    await db.refresh(video)
    
    return VideoResponse.model_validate(video)


@router.get("/", response_model=List[VideoResponse])
async def get_user_videos(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    """Get all videos for current user."""
    
    result = await db.execute(
        select(Video)
        .where(Video.user_id == int(current_user["user_id"]))
        .order_by(Video.uploaded_at.desc())
        .offset(skip)
        .limit(limit)
    )
    videos = result.scalars().all()
    
    return [VideoResponse.model_validate(v) for v in videos]


@router.get("/{video_id}", response_model=VideoResponse)
async def get_video(
    video_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific video."""
    
    result = await db.execute(
        select(Video)
        .where(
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
    
    return VideoResponse.model_validate(video)


@router.post("/{video_id}/process")
async def process_video(
    video_id: int,
    process_request: VideoProcessRequest,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Queue video for processing.
    Returns task_id to track progress.
    """
    
    # Verify video exists and belongs to user
    result = await db.execute(
        select(Video)
        .where(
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
    
    # Queue processing task
    task = process_video_task.delay(
        video_id=video_id,
        workout_type=process_request.workout_type,
        user_id=int(current_user["user_id"]),
        options=process_request.options or {}
    )
    
    # Update video status
    video.processing_status = "queued"
    await db.commit()
    
    return {
        "message": "Video queued for processing",
        "task_id": task.id,
        "video_id": video_id,
        "status_url": f"/api/v1/videos/{video_id}/status"
    }


@router.get("/{video_id}/status")
async def get_processing_status(
    video_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get video processing status."""
    
    result = await db.execute(
        select(Video)
        .where(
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
    
    return {
        "video_id": video_id,
        "status": video.processing_status,
        "is_processed": video.is_processed,
        "processed_at": video.processed_at
    }


@router.delete("/{video_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_video(
    video_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a video."""
    
    result = await db.execute(
        select(Video)
        .where(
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
    
    # Delete file
    try:
        if os.path.exists(video.file_path):
            os.remove(video.file_path)
    except Exception:
        pass
    
    # Delete database record
    await db.delete(video)
    await db.commit()

