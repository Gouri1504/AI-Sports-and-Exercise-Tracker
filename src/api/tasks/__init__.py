"""Celery tasks for async processing."""

from .celery_app import celery_app
from .video_processing import process_video_task

__all__ = ['celery_app', 'process_video_task']

