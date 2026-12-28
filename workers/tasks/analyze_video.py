from __future__ import annotations

from workers.celery_app import celery_app


def _run(analysis_id: str) -> dict:
    from app.services.analysis_service import execute_analysis_job
    execute_analysis_job(analysis_id)
    return {"analysis_id": analysis_id, "status": "completed"}


if celery_app is not None:
    @celery_app.task(name="deeptrace.analyze_video")
    def analyze_video_task(analysis_id: str) -> dict:
        return _run(analysis_id)
else:
    def analyze_video_task(analysis_id: str) -> dict:
        return _run(analysis_id)
