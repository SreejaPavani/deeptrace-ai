from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.security import generate_api_key
from app.db.models.api_key import ApiKey
from app.db.models.user import User
from app.db.session import get_db
from app.services.audit_service import log_audit

router = APIRouter(prefix="/api-keys", tags=["api-keys"])


class CreateApiKeyRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)


@router.get("")
def list_keys(user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    rows = db.query(ApiKey).filter(ApiKey.owner_id == user.id).order_by(ApiKey.created_at.desc()).all()
    return {
        "items": [
            {
                "id": k.id,
                "name": k.name,
                "key_prefix": k.key_prefix,
                "is_active": k.is_active,
                "last_used_at": k.last_used_at.isoformat() if k.last_used_at else None,
                "created_at": k.created_at.isoformat() if k.created_at else None,
            }
            for k in rows
        ]
    }


@router.post("", status_code=201)
def create_key(payload: CreateApiKeyRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    raw, prefix, hashed = generate_api_key()
    key = ApiKey(owner_id=user.id, name=payload.name.strip(), key_prefix=prefix, key_hash=hashed)
    db.add(key)
    db.commit()
    db.refresh(key)
    log_audit(db, user.email, "api_key.create", "api_key", key.id, {"name": key.name})
    return {
        "id": key.id,
        "name": key.name,
        "key_prefix": key.key_prefix,
        "secret_key": raw,
        "created_at": key.created_at.isoformat(),
    }


@router.delete("/{key_id}")
def delete_key(key_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    key = db.query(ApiKey).filter(ApiKey.id == key_id, ApiKey.owner_id == user.id).first()
    if not key:
        raise HTTPException(status_code=404, detail="API key not found.")
    db.delete(key)
    db.commit()
    log_audit(db, user.email, "api_key.delete", "api_key", key_id)
    return {"status": "deleted", "id": key_id}
