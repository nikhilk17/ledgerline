"""Sign and send a PayRail-style webhook to a running Ledgerline.

Examples:
    python scripts/send_webhook.py payment.succeeded tp_abc123
    python scripts/send_webhook.py refund.succeeded tp_abc123 --amount 500
    python scripts/send_webhook.py payment.succeeded tp_abc123 --event-id evt_1   # resend same id
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import os
import time
import urllib.error
import urllib.request
import uuid


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("type", choices=["payment.succeeded", "payment.failed", "refund.succeeded"])
    parser.add_argument("topup_id")
    parser.add_argument("--amount", type=int, default=None, help="refund amount in cents")
    parser.add_argument("--event-id", default=None)
    parser.add_argument("--url", default="http://127.0.0.1:8000/webhooks/payrail")
    args = parser.parse_args()

    data: dict[str, object] = {"topup_id": args.topup_id}
    if args.amount is not None:
        data["amount_cents"] = args.amount
    event = {"id": args.event_id or f"evt_{uuid.uuid4().hex[:16]}", "type": args.type, "data": data}
    body = json.dumps(event).encode()
    secret = os.environ.get("PAYRAIL_WEBHOOK_SECRET", "whsec_dev_only")
    ts = str(int(time.time()))
    sig = hmac.new(secret.encode(), f"{ts}.".encode() + body, hashlib.sha256).hexdigest()
    req = urllib.request.Request(
        args.url, data=body, method="POST",
        headers={"Content-Type": "application/json", "PayRail-Signature": f"t={ts},v1={sig}"},
    )
    try:
        with urllib.request.urlopen(req) as resp:
            print(resp.status, resp.read().decode())
    except urllib.error.HTTPError as err:
        print(err.code, err.read().decode())


if __name__ == "__main__":
    main()
