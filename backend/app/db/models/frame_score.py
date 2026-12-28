from __future__ import annotations

import uuid

from sqlalchemy import Boolean, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class FrameScore(Base):
    __tablename__ = "frame_scores"

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=lambda: f"frm_{uuid.uuid4().hex[:12]}")
    analysis_id: Mapped[str] = mapped_column(String(40), ForeignKey("analyses.id", ondelete="CASCADE"), index=True)
    frame_index: Mapped[int] = mapped_column(Integer, nullable=False)
    timestamp_sec: Mapped[float] = mapped_column(Float, nullable=False)
    score: Mapped[float] = mapped_column(Float, nullable=False)
    smoothed_score: Mapped[float] = mapped_column(Float, nullable=False)
    cnn_score: Mapped[float] = mapped_column(Float, nullable=False)
    vit_score: Mapped[float] = mapped_column(Float, nullable=False)
    temporal_diff: Mapped[float] = mapped_column(Float, default=0.0)
    flagged: Mapped[bool] = mapped_column(Boolean, default=False)
