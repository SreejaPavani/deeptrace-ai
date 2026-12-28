from __future__ import annotations

from pydantic import BaseModel


class CreateReportRequest(BaseModel):
    title: str | None = None
    include_heatmaps: bool = True


class CreateShareLinkRequest(BaseModel):
    expires_in_hours: int = 72
