from __future__ import annotations

from pydantic import BaseModel


class UpdateModelRequest(BaseModel):
    status: str | None = None
    weight: float | None = None
    calibration_threshold: float | None = None


class UpdateUserAdminRequest(BaseModel):
    role: str | None = None
    is_active: bool | None = None
