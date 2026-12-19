"""SQLite helpers. Dev and tests use a file-backed database (see README)."""

from __future__ import annotations

import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS topups (
    id              TEXT PRIMARY KEY,
    customer_id     TEXT NOT NULL,
    amount_cents    INTEGER NOT NULL,
    currency        TEXT NOT NULL,
    status          TEXT NOT NULL,
    refunded_cents  INTEGER NOT NULL DEFAULT 0,
    created_at      REAL NOT NULL,
    updated_at      REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS wallets (
    customer_id  TEXT PRIMARY KEY,
    balance      REAL NOT NULL DEFAULT 0  -- dollars
);

CREATE TABLE IF NOT EXISTS processed_events (
    event_id      TEXT,
    event_type    TEXT,
    processed_at  REAL
);
"""


def connect(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(path: str) -> None:
    conn = connect(path)
    try:
        conn.executescript(SCHEMA)
        conn.commit()
    finally:
        conn.close()
