from __future__ import annotations

import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse

from app.api.health import router as health_router
from app.api.v1.router import api_router
from app.core.config import REPO_ROOT, settings
from app.core.logging import logger
from app.core.rate_limit import rate_limiter
from app.db.base import Base
import app.db.models  # noqa: F401
from app.db.session import SessionLocal, engine

ML_DIR = str(REPO_ROOT / "ml")
if ML_DIR not in sys.path:
    sys.path.insert(0, ML_DIR)
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def _sync_model_registry() -> None:
    from deeptrace_ml.models.registry import ModelRegistry
    from app.db.models.model_entry import ModelRegistryEntry

    registry = ModelRegistry(weights_dir=settings.ML_WEIGHTS_DIR)
    with SessionLocal() as db:
        for item in registry.list_models():
            existing = db.query(ModelRegistryEntry).filter(ModelRegistryEntry.id == item["id"]).first()
            if not existing:
                db.add(
                    ModelRegistryEntry(
                        id=item["id"],
                        name=item["name"],
                        architecture=item["architecture"],
                        version=item["version"],
                        status=item["status"],
                        runtime_mode=item["runtime_mode"],
                        checkpoint_found=item["checkpoint_found"],
                        weight=item["default_weight"],
                        calibration_threshold=0.55,
                        modalities=item["modalities"],
                        known_limitations=item["known_limitations"],
                    )
                )
            else:
                existing.weight = item["default_weight"]
                existing.architecture = item["architecture"]
                existing.runtime_mode = item["runtime_mode"]
                existing.checkpoint_found = item["checkpoint_found"]
        db.commit()


def _maybe_seed_demo() -> None:
    if not settings.AUTO_SEED_DEMO:
        return
    try:
        from app.db.models.analysis import Analysis
        with SessionLocal() as db:
            if db.query(Analysis).count() > 0:
                return
        logger.info("AUTO_SEED_DEMO enabled on empty database — seeding demo forensic analyses...")
        from scripts.seed_demo_analyses import seed
        seed()
    except Exception:
        logger.exception("Auto-seed failed; continuing startup without demo data.")


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    _sync_model_registry()
    _maybe_seed_demo()
    yield


app = FastAPI(
    title="DeepTrace AI Forensics API",
    description=(
        "Multimodal Deepfake & AI-Generated Media Forensics Platform. "
        "Provides probabilistic assessments, confidence intervals, and explainable visual evidence."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    if request.url.path.startswith("/api/"):
        ip = request.client.host if request.client else "unknown"
        if not rate_limiter.allow(ip):
            return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded. Please retry shortly."})
    return await call_next(request)


app.include_router(health_router)
app.include_router(api_router)


# ---- Production Single-Container Frontend SPA Serving ----
FRONTEND_DIST = (REPO_ROOT / "frontend" / "dist").resolve()

if FRONTEND_DIST.exists() and (FRONTEND_DIST / "index.html").exists():
    @app.get("/{full_path:path}", include_in_schema=False)
    async def serve_spa(full_path: str):
        if full_path.startswith(("api/", "docs", "redoc", "openapi.json")):
            raise HTTPException(status_code=404, detail="Not found")
        candidate = (FRONTEND_DIST / full_path).resolve()
        if full_path and str(candidate).startswith(str(FRONTEND_DIST)) and candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(FRONTEND_DIST / "index.html", media_type="text/html")
