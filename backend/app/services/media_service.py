from __future__ import annotations

import hashlib
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

import cv2
from PIL import Image
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models.media import MediaAsset
from app.db.models.user import User
from app.services.storage_service import storage_service

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
VIDEO_EXTS = {".mp4", ".mov", ".avi", ".mkv", ".webm"}


def detect_media_type(filename: str, mime_type: str) -> str:
    ext = Path(filename).suffix.lower()
    if mime_type.startswith("video/") or ext in VIDEO_EXTS:
        return "video"
    if mime_type.startswith("image/") or ext in IMAGE_EXTS:
        return "image"
    raise ValueError("Unsupported file type. Upload an image (JPG, PNG, WebP) or video (MP4, WebM, MOV).")


def generate_thumbnail(full_path: Path, media_type: str, thumb_key: str) -> str | None:
    thumb_path = storage_service.get_full_path(thumb_key)
    thumb_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        if media_type == "image":
            with Image.open(full_path) as img:
                im = img.convert("RGB")
                im.thumbnail((480, 320))
                im.save(thumb_path, format="JPEG", quality=85)
            return thumb_key.replace("\\", "/")
        cap = cv2.VideoCapture(str(full_path))
        ok, frame = cap.read()
        cap.release()
        if ok:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            im = Image.fromarray(rgb)
            im.thumbnail((480, 320))
            im.save(thumb_path, format="JPEG", quality=85)
            return thumb_key.replace("\\", "/")
    except Exception:
        return None
    return None


def probe_media_dimensions(full_path: Path, media_type: str) -> dict:
    try:
        if media_type == "image":
            with Image.open(full_path) as img:
                return {"width": img.size[0], "height": img.size[1], "duration_sec": None, "format": img.format}
        cap = cv2.VideoCapture(str(full_path))
        if cap.isOpened():
            w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
            h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
            fps = float(cap.get(cv2.CAP_PROP_FPS) or 25.0)
            frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
            cap.release()
            return {
                "width": w or None,
                "height": h or None,
                "duration_sec": round(frames / max(fps, 1.0), 2) if frames else None,
                "fps": round(fps, 2),
                "frame_count": frames,
            }
    except Exception:
        pass
    return {"width": None, "height": None, "duration_sec": None}


def save_uploaded_media(
    db: Session,
    owner: User,
    filename: str,
    mime_type: str,
    data: bytes,
) -> MediaAsset:
    media_type = detect_media_type(filename, mime_type)
    max_mb = settings.MAX_VIDEO_SIZE_MB if media_type == "video" else settings.MAX_IMAGE_SIZE_MB
    if len(data) > max_mb * 1024 * 1024:
        raise ValueError(f"File exceeds {max_mb} MB limit for {media_type} uploads.")
    if len(data) == 0:
        raise ValueError("Uploaded file is empty.")

    media_id = f"med_{uuid.uuid4().hex[:12]}"
    ext = Path(filename).suffix.lower() or (".mp4" if media_type == "video" else ".png")
    storage_key = f"media/{media_id}/source{ext}"
    storage_service.save_bytes(storage_key, data)
    full_path = storage_service.get_full_path(storage_key)

    sha256 = hashlib.sha256(data).hexdigest()
    dims = probe_media_dimensions(full_path, media_type)
    thumb_key = generate_thumbnail(full_path, media_type, f"media/{media_id}/thumb.jpg")
    expires_at = datetime.now(timezone.utc) + timedelta(days=max(owner.retention_days, 1))

    asset = MediaAsset(
        id=media_id,
        owner_id=owner.id,
        filename=Path(filename).name[:255],
        media_type=media_type,
        mime_type=mime_type or ("video/mp4" if media_type == "video" else "image/jpeg"),
        size_bytes=len(data),
        sha256=sha256,
        width=dims.get("width"),
        height=dims.get("height"),
        duration_sec=dims.get("duration_sec"),
        storage_path=storage_key,
        thumbnail_path=thumb_key,
        metadata_json=dims,
        upload_status="ready",
        expires_at=expires_at,
    )
    db.add(asset)
    db.commit()
    db.refresh(asset)
    return asset


def serialize_media(asset: MediaAsset) -> dict:
    return {
        "id": asset.id,
        "filename": asset.filename,
        "media_type": asset.media_type,
        "mime_type": asset.mime_type,
        "size_bytes": asset.size_bytes,
        "sha256": asset.sha256,
        "width": asset.width,
        "height": asset.height,
        "duration_sec": asset.duration_sec,
        "metadata": asset.metadata_json,
        "upload_status": asset.upload_status,
        "stream_url": f"/api/v1/media/{asset.id}/stream",
        "thumbnail_url": f"/api/v1/media/{asset.id}/thumbnail" if asset.thumbnail_path else None,
        "expires_at": asset.expires_at.isoformat() if asset.expires_at else None,
        "created_at": asset.created_at.isoformat() if asset.created_at else None,
    }
