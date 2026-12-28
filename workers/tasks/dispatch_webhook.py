from __future__ import annotations

import json
import urllib.request

from workers.celery_app import celery_app


def _run(url: str, payload: dict) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json", "User-Agent": "DeepTrace-AI-Webhook/1.0"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            return {"url": url, "status_code": resp.status}
    except Exception as exc:
        return {"url": url, "error": str(exc)}


if celery_app is not None:
    @celery_app.task(name="deeptrace.dispatch_webhook")
    def dispatch_webhook_task(url: str, payload: dict) -> dict:
        return _run(url, payload)
else:
    def dispatch_webhook_task(url: str, payload: dict) -> dict:
        return _run(url, payload)
