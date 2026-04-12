from __future__ import annotations

from app.auth import require_api_key
from app.db.models import Webhook
from app.db.session import SessionLocal
from app.services.webhooks import validate_target_url
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

router = APIRouter()

_ALLOWED_EVENTS = {"scan.completed", "policy.block", "policy.allow"}


class WebhookRequest(BaseModel):
    url: str
    events: list[str] = Field(default_factory=lambda: ["scan.completed"])
    secret: str = ""


@router.post("", dependencies=[Depends(require_api_key)])
def create_webhook(req: WebhookRequest):
    try:
        validate_target_url(req.url)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc

    # Validate events
    invalid = set(req.events) - _ALLOWED_EVENTS
    if invalid:
        raise HTTPException(400, f"invalid events: {invalid}. Allowed: {_ALLOWED_EVENTS}")

    with SessionLocal() as db:
        wh = Webhook(url=req.url, events=req.events, secret=req.secret)
        db.add(wh)
        db.commit()
        db.refresh(wh)
        return {"id": wh.id, "url": wh.url, "events": wh.events}


@router.get("", dependencies=[Depends(require_api_key)])
def list_webhooks():
    with SessionLocal() as db:
        rows = db.query(Webhook).all()
        return [
            {
                "id": w.id,
                "url": w.url,
                "events": w.events,
                "active": w.active,
                "created_at": str(w.created_at),
            }
            for w in rows
        ]


@router.delete("/{webhook_id}", dependencies=[Depends(require_api_key)])
def delete_webhook(webhook_id: int):
    with SessionLocal() as db:
        wh = db.get(Webhook, webhook_id)
        if not wh:
            raise HTTPException(404, "webhook not found")
        db.delete(wh)
        db.commit()
    return {"status": "deleted"}
