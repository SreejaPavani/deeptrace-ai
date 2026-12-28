from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class AnalysisFeedback(Base):
    __tablename__ = "analysis_feedback"

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=lambda: f"fbk_{uuid.uuid4().hex[:12]}")
    analysis_id: Mapped[str] = mapped_column(String(40), ForeignKey("analyses.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[str] = mapped_column(String(40), ForeignKey("users.id", ondelete="CASCADE"))
    category: Mapped[str] = mapped_column(String(64), default="analyst_note")
    notes: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
