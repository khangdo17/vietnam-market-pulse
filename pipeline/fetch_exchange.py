from __future__ import annotations

import requests
from datetime import datetime, timezone

# Free, no API key required
EXCHANGE_URL = "https://api.exchangerate-api.com/v4/latest/USD"

TARGET_CURRENCIES = ["VND", "EUR", "JPY", "SGD"]
SOURCE = "exchangerate-api"


def fetch_exchange_rates() -> list[dict]:
    resp = requests.get(EXCHANGE_URL, timeout=15)
    resp.raise_for_status()
    data = resp.json()

    rates = data.get("rates", {})
    now = datetime.now(timezone.utc).isoformat()

    rows = []
    for currency in TARGET_CURRENCIES:
        if currency in rates:
            rows.append({
                "base":       "USD",        # NOT NULL
                "target":     currency,     # NOT NULL
                "rate":       rates[currency],
                "source":     SOURCE,
                "fetched_at": now,
            })
    return rows
