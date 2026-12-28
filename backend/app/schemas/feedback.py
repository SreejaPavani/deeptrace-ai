from __future__ import annotations

from pydantic import BaseModel, Field


class FeedbackRequest(BaseModel):
    category: str = Field(default="analyst_note")
    notes: str = Field(min_length=3, max_length=2000)
