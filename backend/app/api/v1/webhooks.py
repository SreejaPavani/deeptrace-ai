from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models.user import User
from app.db.models.webhook import Webhook
from app.db.session import get_db

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


class CreateWebhookRequest(BaseModel):
    url: str = Field(min_length=8, max_length=512)
    events: list[str] = Field(default_factory=lambda: ["analysis.completed"])


@router.get("")
def list_webhooks(user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    rows = db.query(Webhook).filter(Webhook.owner_id == user.id).order_by(Webhook.created_at.desc()).all()
    return {
        "items": [
            {
                "id": w.id,
                "url": w.url,
                "events": w.events,
                "is_active": w.is_active,
                "created_at": w.created_at.isoformat() if w.created_at else None,
            }
            for w in rows
        ]
    }


@router.post("", status_code=201)
def create_webhook(payload: CreateWebhookRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    if not (payload.url.startswith("http://") or payload.url.startswith("https://")):
        raise HTTPException(status_code=400, detail="Webhook URL must start with http:// or https://")
    hook = Webhook(owner_id=user.id, url=payload.url.strip(), events=payload.events)
    db.add(hook)
    db.commit()
    db.refresh(hook)
    return {"id": hook.id, "url": hook.url, "events": hook.events, "is_active": hook.is_active}


@router.delete("/{webhook_id}")
def delete_webhook(webhook_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    hook = db.query(Webhook).filter(Webhook.id == webhook_id, Webhook.owner_id == user.id).first()
    if not hook:
        raise HTTPException(status_code=404, detail="Webhook not found.")
    db.delete(hook)
    db.commit()
    return {"status": "deleted", "id": webhook_id}
