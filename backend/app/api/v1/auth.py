from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.security import decode_token, hash_password
from app.db.models.user import User
from app.db.session import get_db
from app.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    ResetPasswordRequest,
)
from app.services.audit_service import log_audit
from app.services.auth_service import authenticate_user, create_user, issue_tokens, serialize_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> dict:
    if "@" not in payload.email:
        raise HTTPException(status_code=400, detail="Valid email address required.")
    existing = db.query(User).filter(User.email == payload.email.lower().strip()).first()
    if existing:
        raise HTTPException(status_code=409, detail="An account with this email already exists.")
    user = create_user(db, payload.email, payload.password, payload.full_name, payload.organization)
    log_audit(db, user.email, "auth.register", "user", user.id)
    return issue_tokens(user)


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> dict:
    user = authenticate_user(db, payload.email, payload.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    log_audit(db, user.email, "auth.login", "user", user.id)
    return issue_tokens(user)


@router.post("/refresh")
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)) -> dict:
    try:
        decoded = decode_token(payload.refresh_token)
        if decoded.get("type") != "refresh":
            raise ValueError("wrong type")
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid refresh token.")
    user = db.query(User).filter(User.id == decoded.get("sub"), User.is_active.is_(True)).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found.")
    return issue_tokens(user)


@router.post("/logout")
def logout(user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    log_audit(db, user.email, "auth.logout", "user", user.id)
    return {"status": "signed_out"}


@router.get("/me")
def me(user: User = Depends(get_current_user)) -> dict:
    return serialize_user(user)


@router.post("/forgot-password")
def forgot_password(payload: ForgotPasswordRequest) -> dict:
    return {
        "status": "accepted",
        "message": "If an account matches that email, a password reset instruction has been queued.",
        "demo_reset_token": "dt-reset-demo-token",
    }


@router.post("/reset-password")
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)) -> dict:
    if payload.token != "dt-reset-demo-token":
        raise HTTPException(status_code=400, detail="Invalid or expired password reset token.")
    user = db.query(User).order_by(User.created_at.asc()).first()
    if user:
        user.password_hash = hash_password(payload.new_password)
        db.commit()
    return {"status": "password_updated"}
