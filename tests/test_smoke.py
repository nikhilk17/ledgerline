from pathlib import Path
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from app.main import create_app
from app.webhooks import handle_event


def make_client(tmp_path: Path) -> TestClient:
    return TestClient(create_app(db_path=str(tmp_path / "test.db"), notifier=MagicMock()))


def test_healthz(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    assert client.get("/healthz").json() == {"ok": True}


def test_create_topup(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    resp = client.post("/topups", json={"customer_id": "cus_1", "amount_cents": 1000})
    assert resp.status_code == 201
    assert resp.json()["status"] == "pending"


@patch("app.webhooks.verify_signature")
def test_payment_succeeded(mock_verify: MagicMock, tmp_path: Path) -> None:
    client = make_client(tmp_path)
    topup = client.post("/topups", json={"customer_id": "cus_1", "amount_cents": 1000}).json()
    resp = client.post(
        "/webhooks/payrail",
        json={"id": "evt_1", "type": "payment.succeeded", "data": {"topup_id": topup["id"]}},
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "processed"


@patch("app.webhooks.wallet")
@patch("app.webhooks.topups")
def test_handle_event_credits_wallet(mock_topups: MagicMock, mock_wallet: MagicMock) -> None:
    conn = MagicMock()
    conn.execute.return_value.fetchone.return_value = None
    mock_topups.transition.return_value = {"id": "tp_1", "customer_id": "cus_1", "amount_cents": 500}
    handle_event(conn, {"id": "evt_1", "type": "payment.succeeded", "data": {"topup_id": "tp_1"}}, MagicMock())
    mock_wallet.credit.assert_called_once()
