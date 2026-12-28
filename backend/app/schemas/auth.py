from __future__ import annotations

from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8)
    full_name: str = Field(min_length=2, max_length=160)
    organization: str = "Independent Forensics"


class LoginRequest(BaseModel):
    email: str = Field(min_length=5, max_length=255)
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class ForgotPasswordRequest(BaseModel):
    email: str = Field(min_length=5, max_length=255)


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(min_length=8)


class UserResponse(BaseModel):
    id: str
    email: str
    full_name: str
    organization: str
    role: str
    is_verified: bool
    mfa_enabled: bool
    retention_days: int
    notify_on_complete: bool
    notify_on_webhook_fail: bool


class AuthTokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse
