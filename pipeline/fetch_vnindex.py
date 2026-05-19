from __future__ import annotations

import requests
from datetime import datetime, timezone, timedelta

# Entrade (DNSE) public API — no auth required.
# Same endpoint vnstock 0.2.9 uses internally; works on any Python version.
ENTRADE_URL = "https://services.entrade.com.vn/chart-api/v2/ohlcs/index"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json",
    "Referer": "https://entrade.com.vn/",
}


def fetch_vnindex() -> dict:
    end_dt   = datetime.now() + timedelta(days=1)
    start_dt = datetime.now() - timedelta(days=10)

    resp = requests.get(
        ENTRADE_URL,
        params={
            "from":       int(start_dt.timestamp()),
            "to":         int(end_dt.timestamp()),
            "symbol":     "VNINDEX",
            "resolution": "1D",
        },
        headers=HEADERS,
        timeout=15,
    )
    resp.raise_for_status()
    data = resp.json()

    closes = data.get("c", [])
    if not closes:
        raise ValueError("No VN-Index data returned from Entrade API")

    latest_close = float(closes[-1])
    prev_close   = float(closes[-2]) if len(closes) >= 2 else latest_close

    change     = latest_close - prev_close
    change_pct = (change / prev_close * 100) if prev_close else 0.0

    return {
        "index_name": "VNINDEX",
        "value":      round(latest_close, 2),
        "change":     round(change, 2),
        "change_pct": round(change_pct, 4),
        "volume":     int(data["v"][-1]),
        "fetched_at": datetime.now(timezone.utc).isoformat(),
    }
