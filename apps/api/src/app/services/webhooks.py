from __future__ import annotations

import hashlib
import hmac
import ipaddress
import json
import logging
import socket
from urllib.parse import urlparse

import requests
from app.db.models import Webhook
from app.db.session import SessionLocal

logger = logging.getLogger(__name__)


def _sign_payload(payload: str, secret: str) -> str:
    """HMAC-SHA256 signature."""
    return hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()


def validate_target_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme != "https":
        raise ValueError("webhook URL must use HTTPS")
    if not parsed.hostname:
        raise ValueError("webhook URL must have a valid hostname")

    try:
        addrs = socket.getaddrinfo(parsed.hostname, parsed.port or 443)
    except socket.gaierror as exc:
        raise ValueError("webhook URL hostname could not be resolved") from exc

    for _, _, _, _, sockaddr in addrs:
        ip = ipaddress.ip_address(sockaddr[0])
        if ip.is_private or ip.is_loopback or ip.is_reserved or ip.is_link_local:
            raise ValueError("webhook URL must not target private/internal networks")

    return url


def dispatch(event_type: str, data: dict[str, object]):
    """Send webhook to all registered endpoints for this event."""
    with SessionLocal() as db:
        webhooks = db.query(Webhook).filter(Webhook.active.is_(True)).all()
        targets = []
        for wh in webhooks:
            events = wh.events if isinstance(wh.events, list) else []
            if event_type in events or "*" in events:
                targets.append({"url": wh.url, "secret": wh.secret})

    payload = json.dumps({"event": event_type, "data": data})

    for target in targets:
        headers = {"Content-Type": "application/json", "X-ScriptKiddie-Event": event_type}
        if target["secret"]:
            headers["X-ScriptKiddie-Signature"] = _sign_payload(payload, target["secret"])

        try:
            validate_target_url(target["url"])
            resp = requests.post(
                target["url"],
                data=payload,
                headers=headers,
                timeout=10,
                allow_redirects=False,
            )
            logger.info("Webhook %s responded %d", target["url"], resp.status_code)
        except Exception as e:
            logger.warning("Webhook %s failed: %s", target["url"], e)
