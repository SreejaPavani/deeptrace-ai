from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.models.analysis import Analysis
from app.db.models.report import ForensicReport
from app.db.models.share_link import ShareLink
from app.db.session import get_db
from app.services.analysis_service import artifact_url_map
from app.utils.disclaimers import STANDARD_DISCLAIMER

router = APIRouter(prefix="/shared/reports", tags=["shared"])


@router.get("/{share_token}")
def get_shared_report(share_token: str, db: Session = Depends(get_db)) -> dict:
    share = db.query(ShareLink).filter(ShareLink.token == share_token).first()
    if not share or share.is_revoked:
        raise HTTPException(status_code=404, detail="Shared report link not found or revoked.")
    expires = share.expires_at
    if expires.tzinfo is None:
        expires = expires.replace(tzinfo=timezone.utc)
    if expires < datetime.now(timezone.utc):
        raise HTTPException(status_code=410, detail="Shared report link has expired.")

    report = db.query(ForensicReport).filter(ForensicReport.id == share.report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report no longer exists.")
    anl = db.query(Analysis).filter(Analysis.id == report.analysis_id).first()
    return {
        "report_id": report.id,
        "title": report.title,
        "created_at": report.created_at.isoformat() if report.created_at else None,
        "expires_at": expires.isoformat(),
        "report": report.summary_json,
        "artifacts": artifact_url_map(anl) if anl else {},
        "disclaimer": STANDARD_DISCLAIMER,
    }
