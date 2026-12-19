"""Top-up lifecycle.

A top-up is a customer paying PayRail to add money to their Ledgerline wallet.
PayRail tells us what happened through webhooks (see webhooks.py).
"""

from __future__ import annotations

import sqlite3
import time
import uuid
from typing import Any

# Allowed status changes. Anything not listed is rejected.
TRANSITIONS: dict[str, set[str]] = {
    "pending": {"paid", "failed"},
    "paid": {"partially_refunded", "refunded"},
    "partially_refunded": {"partially_refunded", "refunded"},
    "failed": set(),
    "refunded": set(),
}


class TopupNotFound(Exception):
    pass


class InvalidTransition(Exception):
    pass


def create_topup(
    conn: sqlite3.Connection, customer_id: str, amount_cents: int, currency: str
) -> dict[str, Any]:
    now = time.time()
    topup_id = f"tp_{uuid.uuid4().hex[:12]}"
    conn.execute(
        "INSERT INTO topups (id, customer_id, amount_cents, currency, status,"
        " refunded_cents, created_at, updated_at) VALUES (?, ?, ?, ?, ?, 0, ?, ?)",
        (topup_id, customer_id, amount_cents, currency, "pending", now, now),
    )
    conn.commit()
    return get_topup(conn, topup_id)


def get_topup(conn: sqlite3.Connection, topup_id: str) -> dict[str, Any]:
    row = conn.execute("SELECT * FROM topups WHERE id = ?", (topup_id,)).fetchone()
    if row is None:
        raise TopupNotFound(topup_id)
    return dict(row)


def transition(conn: sqlite3.Connection, topup_id: str, new_status: str) -> dict[str, Any]:
    topup = get_topup(conn, topup_id)
    current = topup["status"]
    if current == new_status:
        # PayRail retries a lot; treat a repeat as a no-op.
        return topup
    if new_status not in TRANSITIONS.get(current, set()):
        raise InvalidTransition(f"{current} -> {new_status}")
    conn.execute(
        "UPDATE topups SET status = ?, updated_at = ? WHERE id = ?",
        (new_status, time.time(), topup_id),
    )
    conn.commit()
    return get_topup(conn, topup_id)


def apply_refund(conn: sqlite3.Connection, topup_id: str, amount_cents: int) -> dict[str, Any]:
    topup = get_topup(conn, topup_id)
    refunded = topup["refunded_cents"] + amount_cents
    new_status = "refunded" if refunded >= topup["amount_cents"] else "partially_refunded"
    transition(conn, topup_id, new_status)
    conn.execute(
        "UPDATE topups SET refunded_cents = ?, updated_at = ? WHERE id = ?",
        (refunded, time.time(), topup_id),
    )
    conn.commit()
    return get_topup(conn, topup_id)
