"""
Celery Application Configuration
Handles async task processing for video analysis.
"""

from celery import Celery
from ..core.config import settings


# Create Celery app
celery_app = Celery(
    "workout_tracker",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["src.api.tasks.video_processing"]
)

# Configure Celery
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=settings.TASK_TIMEOUT,
    task_soft_time_limit=settings.TASK_TIMEOUT - 60,
    
    # CRITICAL: Use thread pool instead of fork pool
    # TensorFlow is NOT fork-safe and causes SIGSEGV in forked processes
    worker_pool="threads",  # Use threads instead of processes
    worker_concurrency=4,  # Number of concurrent threads
    
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=50,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    task_annotations={
        "*": {"rate_limit": "10/m"}  # 10 tasks per minute per task type
    }
)

# Task routes
celery_app.conf.task_routes = {
    "src.api.tasks.video_processing.*": {"queue": "video_processing"},
}

# Optional: Beat schedule for periodic tasks
celery_app.conf.beat_schedule = {
    "cleanup-old-videos": {
        "task": "src.api.tasks.video_processing.cleanup_old_videos",
        "schedule": 3600.0,  # Every hour
    },
}


if __name__ == "__main__":
    celery_app.start()

