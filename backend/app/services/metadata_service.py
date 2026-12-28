from __future__ import annotations

from app.db.models.analysis import Analysis
from app.db.models.media import MediaAsset


def build_metadata_response(analysis: Analysis, media: MediaAsset | None) -> dict:
    signals = dict(analysis.metadata_signals or {})
    return {
        "analysis_id": analysis.id,
        "media_id": analysis.media_id,
        "filename": media.filename if media else "unknown",
        "media_type": analysis.media_type,
        "mime_type": media.mime_type if media else None,
        "sha256": media.sha256 if media else None,
        "file_size_bytes": media.size_bytes if media else signals.get("file_size_bytes"),
        "width": (media.width if media else None) or signals.get("width"),
        "height": (media.height if media else None) or signals.get("height"),
        "duration_sec": (media.duration_sec if media else None) or signals.get("duration_sec"),
        "format": signals.get("format") or signals.get("codec"),
        "codec": signals.get("codec"),
        "fps": signals.get("fps"),
        "exif_tag_count": signals.get("exif_tag_count", 0),
        "exif_sample": signals.get("exif_sample", {}),
        "quality_metrics": signals.get("quality_metrics", {}),
        "c2pa_credentials_detected": signals.get("c2pa_credentials_detected", False),
        "c2pa_status": signals.get("c2pa_status", "not_found"),
        "media_quality_warnings": analysis.media_quality_warnings or [],
        "device": signals.get("device", "cpu"),
        "summary_narrative": signals.get("summary_narrative", ""),
        "limitations": signals.get("limitations", []),
    }
