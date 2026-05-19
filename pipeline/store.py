from __future__ import annotations

import os
from typing import Optional

from supabase import create_client, Client

_client: Optional[Client] = None


def get_client() -> Client:
    global _client
    if _client is None:
        url = os.environ["SUPABASE_URL"]
        key = os.environ["SUPABASE_SERVICE_KEY"]
        _client = create_client(url, key)
    return _client


def store_crypto_prices(rows: list[dict]) -> int:
    # unique(coin_id) → upsert to update on re-run
    resp = get_client().table("crypto_prices").upsert(rows, on_conflict="coin_id").execute()
    return len(resp.data)


def store_exchange_rates(rows: list[dict]) -> int:
    # unique(base, target) → upsert to update on re-run
    resp = get_client().table("exchange_rates").upsert(rows, on_conflict="base,target").execute()
    return len(resp.data)


def store_vnindex(row: dict) -> int:
    # unique(index_name) → upsert to update on re-run
    resp = get_client().table("vn_indices").upsert(row, on_conflict="index_name").execute()
    return len(resp.data)


def store_pipeline_run(run: dict) -> None:
    get_client().table("pipeline_runs").insert(run).execute()
