"""PayRail webhook verification and handling.

PayRail signs each request. Header format:
    PayRail-Signature: t=<unix seconds>,v1=<hex hmac-sha256 of "<t>.<raw body>">
"""

from __future__ import annotations

import hashlib
import hmac
import logging
import sqlite3
import time
from typing import Any

from app import topups, wallet
from app.notifier import Notifier

log = logging.getLogger("ledgerline.webhooks")


class SignatureError(Exception):
    pass


def _parse_header(header: str) -> dict[str, str]:
    parts: dict[str, str] = {}
    for item in header.split(","):
        if "=" in item:
            key, value = item.split("=", 1)
            parts[key.strip()] = value.strip()
    return parts


def verify_signature(raw_body: bytes, header: str | None, secret: str) -> None:
    if not header:
        raise SignatureError("missing signature header")
    parts = _parse_header(header)
    timestamp = parts.get("t")
    signature = parts.get("v1")
    if not timestamp or not signature:
        raise SignatureError("malformed signature header")
    signed = f"{timestamp}.".encode() + raw_body
    expected = hmac.new(secret.encode(), signed, hashlib.sha256).hexdigest()
    if expected != signature:
        raise SignatureError("signature mismatch")


def _already_processed(conn: sqlite3.Connection, event_id: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM processed_events WHERE event_id = ?", (event_id,)
    ).fetchone()
    return row is not None


def _mark_processed(conn: sqlite3.Connection, event_id: str, event_type: str) -> None:
    conn.execute(
        "INSERT INTO processed_events (event_id, event_type, processed_at) VALUES (?, ?, ?)",
        (event_id, event_type, time.time()),
    )


def handle_event(conn: sqlite3.Connection, event: dict[str, Any], notifier: Notifier) -> str:
    event_id = event["id"]
    if _already_processed(conn, event_id):
        return "duplicate"

    event_type = event["type"]
    data = event.get("data", {})

    if event_type == "payment.succeeded":
        topup = topups.transition(conn, data["topup_id"], "paid")
        wallet.credit(conn, topup["customer_id"], topup["amount_cents"])
        notifier.send(
            "topup.paid",
            {"topup_id": topup["id"], "customer_id": topup["customer_id"],
             "amount_cents": topup["amount_cents"]},
        )
    elif event_type == "payment.failed":
        topup = topups.transition(conn, data["topup_id"], "failed")
        notifier.send(
            "topup.failed", {"topup_id": topup["id"], "customer_id": topup["customer_id"]}
        )
    elif event_type == "refund.succeeded":
        amount = int(data["amount_cents"])
        topup = topups.apply_refund(conn, data["topup_id"], amount)
        wallet.debit(conn, topup["customer_id"], amount)
        notifier.send(
            "topup.refunded",
            {"topup_id": topup["id"], "customer_id": topup["customer_id"],
             "amount_cents": amount},
        )
    else:
        log.info("ignoring unhandled event type %s", event_type)

    _mark_processed(conn, event_id, event_type)
    conn.commit()
    return "processed"
