"""Celery application entrypoint for distributed DeepTrace AI workers."""
from __future__ import annotations

import os

try:
    from celery import Celery
except ImportError:  # pragma: no cover - optional when USE_CELERY=false
    Celery = None

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

if Celery is not None:
    celery_app = Celery(
        "deeptrace_workers",
        broker=REDIS_URL,
        backend=REDIS_URL,
        include=[
            "workers.tasks.analyze_image",
            "workers.tasks.analyze_video",
            "workers.tasks.generate_report",
            "workers.tasks.purge_expired_media",
            "workers.tasks.dispatch_webhook",
        ],
    )
    celery_app.conf.update(
        task_serializer="json",
        result_serializer="json",
        accept_content=["json"],
        timezone="UTC",
        enable_utc=True,
        task_track_started=True,
    )
else:
    celery_app = None
