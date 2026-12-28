from __future__ import annotations

from pydantic import BaseModel


class MediaUploadInitRequest(BaseModel):
    filename: str
    mime_type: str
    size_bytes: int
    media_type: str  # image | video


class MediaCompleteRequest(BaseModel):
    sha256: str | None = None
