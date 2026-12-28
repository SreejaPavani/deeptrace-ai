from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models.analysis import Analysis
from app.db.models.media import MediaAsset
from app.db.models.user import User
from app.db.session import get_db
from app.schemas.analysis import BatchAnalysisRequest, CreateAnalysisRequest, ReanalyzeRequest
from app.services.analysis_service import (
    artifact_url_map,
    create_analysis_record,
    dispatch_analysis,
    serialize_analysis_summary,
)
from app.services.audit_service import log_audit
from app.services.storage_service import storage_service

router = APIRouter(prefix="/analyses", tags=["analyses"])


def _load_accessible(db: Session, analysis_id: str, user: User) -> Analysis:
    anl = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    if not anl or (anl.owner_id != user.id and user.role != "admin"):
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return anl


@router.post("", status_code=202)
def create_analysis(
    payload: CreateAnalysisRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    if not payload.acknowledged_disclaimer:
        raise HTTPException(status_code=400, detail="Probabilistic detection disclaimer must be acknowledged.")
    media = db.query(MediaAsset).filter(MediaAsset.id == payload.media_id).first()
    if not media or (media.owner_id != user.id and user.role != "admin"):
        raise HTTPException(status_code=404, detail="Media asset not found.")

    anl = create_analysis_record(db, user.id, media, title=payload.title, model_profile=payload.model_profile)
    log_audit(db, user.email, "analysis.create", "analysis", anl.id, {"media_id": media.id})
    dispatch_analysis(anl.id)
    return serialize_analysis_summary(anl, media)


@router.post("/batch", status_code=202)
def create_batch_analyses(
    payload: BatchAnalysisRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    created = []
    for mid in payload.media_ids:
        media = db.query(MediaAsset).filter(MediaAsset.id == mid).first()
        if not media or (media.owner_id != user.id and user.role != "admin"):
            continue
        anl = create_analysis_record(db, user.id, media, model_profile=payload.model_profile)
        dispatch_analysis(anl.id)
        created.append(serialize_analysis_summary(anl, media))
    log_audit(db, user.email, "analysis.batch_create", "analysis", None, {"count": len(created)})
    return {"items": created, "count": len(created)}


@router.get("")
def list_analyses(
    media_type: str | None = Query(default=None),
    band: str | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    q: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    query = db.query(Analysis)
    if user.role != "admin":
        query = query.filter(Analysis.owner_id == user.id)
    if media_type in {"image", "video"}:
        query = query.filter(Analysis.media_type == media_type)
    if band:
        query = query.filter(Analysis.likelihood_band == band)
    if status_filter:
        query = query.filter(Analysis.status == status_filter)
    if q:
        query = query.filter(Analysis.title.ilike(f"%{q.strip()}%"))

    total = query.count()
    items = query.order_by(Analysis.created_at.desc()).offset(offset).limit(limit).all()
    media_map = {
        m.id: m
        for m in db.query(MediaAsset).filter(MediaAsset.id.in_([a.media_id for a in items] or [""])).all()
    }
    return {
        "total": total,
        "items": [serialize_analysis_summary(a, media_map.get(a.media_id)) for a in items],
    }


@router.get("/{analysis_id}")
def get_analysis(
    analysis_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    anl = _load_accessible(db, analysis_id, user)
    media = db.query(MediaAsset).filter(MediaAsset.id == anl.media_id).first()
    data = serialize_analysis_summary(anl, media)
    data["artifacts"] = artifact_url_map(anl)
    data["metadata_signals"] = anl.metadata_signals or {}
    return data


@router.get("/{analysis_id}/status")
def get_analysis_status(
    analysis_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    anl = _load_accessible(db, analysis_id, user)
    return {
        "analysis_id": anl.id,
        "status": anl.status,
        "progress_pct": anl.progress_pct,
        "message": anl.status_message,
        "error_message": anl.error_message,
    }


@router.post("/{analysis_id}/reanalyze", status_code=202)
def reanalyze(
    analysis_id: str,
    payload: ReanalyzeRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    anl = _load_accessible(db, analysis_id, user)
    anl.model_profile = payload.model_profile if payload.model_profile in {"balanced", "strict"} else "balanced"
    anl.status = "queued"
    anl.progress_pct = 5
    anl.status_message = "Re-queued for forensic analysis."
    anl.error_message = None
    db.commit()
    dispatch_analysis(anl.id)
    log_audit(db, user.email, "analysis.reanalyze", "analysis", anl.id)
    return {"analysis_id": anl.id, "status": "queued"}


@router.get("/{analysis_id}/artifacts/{filename}")
def get_artifact_file(
    analysis_id: str,
    filename: str,
    db: Session = Depends(get_db),
) -> FileResponse:
    anl = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    if not anl or not anl.artifacts_dir:
        raise HTTPException(status_code=404, detail="Artifact not found.")
    if "/" in filename or "\\" in filename or ".." in filename:
        raise HTTPException(status_code=400, detail="Invalid artifact filename.")
    path = storage_service.get_full_path(f"{anl.artifacts_dir}/{filename}")
    if not path.exists():
        raise HTTPException(status_code=404, detail="Artifact file missing.")
    return FileResponse(path, media_type="image/png")


@router.delete("/{analysis_id}")
def delete_analysis(
    analysis_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    anl = _load_accessible(db, analysis_id, user)
    storage_service.delete_path(anl.artifacts_dir)
    db.delete(anl)
    db.commit()
    log_audit(db, user.email, "analysis.delete", "analysis", analysis_id)
    return {"status": "deleted", "analysis_id": analysis_id}
