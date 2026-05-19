from __future__ import annotations

import requests
from datetime import datetime, timezone

COINGECKO_URL = "https://api.coingecko.com/api/v3/simple/price"

# coin_id (CoinGecko) → (symbol, display name)
COINS: dict[str, tuple[str, str]] = {
    "bitcoin":     ("BTC", "Bitcoin"),
    "ethereum":    ("ETH", "Ethereum"),
    "binancecoin": ("BNB", "BNB"),
}


def fetch_crypto_prices() -> list[dict]:
    resp = requests.get(
        COINGECKO_URL,
        params={
            "ids": ",".join(COINS.keys()),
            "vs_currencies": "usd,vnd",
            "include_24hr_vol": "true",
            "include_24hr_change": "true",
            "include_market_cap": "true",
        },
        headers={"Accept": "application/json"},
        timeout=15,
    )
    resp.raise_for_status()
    data = resp.json()

    now = datetime.now(timezone.utc).isoformat()
    rows = []
    for coin_id, (symbol, name) in COINS.items():
        d = data.get(coin_id, {})
        rows.append({
            "coin_id":    coin_id,              # NOT NULL
            "name":       name,
            "symbol":     symbol,
            "price_usd":  d.get("usd"),
            "price_vnd":  d.get("vnd"),
            "change_24h": d.get("usd_24h_change"),
            "volume_24h": d.get("usd_24h_vol"),
            "market_cap": d.get("usd_market_cap"),
            "fetched_at": now,
        })
    return rows
