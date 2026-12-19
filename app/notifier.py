"""Merchant-facing notifications (the mobile app pushes these to the customer)."""

from __future__ import annotations

import json
import logging
import urllib.request
from typing import Any, Protocol

from app import config

log = logging.getLogger("ledgerline.notifier")


class NotifyError(Exception):
    pass


class Notifier(Protocol):
    def send(self, event: str, payload: dict[str, Any]) -> None: ...


class LogNotifier:
    def send(self, event: str, payload: dict[str, Any]) -> None:
        log.info("notify %s %s", event, payload)


class HttpNotifier:
    def __init__(self, url: str, timeout: float = 3.0) -> None:
        self.url = url
        self.timeout = timeout

    def send(self, event: str, payload: dict[str, Any]) -> None:
        body = json.dumps({"event": event, "payload": payload}).encode()
        req = urllib.request.Request(
            self.url, data=body, headers={"Content-Type": "application/json"}, method="POST"
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            if resp.status >= 300:
                raise NotifyError(f"notify failed: HTTP {resp.status}")


def default_notifier() -> Notifier:
    if config.NOTIFY_URL:
        return HttpNotifier(config.NOTIFY_URL)
    return LogNotifier()
