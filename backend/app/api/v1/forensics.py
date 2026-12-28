from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models.analysis import Analysis
from app.db.models.face_artifact import FaceArtifact
from app.db.models.feedback import AnalysisFeedback
from app.db.models.frame_score import FrameScore
from app.db.models.media import MediaAsset
from app.db.models.region_finding import RegionFinding
from app.db.models.user import User
from app.db.session import get_db
from app.schemas.feedback import FeedbackRequest
from app.services.analysis_service import artifact_url_map, serialize_analysis_summary
from app.services.audit_service import log_audit
from app.services.metadata_service import build_metadata_response

router = APIRouter(prefix="/analyses/{analysis_id}", tags=["forensics"])


def _load(db: Session, analysis_id: str, user: User) -> Analysis:
    anl = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    if not anl or (anl.owner_id != user.id and user.role != "admin"):
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return anl


@router.get("/visual-forensics")
def visual_forensics(analysis_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    anl = _load(db, analysis_id, user)
    regions = db.query(RegionFinding).filter(RegionFinding.analysis_id == anl.id).order_by(RegionFinding.score.desc()).all()
    return {
        "analysis_id": anl.id,
        "media_type": anl.media_type,
        "overlays": artifact_url_map(anl),
        "regions": [
            {
                "id": r.id,
                "label": r.label,
                "artifact_type": r.artifact_type,
                "x": r.x,
                "y": r.y,
                "width": r.width,
                "height": r.height,
                "score": r.score,
                "frame_index": r.frame_index,
                "timestamp_sec": r.timestamp_sec,
                "explanation": r.explanation,
            }
            for r in regions
        ],
    }


@router.get("/regions")
def regions(analysis_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    anl = _load(db, analysis_id, user)
    rows = db.query(RegionFinding).filter(RegionFinding.analysis_id == anl.id).order_by(RegionFinding.score.desc()).all()
    return {
        "analysis_id": anl.id,
        "items": [
            {
                "id": r.id,
                "label": r.label,
                "artifact_type": r.artifact_type,
                "x": r.x,
                "y": r.y,
                "width": r.width,
                "height": r.height,
                "score": r.score,
                "frame_index": r.frame_index,
                "timestamp_sec": r.timestamp_sec,
                "explanation": r.explanation,
            }
            for r in rows
        ],
    }


@router.get("/faces")
def faces(analysis_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    anl = _load(db, analysis_id, user)
    rows = db.query(FaceArtifact).filter(FaceArtifact.analysis_id == anl.id).order_by(FaceArtifact.face_index.asc()).all()
    return {
        "analysis_id": anl.id,
        "items": [
            {
                "id": f.id,
                "face_index": f.face_index,
                "x": f.x,
                "y": f.y,
                "width": f.width,
                "height": f.height,
                "manipulation_score": f.manipulation_score,
                "symmetry_score": f.symmetry_score,
                "sharpness_ratio": f.sharpness_ratio,
                "color_mismatch_score": f.color_mismatch_score,
                "blink_anomaly_flag": f.blink_anomaly_flag,
                "lip_sync_variance": f.lip_sync_variance,
                "landmark_drift": f.landmark_drift,
                "crop_url": f"/api/v1/analyses/{anl.id}/artifacts/{f.crop_filename}" if f.crop_filename else None,
                "notes": f.notes,
            }
            for f in rows
        ],
    }


@router.get("/timeline")
def timeline(analysis_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    anl = _load(db, analysis_id, user)
    rows = db.query(FrameScore).filter(FrameScore.analysis_id == anl.id).order_by(FrameScore.frame_index.asc()).all()
    return {
        "analysis_id": anl.id,
        "media_type": anl.media_type,
        "items": [
            {
                "frame_index": r.frame_index,
                "timestamp_sec": r.timestamp_sec,
                "score": r.score,
                "smoothed_score": r.smoothed_score,
                "cnn_score": r.cnn_score,
                "vit_score": r.vit_score,
                "temporal_diff": r.temporal_diff,
                "flagged": r.flagged,
            }
            for r in rows
        ],
    }


@router.get("/metadata")
def metadata(analysis_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    anl = _load(db, analysis_id, user)
    media = db.query(MediaAsset).filter(MediaAsset.id == anl.media_id).first()
    return build_metadata_response(anl, media)


@router.get("/models")
def models_breakdown(analysis_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    anl = _load(db, analysis_id, user)
    return {
        "analysis_id": anl.id,
        "manipulation_likelihood": anl.manipulation_likelihood,
        "confidence_interval_95": [anl.ci_low, anl.ci_high],
        "model_disagreement": anl.model_disagreement,
        "disagreement_index": anl.disagreement_index,
        "runtime_mode": anl.runtime_mode,
        "models": anl.model_breakdown or {},
        "disclaimer": anl.disclaimer,
    }


@router.get("/compare")
def compare(
    analysis_id: str,
    other_id: str = Query(..., alias="with"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    left = _load(db, analysis_id, user)
    right = _load(db, other_id, user)
    lm = db.query(MediaAsset).filter(MediaAsset.id == left.media_id).first()
    rm = db.query(MediaAsset).filter(MediaAsset.id == right.media_id).first()
    l_score = left.manipulation_likelihood or 0.0
    r_score = right.manipulation_likelihood or 0.0
    return {
        "left": {**serialize_analysis_summary(left, lm), "artifacts": artifact_url_map(left)},
        "right": {**serialize_analysis_summary(right, rm), "artifacts": artifact_url_map(right)},
        "delta": {
            "likelihood_diff": round(l_score - r_score, 4),
            "absolute_diff": round(abs(l_score - r_score), 4),
            "same_band": left.likelihood_band == right.likelihood_band,
        },
    }


@router.get("/feedback")
def list_feedback(analysis_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    anl = _load(db, analysis_id, user)
    rows = (
        db.query(AnalysisFeedback)
        .filter(AnalysisFeedback.analysis_id == anl.id)
        .order_by(AnalysisFeedback.created_at.desc())
        .all()
    )
    return {
        "items": [
            {
                "id": r.id,
                "category": r.category,
                "notes": r.notes,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ]
    }


@router.post("/feedback", status_code=201)
def add_feedback(
    analysis_id: str,
    payload: FeedbackRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    anl = _load(db, analysis_id, user)
    fb = AnalysisFeedback(analysis_id=anl.id, user_id=user.id, category=payload.category, notes=payload.notes.strip())
    db.add(fb)
    db.commit()
    db.refresh(fb)
    log_audit(db, user.email, "analysis.feedback", "analysis", anl.id, {"category": fb.category})
    return {"id": fb.id, "category": fb.category, "notes": fb.notes, "created_at": fb.created_at.isoformat()}
