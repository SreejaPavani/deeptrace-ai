from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models.model_entry import ModelRegistryEntry
from app.db.session import get_db
from app.utils.disclaimers import STANDARD_DISCLAIMER

router = APIRouter(tags=["transparency"])


@router.get("/models/info")
def models_info(db: Session = Depends(get_db)) -> dict:
    rows = db.query(ModelRegistryEntry).all()
    return {
        "disclaimer": STANDARD_DISCLAIMER,
        "models": [
            {
                "id": m.id,
                "name": m.name,
                "architecture": m.architecture,
                "version": m.version,
                "status": m.status,
                "runtime_mode": m.runtime_mode,
                "checkpoint_found": m.checkpoint_found,
                "weight": m.weight,
                "calibration_threshold": m.calibration_threshold,
                "modalities": m.modalities,
                "known_limitations": m.known_limitations,
            }
            for m in rows
        ],
    }


@router.get("/system/capabilities")
def capabilities() -> dict:
    return {
        "service": settings.APP_NAME,
        "supported_image_formats": ["jpg", "jpeg", "png", "webp", "bmp"],
        "supported_video_formats": ["mp4", "webm", "mov", "avi", "mkv"],
        "max_image_size_mb": settings.MAX_IMAGE_SIZE_MB,
        "max_video_size_mb": settings.MAX_VIDEO_SIZE_MB,
        "probabilistic_only": True,
        "queue_mode": "celery" if settings.USE_CELERY else "local_thread_pool",
        "disclaimer": STANDARD_DISCLAIMER,
    }
