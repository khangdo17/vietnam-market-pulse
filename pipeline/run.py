from __future__ import annotations

import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from dotenv import find_dotenv, load_dotenv

# find_dotenv() walks up the directory tree to locate .env.local,
# so this works regardless of where pipeline/ sits in the repo.
# In GitHub Actions the file won't exist and env vars come from secrets instead.
load_dotenv(find_dotenv(".env.local", raise_error_if_not_found=False, usecwd=False))

from fetch_crypto import fetch_crypto_prices
from fetch_exchange import fetch_exchange_rates
from fetch_vnindex import fetch_vnindex
from store import store_crypto_prices, store_exchange_rates, store_vnindex, store_pipeline_run

SEP = "=" * 58


def run() -> bool:
    start = time.time()
    run_at = datetime.now(timezone.utc).isoformat()

    print(f"\n{SEP}")
    print(f"  Vietnam Market Pulse — Pipeline Run")
    print(f"  {run_at}")
    print(SEP)

    sources: dict[str, bool] = {"crypto": False, "exchange": False, "vnindex": False}
    errors: list[str] = []
    rows_written = 0

    # ── 1 · Crypto ────────────────────────────────────────────
    print("\n[ 1/3 ]  Crypto prices  (BTC / ETH / BNB)")
    try:
        crypto_rows = fetch_crypto_prices()
        count = store_crypto_prices(crypto_rows)
        rows_written += count
        sources["crypto"] = True
        for r in crypto_rows:
            usd = f"${r['price_usd']:>12,.2f}" if r["price_usd"] else "N/A"
            vnd = f"{r['price_vnd']:>18,.0f} ₫" if r["price_vnd"] else "N/A"
            chg = f"{r['change_24h']:+.2f}%" if r["change_24h"] is not None else ""
            print(f"         {r['symbol']:<4}  {usd}  |  {vnd}  {chg}")
        print(f"         ✓ {count} rows stored")
    except Exception as exc:
        errors.append(f"crypto: {exc}")
        print(f"         ✗ FAILED: {exc}")

    # ── 2 · Exchange rates ────────────────────────────────────
    print("\n[ 2/3 ]  Exchange rates  (USD base)")
    try:
        exchange_rows = fetch_exchange_rates()
        count = store_exchange_rates(exchange_rows)
        rows_written += count
        sources["exchange"] = True
        for r in exchange_rows:
            print(f"         USD → {r['target']:<4}  {r['rate']:>12,.4f}")
        print(f"         ✓ {count} rows stored")
    except Exception as exc:
        errors.append(f"exchange: {exc}")
        print(f"         ✗ FAILED: {exc}")

    # ── 3 · VN-Index ──────────────────────────────────────────
    print("\n[ 3/3 ]  VN-Index")
    try:
        vni_row = fetch_vnindex()
        count = store_vnindex(vni_row)
        rows_written += count
        sources["vnindex"] = True
        sign = "+" if vni_row["change"] >= 0 else ""
        print(f"         VNINDEX   {vni_row['value']:,.2f}   "
              f"({sign}{vni_row['change']:.2f} pt  /  {sign}{vni_row['change_pct']:.2f}%)")
        print(f"         Volume: {vni_row['volume']:,}")
        print(f"         ✓ {count} row stored")
    except Exception as exc:
        errors.append(f"vnindex: {exc}")
        print(f"         ✗ FAILED: {exc}")

    # ── Pipeline run log ──────────────────────────────────────
    ok_count = sum(sources.values())
    status = "success" if ok_count == 3 else ("partial" if ok_count > 0 else "failed")
    duration_ms = int((time.time() - start) * 1000)

    try:
        store_pipeline_run({
            "run_at":       run_at,
            "status":       status,
            "rows_written": rows_written,
            "duration_ms":  duration_ms,
            "error_msg":    "; ".join(errors) if errors else None,
            "sources":      sources,
        })
    except Exception as exc:
        print(f"\n  ⚠  Could not log pipeline run: {exc}")

    print(f"\n{SEP}")
    print(f"  Status  : {status.upper()}  ({ok_count}/3 sources OK)")
    print(f"  Rows    : {rows_written} written")
    print(f"  Runtime : {duration_ms} ms")
    print(f"{SEP}\n")

    return status != "failed"


if __name__ == "__main__":
    success = run()
    sys.exit(0 if success else 1)
