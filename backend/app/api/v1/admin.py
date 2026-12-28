from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.core.config import settings
from app.db.models.analysis import Analysis
from app.db.models.audit_log import AuditLog
from app.db.models.model_entry import ModelRegistryEntry
from app.db.models.report import ForensicReport
from app.db.models.user import User
from app.db.session import get_db
from app.schemas.admin import UpdateModelRequest, UpdateUserAdminRequest
from app.services.analysis_service import dispatch_analysis
from app.services.audit_service import log_audit
from app.services.auth_service import serialize_user

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/metrics")
def admin_metrics(_: User = Depends(require_admin), db: Session = Depends(get_db)) -> dict:
    total_analyses = db.query(func.count(Analysis.id)).scalar() or 0
    completed = db.query(func.count(Analysis.id)).filter(Analysis.status == "completed").scalar() or 0
    failed = db.query(func.count(Analysis.id)).filter(Analysis.status == "failed").scalar() or 0
    queued = db.query(func.count(Analysis.id)).filter(Analysis.status.notin_(["completed", "failed"])).scalar() or 0
    avg_ms = db.query(func.avg(Analysis.processing_ms)).filter(Analysis.status == "completed").scalar() or 0
    total_users = db.query(func.count(User.id)).scalar() or 0
    total_reports = db.query(func.count(ForensicReport.id)).scalar() or 0
    return {
        "total_analyses": total_analyses,
        "completed_analyses": completed,
        "failed_analyses": failed,
        "queued_analyses": queued,
        "avg_processing_ms": int(avg_ms),
        "total_users": total_users,
        "total_reports": total_reports,
        "queue_mode": "celery" if settings.USE_CELERY else "local_thread_pool",
        "storage_backend": settings.STORAGE_BACKEND,
    }


@router.get("/jobs")
def admin_jobs(_: User = Depends(require_admin), db: Session = Depends(get_db)) -> dict:
    rows = db.query(Analysis).order_by(Analysis.created_at.desc()).limit(50).all()
    return {
        "items": [
            {
                "id": a.id,
                "title": a.title,
                "media_type": a.media_type,
                "status": a.status,
                "progress_pct": a.progress_pct,
                "processing_ms": a.processing_ms,
                "error_message": a.error_message,
                "created_at": a.created_at.isoformat() if a.created_at else None,
            }
            for a in rows
        ]
    }


@router.post("/jobs/{job_id}/retry")
def retry_job(job_id: str, admin: User = Depends(require_admin), db: Session = Depends(get_db)) -> dict:
    anl = db.query(Analysis).filter(Analysis.id == job_id).first()
    if not anl:
        raise HTTPException(status_code=404, detail="Job not found.")
    anl.status = "queued"
    anl.progress_pct = 5
    anl.error_message = None
    anl.status_message = "Retried by administrator."
    db.commit()
    dispatch_analysis(anl.id)
    log_audit(db, admin.email, "admin.job_retry", "analysis", anl.id)
    return {"status": "queued", "job_id": job_id}


@router.get("/models")
def admin_models(_: User = Depends(require_admin), db: Session = Depends(get_db)) -> dict:
    rows = db.query(ModelRegistryEntry).all()
    return {
        "items": [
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
                "updated_at": m.updated_at.isoformat() if m.updated_at else None,
            }
            for m in rows
        ]
    }


@router.patch("/models/{model_id}")
def update_model(
    model_id: str,
    payload: UpdateModelRequest,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> dict:
    m = db.query(ModelRegistryEntry).filter(ModelRegistryEntry.id == model_id).first()
    if not m:
        raise HTTPException(status_code=404, detail="Model not found.")
    if payload.status in {"active", "canary", "paused"}:
        m.status = payload.status
    if payload.weight is not None:
        m.weight = max(0.0, min(payload.weight, 1.0))
    if payload.calibration_threshold is not None:
        m.calibration_threshold = max(0.05, min(payload.calibration_threshold, 0.95))
    m.updated_at = datetime.now(timezone.utc)
    db.commit()
    log_audit(db, admin.email, "admin.model_update", "model", model_id, payload.model_dump(exclude_none=True))
    return {"id": m.id, "status": m.status, "weight": m.weight, "calibration_threshold": m.calibration_threshold}


@router.get("/audit-logs")
def audit_logs(_: User = Depends(require_admin), db: Session = Depends(get_db)) -> dict:
    rows = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(100).all()
    return {
        "items": [
            {
                "id": l.id,
                "actor_email": l.actor_email,
                "action": l.action,
                "resource_type": l.resource_type,
                "resource_id": l.resource_id,
                "details": l.details,
                "created_at": l.created_at.isoformat() if l.created_at else None,
            }
            for l in rows
        ]
    }


@router.get("/users")
def list_users(_: User = Depends(require_admin), db: Session = Depends(get_db)) -> dict:
    rows = db.query(User).order_by(User.created_at.desc()).all()
    return {"items": [{**serialize_user(u), "is_active": u.is_active} for u in rows]}


@router.patch("/users/{user_id}")
def update_user_admin(
    user_id: str,
    payload: UpdateUserAdminRequest,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> dict:
    u = db.query(User).filter(User.id == user_id).first()
    if not u:
        raise HTTPException(status_code=404, detail="User not found.")
    if payload.role in {"analyst", "admin"}:
        u.role = payload.role
    if payload.is_active is not None:
        u.is_active = payload.is_active
    db.commit()
    log_audit(db, admin.email, "admin.user_update", "user", u.id, payload.model_dump(exclude_none=True))
    return {**serialize_user(u), "is_active": u.is_active}
