"""Workout endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from ..core.database import get_db
from ..core.security import get_current_user
from ..models.workout import Workout, WorkoutSession, Rep
from ..schemas.workout import (
    WorkoutResponse,
    WorkoutSessionCreate,
    WorkoutSessionResponse,
    WorkoutSessionUpdate
)


router = APIRouter()


@router.get("/types", response_model=List[WorkoutResponse])
async def get_workout_types(db: AsyncSession = Depends(get_db)):
    """Get all available workout types."""
    
    result = await db.execute(select(Workout))
    workouts = result.scalars().all()
    
    return [WorkoutResponse.model_validate(w) for w in workouts]


@router.post("/sessions", response_model=WorkoutSessionResponse, status_code=status.HTTP_201_CREATED)
async def create_workout_session(
    session_data: WorkoutSessionCreate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new workout session."""
    
    # Verify workout exists
    result = await db.execute(
        select(Workout).where(Workout.id == session_data.workout_id)
    )
    workout = result.scalar_one_or_none()
    
    if not workout:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workout type not found"
        )
    
    # Create session
    new_session = WorkoutSession(
        user_id=int(current_user["user_id"]),
        workout_id=session_data.workout_id,
        video_id=session_data.video_id,
        session_type=session_data.session_type,
        status="pending"
    )
    
    db.add(new_session)
    await db.commit()
    await db.refresh(new_session)
    
    return WorkoutSessionResponse.model_validate(new_session)


@router.get("/sessions", response_model=List[WorkoutSessionResponse])
async def get_user_sessions(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    """Get all workout sessions for current user."""
    
    result = await db.execute(
        select(WorkoutSession)
        .where(WorkoutSession.user_id == int(current_user["user_id"]))
        .order_by(WorkoutSession.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    sessions = result.scalars().all()
    
    return [WorkoutSessionResponse.model_validate(s) for s in sessions]


@router.get("/sessions/{session_id}", response_model=WorkoutSessionResponse)
async def get_session(
    session_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific workout session."""
    
    result = await db.execute(
        select(WorkoutSession)
        .where(
            WorkoutSession.id == session_id,
            WorkoutSession.user_id == int(current_user["user_id"])
        )
    )
    session = result.scalar_one_or_none()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    # Load reps
    reps_result = await db.execute(
        select(Rep).where(Rep.session_id == session_id).order_by(Rep.rep_number)
    )
    session.reps = list(reps_result.scalars().all())
    
    return WorkoutSessionResponse.model_validate(session)


@router.patch("/sessions/{session_id}", response_model=WorkoutSessionResponse)
async def update_session(
    session_id: int,
    update_data: WorkoutSessionUpdate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a workout session."""
    
    result = await db.execute(
        select(WorkoutSession)
        .where(
            WorkoutSession.id == session_id,
            WorkoutSession.user_id == int(current_user["user_id"])
        )
    )
    session = result.scalar_one_or_none()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    # Update fields
    update_dict = update_data.model_dump(exclude_unset=True)
    for field, value in update_dict.items():
        setattr(session, field, value)
    
    await db.commit()
    await db.refresh(session)
    
    return WorkoutSessionResponse.model_validate(session)


@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_session(
    session_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a workout session."""
    
    result = await db.execute(
        select(WorkoutSession)
        .where(
            WorkoutSession.id == session_id,
            WorkoutSession.user_id == int(current_user["user_id"])
        )
    )
    session = result.scalar_one_or_none()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    await db.delete(session)
    await db.commit()

