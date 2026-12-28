from __future__ import annotations

from fastapi import APIRouter

from . import admin, analyses, api_keys, auth, forensics, media, models_info, reports, shared_reports, users, webhooks, ws

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(media.router)
api_router.include_router(analyses.router)
api_router.include_router(forensics.router)
api_router.include_router(reports.router)
api_router.include_router(shared_reports.router)
api_router.include_router(models_info.router)
api_router.include_router(users.router)
api_router.include_router(api_keys.router)
api_router.include_router(webhooks.router)
api_router.include_router(ws.router)
api_router.include_router(admin.router)
