from __future__ import annotations

from workers.celery_app import celery_app


def _run(report_id: str) -> dict:
    from app.db.models.report import ForensicReport
    from app.db.session import SessionLocal
    from app.services.report_service import render_report_pdf
    with SessionLocal() as db:
        report = db.query(ForensicReport).filter(ForensicReport.id == report_id).first()
        if report:
            render_report_pdf(db, report)
    return {"report_id": report_id, "status": "ready"}


if celery_app is not None:
    @celery_app.task(name="deeptrace.generate_report")
    def generate_report_task(report_id: str) -> dict:
        return _run(report_id)
else:
    def generate_report_task(report_id: str) -> dict:
        return _run(report_id)
