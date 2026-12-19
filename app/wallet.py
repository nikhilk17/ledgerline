"""Customer wallet balances."""

from __future__ import annotations

import sqlite3


def _ensure(conn: sqlite3.Connection, customer_id: str) -> None:
    conn.execute(
        "INSERT INTO wallets (customer_id, balance) VALUES (?, 0) ON CONFLICT DO NOTHING",
        (customer_id,),
    )


def credit(conn: sqlite3.Connection, customer_id: str, amount_cents: int) -> None:
    _ensure(conn, customer_id)
    conn.execute(
        "UPDATE wallets SET balance = balance + ? WHERE customer_id = ?",
        (amount_cents / 100, customer_id),
    )
    conn.commit()


def debit(conn: sqlite3.Connection, customer_id: str, amount_cents: int) -> None:
    _ensure(conn, customer_id)
    conn.execute(
        "UPDATE wallets SET balance = balance - ? WHERE customer_id = ?",
        (amount_cents / 100, customer_id),
    )
    conn.commit()


def balance_cents(conn: sqlite3.Connection, customer_id: str) -> int:
    row = conn.execute(
        "SELECT balance FROM wallets WHERE customer_id = ?", (customer_id,)
    ).fetchone()
    if row is None:
        return 0
    return int(row["balance"] * 100)
