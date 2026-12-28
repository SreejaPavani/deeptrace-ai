"""Seed DeepTrace AI with realistic demo users, real studio portrait & video, PDF reports, and audit logs."""
from __future__ import annotations

import io
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "backend"))
sys.path.insert(0, str(REPO_ROOT / "ml"))

from app.core.security import generate_api_key, hash_password
from app.db.base import Base
import app.db.models  # noqa: F401
from app.db.models.analysis import Analysis
from app.db.models.api_key import ApiKey
from app.db.models.audit_log import AuditLog
from app.db.models.feedback import AnalysisFeedback
from app.db.models.model_entry import ModelRegistryEntry
from app.db.models.share_link import ShareLink
from app.db.models.user import User
from app.db.models.webhook import Webhook
from app.db.session import SessionLocal, engine
from app.services.analysis_service import create_analysis_record, execute_analysis_job
from app.services.media_service import save_uploaded_media
from app.services.report_service import create_forensic_report
from deeptrace_ml.models.registry import ModelRegistry
from deeptrace_ml.preprocessing.face_detector import detect_faces

PORTRAIT_ASSET = REPO_ROOT / "scripts" / "assets" / "demo_portrait.jpg"


def _load_base_portrait(target_w: int = 960, target_h: int = 640) -> np.ndarray:
    """Load the bundled photorealistic studio portrait (or synthesize a fallback)."""
    if PORTRAIT_ASSET.exists():
        with Image.open(PORTRAIT_ASSET) as pil_img:
            img = pil_img.convert("RGB")
            img = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
            return np.asarray(img, dtype=np.uint8)

    # Procedural fallback only if asset missing
    img = Image.new("RGB", (target_w, target_h), (195, 190, 182))
    draw = ImageDraw.Draw(img)
    cx, cy = target_w // 2, int(target_h * 0.42)
    draw.ellipse([cx - 105, cy - 135, cx + 105, cy + 120], fill=(196, 152, 126))
    return np.asarray(img.filter(ImageFilter.GaussianBlur(radius=1)), dtype=np.uint8)


def _encode_jpeg(arr: np.ndarray, quality: int = 92) -> bytes:
    buf = io.BytesIO()
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(buf, format="JPEG", quality=quality)
    return buf.getvalue()


def _build_portrait_variant(variant: str) -> bytes:
    base = _load_base_portrait(960, 640)
    if variant == "clean":
        return _encode_jpeg(base, quality=94)

    arr = base.astype(np.float32)
    if variant == "moderate":
        # Simulate social-media recompression + gentle denoise softening
        soft = cv2.bilateralFilter(base, d=7, sigmaColor=35, sigmaSpace=35)
        return _encode_jpeg(soft, quality=52)

    # "elevated": apply realistic localized face-region edit inside detected face oval
    # so Grad-CAM, ViT Attention, ELA, and FFT highlight the actual facial zone clearly
    faces = detect_faces(base)
    if faces:
        x, y, w, h = faces[0]["px_box"]
    else:
        h, w = 260, 220
        x, y = (base.shape[1] - w) // 2, int(base.shape[0] * 0.16)

    cx, cy = x + w // 2, y + h // 2
    yy, xx = np.ogrid[: base.shape[0], : base.shape[1]]
    ell = ((xx - cx) / max(w * 0.48, 1.0)) ** 2 + ((yy - cy) / max(h * 0.56, 1.0)) ** 2
    mask = np.clip((1.0 - ell) * 3.0, 0.0, 1.0).astype(np.float32)
    mask = cv2.GaussianBlur(mask, (25, 25), 0)[:, :, None]

    # Edited patch: over-smoothed texture + slight warm/cool shift + subtle upsampling grid
    edited = cv2.GaussianBlur(arr, (9, 9), 0)
    edited[:, :, 0] = np.clip(edited[:, :, 0] * 1.09 + 6, 0, 255)
    edited[:, :, 2] = np.clip(edited[:, :, 2] * 0.88, 0, 255)
    grid = np.zeros((arr.shape[0], arr.shape[1]), dtype=np.float32)
    grid[::4, :] = 10.0
    grid[:, ::4] += 7.0
    edited = np.clip(edited + grid[:, :, None], 0, 255)

    blended = arr * (1.0 - mask) + edited * mask
    return _encode_jpeg(blended, quality=88)


def _generate_demo_video() -> bytes:
    """Create a real playable MP4 clip from the studio portrait with subtle motion & mid-clip anomaly."""
    tmp_path = REPO_ROOT / "backend" / "data" / "_seed_clip.mp4"
    tmp_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = 640, 426
    fps = 12
    total_frames = 36
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(tmp_path), fourcc, fps, (w, h))

    base_rgb = _load_base_portrait(w, h)
    base_bgr = cv2.cvtColor(base_rgb, cv2.COLOR_RGB2BGR)
    faces = detect_faces(base_rgb)
    if faces:
        fx, fy, fw, fh = faces[0]["px_box"]
    else:
        fx, fy, fw, fh = 220, 70, 200, 210

    for i in range(total_frames):
        frame = base_bgr.copy()
        dx = int(np.sin(i * 0.25) * 6)
        dy = int(np.cos(i * 0.18) * 3)
        M = np.float32([[1, 0, dx], [0, 1, dy]])
        frame = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)

        # Inject subtle mid-clip facial texture/color flicker across frames 14..22
        if 14 <= i <= 22:
            x0, y0 = max(0, fx + dx), max(0, fy + dy)
            x1, y1 = min(w, x0 + fw), min(h, y0 + fh)
            roi = frame[y0:y1, x0:x1].astype(np.float32)
            roi = cv2.GaussianBlur(roi, (9, 9), 0)
            if i % 2 == 0:
                roi[:, :, 2] = np.clip(roi[:, :, 2] * 1.15 + 10, 0, 255)
            else:
                roi[:, :, 0] = np.clip(roi[:, :, 0] * 1.12 + 8, 0, 255)
            frame[y0:y1, x0:x1] = roi.astype(np.uint8)
        writer.write(frame)

    writer.release()
    data = tmp_path.read_bytes()
    tmp_path.unlink(missing_ok=True)
    return data


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        # 1. Sync Model Registry (always keeps weights summing to 100%)
        reg = ModelRegistry()
        for item in reg.list_models():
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
        db.commit()

        # 2. Demo Users
        analyst = db.query(User).filter(User.email == "analyst@deeptrace.ai").first()
        if not analyst:
            analyst = User(
                email="analyst@deeptrace.ai",
                full_name="Priya Nair",
                organization="DeepTrace AI Forensics Lab",
                password_hash=hash_password("DeepTrace!2026"),
                role="admin",
                is_verified=True,
                retention_days=30,
            )
            db.add(analyst)
            db.commit()
            db.refresh(analyst)

        reviewer = db.query(User).filter(User.email == "reviewer@deeptrace.ai").first()
        if not reviewer:
            reviewer = User(
                email="reviewer@deeptrace.ai",
                full_name="Alex Rivera",
                organization="Trust & Safety Team",
                password_hash=hash_password("Reviewer!2026"),
                role="analyst",
                is_verified=True,
                retention_days=14,
            )
            db.add(reviewer)
            db.commit()

        if db.query(Analysis).count() > 0:
            print("Database already contains seeded analyses. Skipping duplicate seed.")
            return

        # 3. Seed & Run Real Pipeline on 3 Realistic Portraits + 1 Video
        samples = [
            ("studio_press_headshot.jpg", "image/jpeg", _build_portrait_variant("clean"), "Studio Press Headshot — Control Sample", "balanced"),
            ("social_profile_recompressed.jpg", "image/jpeg", _build_portrait_variant("moderate"), "Social Profile Upload — Recompressed Check", "balanced"),
            ("executive_portrait_suspect.jpg", "image/jpeg", _build_portrait_variant("elevated"), "Portrait Face-Region Audit — Splice Demo", "strict"),
            ("keynote_statement_clip.mp4", "video/mp4", _generate_demo_video(), "Keynote Statement Clip — Temporal Audit", "balanced"),
        ]

        created_analyses: list[Analysis] = []
        for fname, mime, raw, title, profile in samples:
            media = save_uploaded_media(db, analyst, fname, mime, raw)
            anl = create_analysis_record(db, analyst.id, media, title=title, model_profile=profile)
            execute_analysis_job(anl.id)
            db.refresh(anl)
            created_analyses.append(anl)
            print(f"Seeded {anl.id}: {title} -> likelihood={anl.manipulation_likelihood} ({anl.likelihood_band})")

        # 4. Generate PDF Reports + Shared Demo Link
        for anl in created_analyses[:3]:
            rpt = create_forensic_report(db, analyst.id, anl, title=f"Forensic Report — {anl.title}", include_heatmaps=True)
            if anl is created_analyses[2]:
                share = ShareLink(
                    report_id=rpt.id,
                    token="demo-forensic-report-2026",
                    expires_at=datetime.now(timezone.utc) + timedelta(days=365),
                )
                db.add(share)
                db.commit()

        # 5. Analyst Feedback, API Key, Webhook, Audit Logs
        db.add(
            AnalysisFeedback(
                analysis_id=created_analyses[2].id,
                user_id=analyst.id,
                category="corroboration_needed",
                notes="Localized smoothing, chroma mismatch, and periodic high-frequency cues detected on the facial region. Recommend obtaining original camera RAW before making any determination.",
            )
        )
        _, prefix, hashed = generate_api_key()
        db.add(ApiKey(owner_id=analyst.id, name="CI Media Screening Key", key_prefix=prefix, key_hash=hashed))
        db.add(Webhook(owner_id=analyst.id, url="https://hooks.deeptrace.ai/events", events=["analysis.completed"]))
        db.add(AuditLog(actor_email=analyst.email, action="seed.bootstrap", resource_type="system", details={"seeded_analyses": len(created_analyses)}))
        db.commit()
        print("Seeding complete!")
        print("Demo Admin Login: analyst@deeptrace.ai / DeepTrace!2026")
        print("Demo Analyst Login: reviewer@deeptrace.ai / Reviewer!2026")


if __name__ == "__main__":
    seed()
