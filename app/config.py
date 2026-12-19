"""Runtime configuration. Values come from env vars with dev defaults."""

import os

DB_PATH = os.environ.get("LEDGERLINE_DB", "ledgerline.db")

PAYRAIL_WEBHOOK_SECRET = os.environ.get("PAYRAIL_WEBHOOK_SECRET", "whsec_dev_only")

# PayRail docs: reject signed requests whose timestamp is too far from now.
SIGNATURE_TOLERANCE_SECONDS = 300

# Where merchant-facing notifications go. Empty means "log only" (dev).
NOTIFY_URL = os.environ.get("LEDGERLINE_NOTIFY_URL", "")

SUPPORTED_CURRENCIES = {"USD"}
