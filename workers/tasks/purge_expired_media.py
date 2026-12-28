from __future__ import annotations

from datetime import datetime, timezone

from workers.celery_app import celery_app


def _run() -> dict:
    from app.db.models.media import MediaAsset
    from app.db.session import SessionLocal
    from app.services.storage_service import storage_service

    now = datetime.now(timezone.utc)
    purged = 0
    with SessionLocal() as db:
        expired = db.query(MediaAsset).filter(MediaAsset.expires_at.isnot(None), MediaAsset.expires_at <= now).all()
        for media in expired:
            storage_service.delete_path(media.storage_path)
            if media.thumbnail_path:
                storage_service.delete_path(media.thumbnail_path)
            db.delete(media)
            purged += 1
        db.commit()
    return {"purged_count": purged}


if celery_app is not None:
    @celery_app.task(name="deeptrace.purge_expired_media")
    def purge_expired_media_task() -> dict:
        return _run()
else:
    def purge_expired_media_task() -> dict:
        return _run()
