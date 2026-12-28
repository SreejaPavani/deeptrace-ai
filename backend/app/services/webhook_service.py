from __future__ import annotations

import json
import threading
import urllib.request
from sqlalchemy.orm import Session

from app.db.models.webhook import Webhook


def dispatch_event(db: Session, owner_id: str, event: str, payload: dict) -> None:
    hooks = (
        db.query(Webhook)
        .filter(Webhook.owner_id == owner_id, Webhook.is_active.is_(True))
        .all()
    )
    for hook in hooks:
        if hook.events and event not in hook.events:
            continue
        body = json.dumps({"event": event, "data": payload}).encode("utf-8")

        def _send(url: str = hook.url, raw: bytes = body) -> None:
            try:
                req = urllib.request.Request(
                    url,
                    data=raw,
                    headers={"Content-Type": "application/json", "User-Agent": "DeepTrace-AI/1.0"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=5):
                    pass
            except Exception:
                pass

        threading.Thread(target=_send, daemon=True).start()
