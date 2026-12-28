from __future__ import annotations

import hashlib
import uuid
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models.analysis import Analysis
from app.db.models.media import MediaAsset
from app.db.models.user import User
from app.db.session import get_db
from app.schemas.media import MediaCompleteRequest, MediaUploadInitRequest
from app.services.audit_service import log_audit
from app.services.media_service import save_uploaded_media, serialize_media
from app.services.storage_service import storage_service

router = APIRouter(prefix="/media", tags=["media"])


@router.post("/upload", status_code=201)
async def upload_media(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    data = await file.read()
    try:
        asset = save_uploaded_media(
            db,
            owner=user,
            filename=file.filename or "upload.png",
            mime_type=file.content_type or "application/octet-stream",
            data=data,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    log_audit(db, user.email, "media.upload", "media", asset.id, {"filename": asset.filename, "media_type": asset.media_type})
    return serialize_media(asset)


@router.post("/upload/init", status_code=201)
def init_chunked_upload(
    payload: MediaUploadInitRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    media_id = f"med_{uuid.uuid4().hex[:12]}"
    asset = MediaAsset(
        id=media_id,
        owner_id=user.id,
        filename=payload.filename,
        media_type=payload.media_type,
        mime_type=payload.mime_type,
        size_bytes=payload.size_bytes,
        sha256=hashlib.sha256(media_id.encode()).hexdigest(),
        storage_path=f"media/{media_id}/source",
        upload_status="pending",
        expires_at=datetime.now(timezone.utc) + timedelta(days=user.retention_days),
    )
    db.add(asset)
    db.commit()
    db.refresh(asset)
    return {"media_id": asset.id, "upload_url": f"/api/v1/media/upload", "status": "pending"}


@router.post("/{media_id}/complete")
def complete_upload(
    media_id: str,
    payload: MediaCompleteRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    asset = db.query(MediaAsset).filter(MediaAsset.id == media_id).first()
    if not asset or (asset.owner_id != user.id and user.role != "admin"):
        raise HTTPException(status_code=404, detail="Media asset not found.")
    if payload.sha256:
        asset.sha256 = payload.sha256
    asset.upload_status = "ready"
    db.commit()
    return serialize_media(asset)


@router.get("/{media_id}")
def get_media(
    media_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    asset = db.query(MediaAsset).filter(MediaAsset.id == media_id).first()
    if not asset or (asset.owner_id != user.id and user.role != "admin"):
        raise HTTPException(status_code=404, detail="Media asset not found.")
    return serialize_media(asset)


@router.get("/{media_id}/stream")
def stream_media(
    media_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FileResponse:
    asset = db.query(MediaAsset).filter(MediaAsset.id == media_id).first()
    if not asset or (asset.owner_id != user.id and user.role != "admin"):
        raise HTTPException(status_code=404, detail="Media asset not found.")
    path = storage_service.get_full_path(asset.storage_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Stored media file missing.")
    return FileResponse(path, media_type=asset.mime_type, filename=asset.filename)


@router.get("/{media_id}/thumbnail")
def get_thumbnail(
    media_id: str,
    db: Session = Depends(get_db),
) -> FileResponse:
    asset = db.query(MediaAsset).filter(MediaAsset.id == media_id).first()
    if not asset or not asset.thumbnail_path:
        raise HTTPException(status_code=404, detail="Thumbnail not found.")
    path = storage_service.get_full_path(asset.thumbnail_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Thumbnail file missing.")
    return FileResponse(path, media_type="image/jpeg")


@router.delete("/{media_id}")
def delete_media(
    media_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    asset = db.query(MediaAsset).filter(MediaAsset.id == media_id).first()
    if not asset or (asset.owner_id != user.id and user.role != "admin"):
        raise HTTPException(status_code=404, detail="Media asset not found.")
    analyses = db.query(Analysis).filter(Analysis.media_id == asset.id).all()
    for anl in analyses:
        storage_service.delete_path(anl.artifacts_dir)
    storage_service.delete_path(f"media/{asset.id}")
    db.delete(asset)
    db.commit()
    log_audit(db, user.email, "media.delete", "media", media_id)
    return {"status": "deleted", "media_id": media_id}
