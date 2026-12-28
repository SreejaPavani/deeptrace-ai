from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.security import generate_share_token
from app.db.models.analysis import Analysis
from app.db.models.report import ForensicReport
from app.db.models.share_link import ShareLink
from app.db.models.user import User
from app.db.session import get_db
from app.schemas.report import CreateReportRequest, CreateShareLinkRequest
from app.services.audit_service import log_audit
from app.services.report_service import create_forensic_report, render_report_pdf
from app.services.storage_service import storage_service

router = APIRouter(tags=["reports"])


def _serialize_report(report: ForensicReport, db: Session) -> dict:
    shares = (
        db.query(ShareLink)
        .filter(ShareLink.report_id == report.id, ShareLink.is_revoked.is_(False))
        .all()
    )
    return {
        "id": report.id,
        "analysis_id": report.analysis_id,
        "title": report.title,
        "summary": report.summary_json,
        "pdf_url": f"/api/v1/reports/{report.id}/download?format=pdf",
        "json_url": f"/api/v1/reports/{report.id}/download?format=json",
        "share_links": [
            {
                "id": s.id,
                "token": s.token,
                "share_url": f"/shared/reports/{s.token}",
                "expires_at": s.expires_at.isoformat(),
                "is_revoked": s.is_revoked,
            }
            for s in shares
        ],
        "created_at": report.created_at.isoformat() if report.created_at else None,
    }


@router.post("/analyses/{analysis_id}/reports", status_code=201)
def generate_report(
    analysis_id: str,
    payload: CreateReportRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    anl = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    if not anl or (anl.owner_id != user.id and user.role != "admin"):
        raise HTTPException(status_code=404, detail="Analysis not found.")
    report = create_forensic_report(db, user.id, anl, title=payload.title, include_heatmaps=payload.include_heatmaps)
    log_audit(db, user.email, "report.create", "report", report.id, {"analysis_id": anl.id})
    return _serialize_report(report, db)


@router.get("/reports")
def list_reports(
    analysis_id: str | None = Query(default=None),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    q = db.query(ForensicReport)
    if user.role != "admin":
        q = q.filter(ForensicReport.owner_id == user.id)
    if analysis_id:
        q = q.filter(ForensicReport.analysis_id == analysis_id)
    rows = q.order_by(ForensicReport.created_at.desc()).all()
    return {"items": [_serialize_report(r, db) for r in rows]}


@router.get("/reports/{report_id}")
def get_report(report_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    report = db.query(ForensicReport).filter(ForensicReport.id == report_id).first()
    if not report or (report.owner_id != user.id and user.role != "admin"):
        raise HTTPException(status_code=404, detail="Report not found.")
    return _serialize_report(report, db)


@router.get("/reports/{report_id}/download")
def download_report(
    report_id: str,
    format: str = Query(default="pdf"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = db.query(ForensicReport).filter(ForensicReport.id == report_id).first()
    if not report or (report.owner_id != user.id and user.role != "admin"):
        raise HTTPException(status_code=404, detail="Report not found.")
    if format.lower() == "json":
        log_audit(db, user.email, "report.download_json", "report", report.id)
        return JSONResponse(
            content=report.summary_json,
            headers={"Content-Disposition": f'attachment; filename="{report.id}.json"'},
        )
    if not report.pdf_path or not storage_service.get_full_path(report.pdf_path).exists():
        render_report_pdf(db, report)
    pdf_full = storage_service.get_full_path(report.pdf_path)
    log_audit(db, user.email, "report.download_pdf", "report", report.id)
    return FileResponse(pdf_full, media_type="application/pdf", filename=f"{report.id}.pdf")


@router.post("/reports/{report_id}/share", status_code=201)
def create_share_link(
    report_id: str,
    payload: CreateShareLinkRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    report = db.query(ForensicReport).filter(ForensicReport.id == report_id).first()
    if not report or (report.owner_id != user.id and user.role != "admin"):
        raise HTTPException(status_code=404, detail="Report not found.")
    token = generate_share_token()
    expires = datetime.now(timezone.utc) + timedelta(hours=max(1, min(payload.expires_in_hours, 720)))
    share = ShareLink(report_id=report.id, token=token, expires_at=expires)
    db.add(share)
    db.commit()
    db.refresh(share)
    log_audit(db, user.email, "report.share", "report", report.id, {"share_id": share.id})
    return {
        "id": share.id,
        "token": share.token,
        "share_url": f"/shared/reports/{share.token}",
        "expires_at": share.expires_at.isoformat(),
    }


@router.delete("/reports/{report_id}/share/{share_id}")
def revoke_share_link(
    report_id: str,
    share_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    report = db.query(ForensicReport).filter(ForensicReport.id == report_id).first()
    if not report or (report.owner_id != user.id and user.role != "admin"):
        raise HTTPException(status_code=404, detail="Report not found.")
    share = db.query(ShareLink).filter(ShareLink.id == share_id, ShareLink.report_id == report.id).first()
    if not share:
        raise HTTPException(status_code=404, detail="Share link not found.")
    share.is_revoked = True
    db.commit()
    log_audit(db, user.email, "report.revoke_share", "report", report.id, {"share_id": share.id})
    return {"status": "revoked", "share_id": share.id}
