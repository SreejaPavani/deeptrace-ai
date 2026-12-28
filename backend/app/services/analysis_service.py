from __future__ import annotations

import asyncio
import sys
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from app.core.config import REPO_ROOT
from app.core.logging import logger
from app.db.models.analysis import Analysis
from app.db.models.face_artifact import FaceArtifact
from app.db.models.frame_score import FrameScore
from app.db.models.media import MediaAsset
from app.db.models.region_finding import RegionFinding
from app.db.session import SessionLocal
from app.services.storage_service import storage_service
from app.services.webhook_service import dispatch_event
from app.utils.score_bands import band_meta

ML_DIR = str(REPO_ROOT / "ml")
if ML_DIR not in sys.path:
    sys.path.insert(0, ML_DIR)


class AnalysisEventHub:
    """In-memory pub/sub for WebSocket progress streaming."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._subscribers: dict[str, list[tuple[asyncio.AbstractEventLoop, asyncio.Queue]]] = {}

    def subscribe(self, analysis_id: str, loop: asyncio.AbstractEventLoop) -> asyncio.Queue:
        q: asyncio.Queue = asyncio.Queue(maxsize=64)
        with self._lock:
            self._subscribers.setdefault(analysis_id, []).append((loop, q))
        return q

    def unsubscribe(self, analysis_id: str, q: asyncio.Queue) -> None:
        with self._lock:
            items = self._subscribers.get(analysis_id, [])
            self._subscribers[analysis_id] = [(lp, qq) for lp, qq in items if qq is not q]

    def publish(self, analysis_id: str, payload: dict[str, Any]) -> None:
        with self._lock:
            targets = list(self._subscribers.get(analysis_id, []))
        for loop, q in targets:
            try:
                loop.call_soon_threadsafe(lambda qq=q, data=payload: qq.put_nowait(data) if not qq.full() else None)
            except Exception:
                pass


event_hub = AnalysisEventHub()


def serialize_analysis_summary(analysis: Analysis, media: MediaAsset | None = None) -> dict[str, Any]:
    bm = band_meta(analysis.likelihood_band)
    return {
        "id": analysis.id,
        "media_id": analysis.media_id,
        "title": analysis.title,
        "media_type": analysis.media_type,
        "filename": media.filename if media else None,
        "thumbnail_url": f"/api/v1/media/{media.id}/thumbnail" if (media and media.thumbnail_path) else None,
        "model_profile": analysis.model_profile,
        "status": analysis.status,
        "progress_pct": analysis.progress_pct,
        "status_message": analysis.status_message,
        "error_message": analysis.error_message,
        "assessment": {
            "manipulation_likelihood": analysis.manipulation_likelihood,
            "confidence_interval_95": [analysis.ci_low, analysis.ci_high]
            if (analysis.ci_low is not None and analysis.ci_high is not None)
            else None,
            "likelihood_band": analysis.likelihood_band,
            "likelihood_band_label": bm["label"],
            "likelihood_band_color": bm["color"],
            "model_disagreement": analysis.model_disagreement,
            "disagreement_index": analysis.disagreement_index,
            "media_quality_warnings": analysis.media_quality_warnings or [],
            "disclaimer": analysis.disclaimer,
        },
        "model_breakdown": analysis.model_breakdown or {},
        "runtime_mode": analysis.runtime_mode,
        "processing_ms": analysis.processing_ms,
        "created_at": analysis.created_at.isoformat() if analysis.created_at else None,
        "completed_at": analysis.completed_at.isoformat() if analysis.completed_at else None,
    }


def artifact_url_map(analysis: Analysis) -> dict[str, str]:
    files = analysis.artifact_files or {}
    return {k: f"/api/v1/analyses/{analysis.id}/artifacts/{v}" for k, v in files.items()}


def create_analysis_record(
    db: Session,
    owner_id: str,
    media: MediaAsset,
    title: str | None = None,
    model_profile: str = "balanced",
) -> Analysis:
    analysis = Analysis(
        id=f"anl_{uuid.uuid4().hex[:12]}",
        owner_id=owner_id,
        media_id=media.id,
        title=(title or media.filename).strip()[:255],
        media_type=media.media_type,
        model_profile=model_profile if model_profile in {"balanced", "strict"} else "balanced",
        status="queued",
        progress_pct=5,
        status_message="Queued for multimodal forensic analysis.",
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)
    return analysis


def execute_analysis_job(analysis_id: str) -> None:
    """Run the PyTorch + OpenCV forensics pipeline and persist structured results."""
    from deeptrace_ml.pipeline import run_analysis

    with SessionLocal() as db:
        analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()
        if not analysis:
            return
        media = db.query(MediaAsset).filter(MediaAsset.id == analysis.media_id).first()
        if not media:
            analysis.status = "failed"
            analysis.error_message = "Associated media asset not found."
            db.commit()
            return

        rel_out_dir = f"artifacts/{analysis.id}"
        out_dir = storage_service.ensure_dir(rel_out_dir)
        media_path = storage_service.get_full_path(media.storage_path)

        def on_progress(stage: str, pct: int, message: str) -> None:
            analysis.status = stage
            analysis.progress_pct = pct
            analysis.status_message = message
            db.commit()
            event_hub.publish(analysis.id, {"status": stage, "progress_pct": pct, "message": message})

        try:
            result = run_analysis(
                file_path=media_path,
                media_type=media.media_type,
                output_dir=out_dir,
                progress_cb=on_progress,
                model_profile=analysis.model_profile,
            )

            # Clear any previous child records on reanalysis
            db.query(RegionFinding).filter(RegionFinding.analysis_id == analysis.id).delete()
            db.query(FaceArtifact).filter(FaceArtifact.analysis_id == analysis.id).delete()
            db.query(FrameScore).filter(FrameScore.analysis_id == analysis.id).delete()

            for r in result.regions:
                db.add(RegionFinding(analysis_id=analysis.id, **r))
            for f in result.faces:
                db.add(FaceArtifact(analysis_id=analysis.id, **f))
            for t in result.timeline:
                db.add(FrameScore(analysis_id=analysis.id, **t))

            analysis.status = "completed"
            analysis.progress_pct = 100
            analysis.status_message = "Probabilistic forensic analysis complete."
            analysis.manipulation_likelihood = result.manipulation_likelihood
            analysis.ci_low = result.confidence_interval_95[0]
            analysis.ci_high = result.confidence_interval_95[1]
            analysis.likelihood_band = result.likelihood_band
            analysis.model_disagreement = result.model_disagreement
            analysis.disagreement_index = result.disagreement_index
            analysis.media_quality_warnings = result.media_quality_warnings
            analysis.model_breakdown = result.model_breakdown
            analysis.metadata_signals = result.metadata_signals
            analysis.artifacts_dir = rel_out_dir
            analysis.artifact_files = result.artifact_files
            analysis.runtime_mode = result.runtime_mode
            analysis.processing_ms = result.processing_ms
            analysis.disclaimer = result.disclaimer
            analysis.completed_at = datetime.now(timezone.utc)
            db.commit()

            event_hub.publish(
                analysis.id,
                {
                    "status": "completed",
                    "progress_pct": 100,
                    "message": analysis.status_message,
                    "likelihood": analysis.manipulation_likelihood,
                    "band": analysis.likelihood_band,
                },
            )
            dispatch_event(db, analysis.owner_id, "analysis.completed", serialize_analysis_summary(analysis, media))
            logger.info("Analysis %s completed (score=%.3f, band=%s)", analysis.id, result.manipulation_likelihood, result.likelihood_band)
        except Exception as exc:
            logger.exception("Analysis %s failed", analysis.id)
            analysis.status = "failed"
            analysis.status_message = "Analysis failed during processing."
            analysis.error_message = str(exc)
            db.commit()
            event_hub.publish(analysis.id, {"status": "failed", "progress_pct": analysis.progress_pct, "message": str(exc)})


def dispatch_analysis(analysis_id: str) -> None:
    """Dispatch analysis via background thread (or Celery when USE_CELERY=true)."""
    from app.core.config import settings

    if settings.USE_CELERY:
        try:
            from workers.tasks.analyze_image import analyze_image_task
            analyze_image_task.delay(analysis_id)
            return
        except Exception as exc:
            logger.warning("Celery dispatch failed (%s); falling back to local thread.", exc)

    t = threading.Thread(target=execute_analysis_job, args=(analysis_id,), daemon=True)
    t.start()
