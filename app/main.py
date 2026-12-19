"""HTTP API. Run with: uvicorn app.main:create_app --factory --reload"""

from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from app import config, db, topups, wallet, webhooks
from app.notifier import Notifier, default_notifier


class TopupIn(BaseModel):
    customer_id: str = Field(min_length=1)
    amount_cents: int = Field(gt=0)
    currency: str = "USD"


async def _raw_body(request: Request) -> bytes:
    return await request.body()


def create_app(db_path: str | None = None, notifier: Notifier | None = None) -> FastAPI:
    path = db_path or config.DB_PATH
    note = notifier or default_notifier()
    db.init_db(path)

    app = FastAPI(title="Ledgerline", version="0.3.0")

    def get_conn() -> Iterator[sqlite3.Connection]:
        conn = db.connect(path)
        try:
            yield conn
        finally:
            conn.close()

    @app.get("/healthz")
    def healthz() -> dict[str, bool]:
        return {"ok": True}

    @app.post("/topups", status_code=201)
    def create_topup(body: TopupIn, conn: sqlite3.Connection = Depends(get_conn)) -> dict[str, Any]:
        if body.currency not in config.SUPPORTED_CURRENCIES:
            raise HTTPException(422, "unsupported currency")
        return topups.create_topup(conn, body.customer_id, body.amount_cents, body.currency)

    @app.get("/topups/{topup_id}")
    def get_topup(topup_id: str, conn: sqlite3.Connection = Depends(get_conn)) -> dict[str, Any]:
        try:
            return topups.get_topup(conn, topup_id)
        except topups.TopupNotFound:
            raise HTTPException(404, "topup not found") from None

    @app.get("/wallets/{customer_id}")
    def get_wallet(customer_id: str, conn: sqlite3.Connection = Depends(get_conn)) -> dict[str, Any]:
        return {"customer_id": customer_id, "balance_cents": wallet.balance_cents(conn, customer_id)}

    @app.post("/webhooks/payrail")
    def payrail_webhook(
        request: Request,
        body: bytes = Depends(_raw_body),
        conn: sqlite3.Connection = Depends(get_conn),
    ) -> dict[str, str]:
        try:
            webhooks.verify_signature(
                body, request.headers.get("PayRail-Signature"), config.PAYRAIL_WEBHOOK_SECRET
            )
        except webhooks.SignatureError as exc:
            raise HTTPException(401, str(exc)) from None
        try:
            event = json.loads(body)
        except ValueError:
            raise HTTPException(400, "invalid JSON") from None
        try:
            result = webhooks.handle_event(conn, event, note)
        except topups.TopupNotFound:
            raise HTTPException(404, "unknown topup") from None
        except topups.InvalidTransition as exc:
            raise HTTPException(409, str(exc)) from None
        return {"status": result}

    return app
