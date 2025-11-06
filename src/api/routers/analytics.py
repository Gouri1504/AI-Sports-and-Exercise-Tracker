"""Analytics endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime, timedelta

from ..core.database import get_db
from ..core.security import get_current_user
from ..models.workout import WorkoutSession, Workout
from ..schemas.analytics import AnalyticsResponse


router = APIRouter()


@router.get("/", response_model=AnalyticsResponse)
async def get_user_analytics(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    days: int = 30
):
    """Get analytics for current user."""
    
    user_id = int(current_user["user_id"])
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # Total sessions
    total_sessions_result = await db.execute(
        select(func.count(WorkoutSession.id))
        .where(
            WorkoutSession.user_id == user_id,
            WorkoutSession.created_at >= start_date
        )
    )
    total_sessions = total_sessions_result.scalar() or 0
    
    # Total workouts (distinct)
    total_workouts_result = await db.execute(
        select(func.count(func.distinct(WorkoutSession.workout_id)))
        .where(
            WorkoutSession.user_id == user_id,
            WorkoutSession.created_at >= start_date
        )
    )
    total_workouts = total_workouts_result.scalar() or 0
    
    # Total reps
    total_reps_result = await db.execute(
        select(func.sum(WorkoutSession.total_reps))
        .where(
            WorkoutSession.user_id == user_id,
            WorkoutSession.created_at >= start_date
        )
    )
    total_reps = total_reps_result.scalar() or 0
    
    # Correct reps
    correct_reps_result = await db.execute(
        select(func.sum(WorkoutSession.correct_reps))
        .where(
            WorkoutSession.user_id == user_id,
            WorkoutSession.created_at >= start_date
        )
    )
    correct_reps = correct_reps_result.scalar() or 0
    
    # Incorrect reps
    incorrect_reps_result = await db.execute(
        select(func.sum(WorkoutSession.incorrect_reps))
        .where(
            WorkoutSession.user_id == user_id,
            WorkoutSession.created_at >= start_date
        )
    )
    incorrect_reps = incorrect_reps_result.scalar() or 0
    
    # Average accuracy
    avg_accuracy_result = await db.execute(
        select(func.avg(WorkoutSession.form_accuracy))
        .where(
            WorkoutSession.user_id == user_id,
            WorkoutSession.created_at >= start_date,
            WorkoutSession.form_accuracy.isnot(None)
        )
    )
    average_accuracy = avg_accuracy_result.scalar() or 0.0
    
    # Favorite workout
    favorite_workout_result = await db.execute(
        select(Workout.display_name, func.count(WorkoutSession.id).label('count'))
        .join(WorkoutSession, Workout.id == WorkoutSession.workout_id)
        .where(
            WorkoutSession.user_id == user_id,
            WorkoutSession.created_at >= start_date
        )
        .group_by(Workout.display_name)
        .order_by(func.count(WorkoutSession.id).desc())
        .limit(1)
    )
    favorite_workout_row = favorite_workout_result.first()
    favorite_workout = favorite_workout_row[0] if favorite_workout_row else "None"
    
    # Recent sessions
    recent_sessions_result = await db.execute(
        select(WorkoutSession, Workout)
        .join(Workout, WorkoutSession.workout_id == Workout.id)
        .where(WorkoutSession.user_id == user_id)
        .order_by(WorkoutSession.created_at.desc())
        .limit(10)
    )
    recent_sessions_data = recent_sessions_result.all()
    
    recent_sessions = [
        {
            "session_id": session.id,
            "workout_type": workout.display_name,
            "date": session.created_at.isoformat(),
            "reps": session.total_reps,
            "accuracy": session.form_accuracy,
            "status": session.status
        }
        for session, workout in recent_sessions_data
    ]
    
    # Progress chart (last 7 days)
    progress_chart = {}
    for i in range(7):
        date = datetime.utcnow() - timedelta(days=i)
        date_str = date.strftime("%Y-%m-%d")
        
        day_reps_result = await db.execute(
            select(func.sum(WorkoutSession.total_reps))
            .where(
                WorkoutSession.user_id == user_id,
                func.date(WorkoutSession.created_at) == date.date()
            )
        )
        day_reps = day_reps_result.scalar() or 0
        progress_chart[date_str] = int(day_reps)
    
    return AnalyticsResponse(
        user_id=user_id,
        total_sessions=total_sessions,
        total_workouts=total_workouts,
        total_reps=total_reps,
        correct_reps=correct_reps,
        incorrect_reps=incorrect_reps,
        average_accuracy=float(average_accuracy),
        favorite_workout=favorite_workout,
        recent_sessions=recent_sessions,
        progress_chart=progress_chart
    )


@router.get("/summary")
async def get_analytics_summary(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get quick analytics summary."""
    
    user_id = int(current_user["user_id"])
    
    # Total lifetime sessions
    total_result = await db.execute(
        select(func.count(WorkoutSession.id))
        .where(WorkoutSession.user_id == user_id)
    )
    total_sessions = total_result.scalar() or 0
    
    # Today's sessions
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_result = await db.execute(
        select(func.count(WorkoutSession.id))
        .where(
            WorkoutSession.user_id == user_id,
            WorkoutSession.created_at >= today_start
        )
    )
    today_sessions = today_result.scalar() or 0
    
    # This week's sessions
    week_start = datetime.utcnow() - timedelta(days=7)
    week_result = await db.execute(
        select(func.count(WorkoutSession.id))
        .where(
            WorkoutSession.user_id == user_id,
            WorkoutSession.created_at >= week_start
        )
    )
    week_sessions = week_result.scalar() or 0
    
    return {
        "total_sessions": total_sessions,
        "today_sessions": today_sessions,
        "week_sessions": week_sessions,
        "timestamp": datetime.utcnow().isoformat()
    }

