from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict:
    return {"status": "ok", "service": settings.APP_NAME, "environment": settings.APP_ENV}


@router.get("/ready")
def ready(db: Session = Depends(get_db)) -> dict:
    db.execute(text("SELECT 1"))
    storage_ok = settings.storage_root.exists()
    return {
        "status": "ready" if storage_ok else "degraded",
        "database": "ok",
        "storage": "ok" if storage_ok else "missing",
        "queue_mode": "celery" if settings.USE_CELERY else "local_thread_pool",
    }
