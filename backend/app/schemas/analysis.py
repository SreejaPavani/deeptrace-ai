from __future__ import annotations

from pydantic import BaseModel, Field


class CreateAnalysisRequest(BaseModel):
    media_id: str
    title: str | None = None
    model_profile: str = "balanced"  # balanced | strict
    acknowledged_disclaimer: bool = True


class BatchAnalysisRequest(BaseModel):
    media_ids: list[str] = Field(min_length=1, max_length=20)
    model_profile: str = "balanced"


class ReanalyzeRequest(BaseModel):
    model_profile: str = "balanced"
