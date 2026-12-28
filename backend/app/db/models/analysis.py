from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Analysis(Base):
    __tablename__ = "analyses"

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=lambda: f"anl_{uuid.uuid4().hex[:12]}")
    owner_id: Mapped[str] = mapped_column(String(40), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    media_id: Mapped[str] = mapped_column(String(40), ForeignKey("media_assets.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    media_type: Mapped[str] = mapped_column(String(16), nullable=False)
    model_profile: Mapped[str] = mapped_column(String(32), default="balanced")
    status: Mapped[str] = mapped_column(String(32), default="queued", index=True)
    progress_pct: Mapped[int] = mapped_column(Integer, default=0)
    status_message: Mapped[str] = mapped_column(String(255), default="Queued for analysis.")
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    manipulation_likelihood: Mapped[float | None] = mapped_column(Float, nullable=True)
    ci_low: Mapped[float | None] = mapped_column(Float, nullable=True)
    ci_high: Mapped[float | None] = mapped_column(Float, nullable=True)
    likelihood_band: Mapped[str | None] = mapped_column(String(40), nullable=True, index=True)
    model_disagreement: Mapped[str | None] = mapped_column(String(24), nullable=True)
    disagreement_index: Mapped[float | None] = mapped_column(Float, nullable=True)
    runtime_mode: Mapped[str] = mapped_column(String(64), default="signal_calibrated_baseline")
    processing_ms: Mapped[int] = mapped_column(Integer, default=0)

    media_quality_warnings: Mapped[list] = mapped_column(JSON, default=list)
    model_breakdown: Mapped[dict] = mapped_column(JSON, default=dict)
    metadata_signals: Mapped[dict] = mapped_column(JSON, default=dict)
    artifacts_dir: Mapped[str | None] = mapped_column(String(512), nullable=True)
    artifact_files: Mapped[dict] = mapped_column(JSON, default=dict)
    disclaimer: Mapped[str] = mapped_column(
        Text,
        default=(
            "DeepTrace AI provides a probabilistic estimate of potential AI manipulation indicators. "
            "Results are NOT definitive proof of authenticity or forgery."
        ),
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
