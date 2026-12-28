"""Seed DeepTrace AI with realistic demo users, real analyzed images & video, PDF reports, and audit logs."""
from __future__ import annotations

import hashlib
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "backend"))
sys.path.insert(0, str(REPO_ROOT / "ml"))

from app.core.security import generate_api_key, generate_share_token, hash_password
from app.db.base import Base
import app.db.models  # noqa: F401
from app.db.models.analysis import Analysis
from app.db.models.api_key import ApiKey
from app.db.models.audit_log import AuditLog
from app.db.models.feedback import AnalysisFeedback
from app.db.models.media import MediaAsset
from app.db.models.model_entry import ModelRegistryEntry
from app.db.models.report import ForensicReport
from app.db.models.share_link import ShareLink
from app.db.models.user import User
from app.db.models.webhook import Webhook
from app.db.session import SessionLocal, engine
from app.services.analysis_service import create_analysis_record, execute_analysis_job
from app.services.media_service import save_uploaded_media
from app.services.report_service import create_forensic_report
from deeptrace_ml.models.registry import ModelRegistry


def _draw_synthetic_portrait(variant: str) -> bytes:
    """Create crisp studio portrait-style test image with realistic lighting & optional splice cue."""
    w, h = 768, 512
    img = Image.new("RGB", (w, h), (22, 32, 48))
    draw = ImageDraw.Draw(img)

    # Background gradient
    for y in range(h):
        t = y / h
        if variant == "clean":
            col = (int(28 + 20 * t), int(48 + 30 * t), int(64 + 34 * t))
        elif variant == "elevated":
            col = (int(34 + 35 * t), int(28 + 20 * t), int(58 + 32 * t))
        else:
            col = (int(30 + 25 * t), int(42 + 24 * t), int(54 + 28 * t))
        draw.line([(0, y), (w, y)], fill=col)

    # Subtle background grid/bokeh
    rng = np.random.default_rng({"clean": 11, "moderate": 22, "elevated": 33}[variant])
    for _ in range(18):
        bx = int(rng.integers(20, w - 20))
        by = int(rng.integers(20, h - 20))
        r = int(rng.integers(18, 62))
        c = tuple(int(v) for v in rng.integers(55, 115, size=3))
        draw.ellipse([bx - r, by - r, bx + r, by + r], fill=c)
    img = img.filter(ImageFilter.GaussianBlur(radius=12))
    draw = ImageDraw.Draw(img)

    # Shoulders / torso
    cx, cy = w // 2, 235
    draw.ellipse([cx - 175, 345, cx + 175, 650], fill=(38, 52, 74))
    draw.polygon([(cx - 48, 350), (cx + 48, 350), (cx, 445)], fill=(215, 224, 235))

    # Neck & head
    skin = (214, 174, 148) if variant != "elevated" else (222, 168, 138)
    draw.rectangle([cx - 34, 305, cx + 34, 378], fill=(192, 152, 128))
    draw.ellipse([cx - 88, cy - 118, cx + 88, cy + 96], fill=skin)

    # Hair silhouette
    hair = (36, 28, 26) if variant != "moderate" else (58, 42, 34)
    draw.pieslice([cx - 94, cy - 132, cx + 94, cy + 20], 180, 360, fill=hair)
    draw.ellipse([cx - 92, cy - 120, cx - 64, cy - 10], fill=hair)
    draw.ellipse([cx + 64, cy - 120, cx + 92, cy - 10], fill=hair)

    # Eyes, brows, nose, mouth
    draw.ellipse([cx - 46, cy - 28, cx - 18, cy - 10], fill=(242, 244, 246))
    draw.ellipse([cx + 18, cy - 28, cx + 46, cy - 10], fill=(242, 244, 246))
    draw.ellipse([cx - 37, cy - 26, cx - 25, cy - 12], fill=(38, 48, 60))
    draw.ellipse([cx + 25, cy - 26, cx + 37, cy - 12], fill=(38, 48, 60))
    draw.line([(cx - 50, cy - 38), (cx - 16, cy - 42)], fill=hair, width=5)
    draw.line([(cx + 16, cy - 42), (cx + 50, cy - 38)], fill=hair, width=5)
    draw.line([(cx, cy - 10), (cx - 4, cy + 26), (cx + 8, cy + 30)], fill=(176, 136, 112), width=3)
    draw.arc([cx - 28, cy + 38, cx + 28, cy + 68], 10, 170, fill=(164, 88, 86), width=4)

    arr = np.asarray(img, dtype=np.float32)

    # Add natural camera sensor grain
    noise = rng.normal(0, 3.0 if variant == "clean" else 2.2, size=arr.shape)
    arr = np.clip(arr + noise, 0, 255)

    if variant in {"moderate", "elevated"}:
        # Inject realistic localized blending/texture-smoothing & color-shift anomaly in face region
        # to give the real OpenCV/PyTorch analyzers clear differential signals to highlight.
        y0, y1, x0, x1 = cy - 90, cy + 80, cx - 76, cx + 76
        patch = arr[y0:y1, x0:x1].copy()
        if variant == "elevated":
            patch = cv2.GaussianBlur(patch, (13, 13), 0)
            # Subtle chroma shift + synthetic periodic micro-grid
            patch[:, :, 0] = np.clip(patch[:, :, 0] * 1.11 + 8, 0, 255)
            patch[:, :, 2] = np.clip(patch[:, :, 2] * 0.86, 0, 255)
            grid = np.zeros_like(patch[:, :, 0])
            grid[::4, :] = 14.0
            grid[:, ::4] += 10.0
            patch += grid[:, :, None]
        else:
            patch = cv2.GaussianBlur(patch, (7, 7), 0)
            patch[:, :, 0] = np.clip(patch[:, :, 0] * 1.05, 0, 255)
        arr[y0:y1, x0:x1] = np.clip(patch, 0, 255)

    out_path = Path(REPO_ROOT / "backend" / "data" / f"_seed_{variant}.jpg")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr.astype(np.uint8)).save(out_path, format="JPEG", quality=93 if variant == "clean" else 88)
    data = out_path.read_bytes()
    out_path.unlink(missing_ok=True)
    return data


def _generate_demo_video() -> bytes:
    """Create a real playable MP4 clip with subtle motion and localized mid-clip flicker anomalies."""
    tmp_path = REPO_ROOT / "backend" / "data" / "_seed_clip.mp4"
    tmp_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = 640, 360
    fps = 12
    total_frames = 36
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(tmp_path), fourcc, fps, (w, h))

    base_bytes = _draw_synthetic_portrait("clean")
    tmp_img = tmp_path.with_suffix(".jpg")
    tmp_img.write_bytes(base_bytes)
    base_bgr = cv2.resize(cv2.imread(str(tmp_img)), (w, h))
    tmp_img.unlink(missing_ok=True)

    for i in range(total_frames):
        frame = base_bgr.copy()
        # Smooth camera sway
        dx = int(np.sin(i * 0.25) * 6)
        M = np.float32([[1, 0, dx], [0, 1, 0]])
        frame = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REFLECT)
        # Inject synthetic anomaly spike on frames 14..22 (mid-clip)
        if 14 <= i <= 22:
            roi = frame[90:235, 245:395].astype(np.float32)
            roi = cv2.GaussianBlur(roi, (11, 11), 0)
            if i % 2 == 0:
                roi[:, :, 2] = np.clip(roi[:, :, 2] * 1.18 + 12, 0, 255)
            else:
                roi[:, :, 0] = np.clip(roi[:, :, 0] * 1.14 + 10, 0, 255)
            frame[90:235, 245:395] = roi.astype(np.uint8)
        writer.write(frame)

    writer.release()
    data = tmp_path.read_bytes()
    tmp_path.unlink(missing_ok=True)
    return data


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        # 1. Model Registry
        reg = ModelRegistry()
        for item in reg.list_models():
            if not db.query(ModelRegistryEntry).filter(ModelRegistryEntry.id == item["id"]).first():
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

        # Skip media seeding if analyses already exist
        if db.query(Analysis).count() > 0:
            print("Database already contains seeded analyses. Skipping duplicate seed.")
            return

        # 3. Seed & Run Real Pipeline on 3 Images + 1 Video
        samples = [
            ("studio_press_headshot.jpg", "image/jpeg", _draw_synthetic_portrait("clean"), "Studio Press Headshot — Control Sample", "balanced"),
            ("social_profile_recompressed.jpg", "image/jpeg", _draw_synthetic_portrait("moderate"), "Social Profile Upload — Moderate Texture Check", "balanced"),
            ("executive_portrait_suspect.jpg", "image/jpeg", _draw_synthetic_portrait("elevated"), "Executive Portrait — Splice & Grid Audit", "strict"),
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
                notes="Periodic micro-grid and color-temperature mismatch observed in face crop. Recommend obtaining original camera RAW before making editorial determinations.",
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
