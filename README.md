# Vietnam Market Pulse — Data Pipeline

[![Pipeline](https://github.com/khangdo17/vietnam-market-pulse/actions/workflows/pipeline.yml/badge.svg)](https://github.com/khangdo17/vietnam-market-pulse/actions/workflows/pipeline.yml)

Automated data pipeline that fetches live crypto prices, forex rates, and VN-Index data into Supabase every 15 minutes — powering the [Vietnam Market Pulse](https://khangdo.dev/pulse) live dashboard.

## Architecture

```
GitHub Actions (every 15 min)
        │
        ├─ fetch_crypto.py   → CoinGecko API        → crypto_prices
        ├─ fetch_exchange.py → ExchangeRate-API      → exchange_rates
        └─ fetch_vnindex.py  → Entrade API           → vn_indices
                                                            │
                                                     Supabase Realtime
                                                            │
                                                    Next.js /pulse dashboard
```

## Stack

| Component | Technology |
|---|---|
| Orchestration | GitHub Actions (cron `*/15 * * * *`) |
| Language | Python 3.11 |
| Crypto prices | CoinGecko public API |
| Forex rates | ExchangeRate-API (free tier) |
| VN-Index | Entrade (DNSE) public API |
| Storage | Supabase (PostgreSQL + Realtime) |

## Setup

1. Copy `.env.example` to `.env.local` and fill in your Supabase credentials:

```bash
cp .env.example .env.local
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the pipeline locally:

```bash
cd pipeline
python run.py
```

### GitHub Actions secrets

Add these secrets to your repository (`Settings → Secrets → Actions`):

| Secret | Description |
|---|---|
| `SUPABASE_URL` | Your Supabase project URL |
| `SUPABASE_SERVICE_KEY` | Service role key (bypasses RLS) |

## Supabase tables

The pipeline expects four tables: `crypto_prices`, `exchange_rates`, `vn_indices`, `pipeline_runs`. Upsert keys: `coin_id` · `(base, target)` · `index_name`.
