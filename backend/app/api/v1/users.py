from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models.user import User
from app.db.session import get_db
from app.services.audit_service import log_audit
from app.services.auth_service import serialize_user

router = APIRouter(prefix="/users", tags=["users"])


class UpdateProfileRequest(BaseModel):
    full_name: str | None = None
    organization: str | None = None
    mfa_enabled: bool | None = None
    notify_on_complete: bool | None = None
    notify_on_webhook_fail: bool | None = None


class UpdateRetentionRequest(BaseModel):
    retention_days: int


@router.get("/me")
def get_me(user: User = Depends(get_current_user)) -> dict:
    return serialize_user(user)


@router.patch("/me")
def update_me(payload: UpdateProfileRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    if payload.full_name is not None:
        user.full_name = payload.full_name.strip()
    if payload.organization is not None:
        user.organization = payload.organization.strip()
    if payload.mfa_enabled is not None:
        user.mfa_enabled = payload.mfa_enabled
    if payload.notify_on_complete is not None:
        user.notify_on_complete = payload.notify_on_complete
    if payload.notify_on_webhook_fail is not None:
        user.notify_on_webhook_fail = payload.notify_on_webhook_fail
    db.commit()
    db.refresh(user)
    log_audit(db, user.email, "user.update_profile", "user", user.id)
    return serialize_user(user)


@router.patch("/me/retention")
def update_retention(payload: UpdateRetentionRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    user.retention_days = max(1, min(payload.retention_days, 365))
    db.commit()
    log_audit(db, user.email, "user.update_retention", "user", user.id, {"retention_days": user.retention_days})
    return {"retention_days": user.retention_days}
