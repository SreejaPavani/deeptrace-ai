from __future__ import annotations

import asyncio

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.db.models.analysis import Analysis
from app.db.session import SessionLocal
from app.services.analysis_service import event_hub

router = APIRouter(tags=["websocket"])


@router.websocket("/analyses/{analysis_id}/events")
async def analysis_events(websocket: WebSocket, analysis_id: str) -> None:
    await websocket.accept()
    loop = asyncio.get_running_loop()
    queue = event_hub.subscribe(analysis_id, loop)
    try:
        # Send immediate current snapshot
        with SessionLocal() as db:
            anl = db.query(Analysis).filter(Analysis.id == analysis_id).first()
            if anl:
                await websocket.send_json(
                    {
                        "status": anl.status,
                        "progress_pct": anl.progress_pct,
                        "message": anl.status_message,
                        "likelihood": anl.manipulation_likelihood,
                        "band": anl.likelihood_band,
                    }
                )
                if anl.status in {"completed", "failed"}:
                    return
        while True:
            try:
                msg = await asyncio.wait_for(queue.get(), timeout=20.0)
                await websocket.send_json(msg)
                if msg.get("status") in {"completed", "failed"}:
                    return
            except asyncio.TimeoutError:
                await websocket.send_json({"type": "heartbeat"})
    except WebSocketDisconnect:
        pass
    finally:
        event_hub.unsubscribe(analysis_id, queue)
