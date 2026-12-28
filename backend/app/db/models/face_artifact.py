from __future__ import annotations

import uuid

from sqlalchemy import Boolean, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class FaceArtifact(Base):
    __tablename__ = "face_artifacts"

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=lambda: f"fac_{uuid.uuid4().hex[:12]}")
    analysis_id: Mapped[str] = mapped_column(String(40), ForeignKey("analyses.id", ondelete="CASCADE"), index=True)
    face_index: Mapped[int] = mapped_column(Integer, default=0)
    x: Mapped[float] = mapped_column(Float, nullable=False)
    y: Mapped[float] = mapped_column(Float, nullable=False)
    width: Mapped[float] = mapped_column(Float, nullable=False)
    height: Mapped[float] = mapped_column(Float, nullable=False)
    manipulation_score: Mapped[float] = mapped_column(Float, nullable=False)
    symmetry_score: Mapped[float] = mapped_column(Float, default=0.5)
    sharpness_ratio: Mapped[float] = mapped_column(Float, default=1.0)
    color_mismatch_score: Mapped[float] = mapped_column(Float, default=0.0)
    blink_anomaly_flag: Mapped[bool] = mapped_column(Boolean, default=False)
    lip_sync_variance: Mapped[float] = mapped_column(Float, default=0.0)
    landmark_drift: Mapped[float] = mapped_column(Float, default=0.0)
    crop_filename: Mapped[str | None] = mapped_column(String(255), nullable=True)
    notes: Mapped[str] = mapped_column(Text, default="")
