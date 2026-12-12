"""Lake settings, all from env (see .env.example)."""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API_URL = os.environ.get("SPACERACE_API_URL", "https://space-race.durableintel.com").rstrip("/")
DATA_DIR = Path(os.environ.get("LAKE_DATA_DIR", ROOT / "data" / "lake"))
PUBLIC_DB = DATA_DIR / "lake.duckdb"
PRIVATE_DB = DATA_DIR / "private.duckdb"
PORT = int(os.environ.get("LAKE_PORT", "8090"))
PUBLIC_URL = os.environ.get("LAKE_PUBLIC_URL", f"http://localhost:{PORT}").rstrip("/")

OUR_COMPANY_ID = os.environ.get("LAKE_COMPANY_ID", "co-36927")
PRICE_PER_QUERY_USD = float(os.environ.get("LAKE_PRICE_PER_QUERY_USD", "25"))
FREE_TRIAL_QUERIES = int(os.environ.get("LAKE_FREE_TRIAL_QUERIES", "20"))
KEY_TOPIC = "banjo-data-key"          # DM topic rivals use to register an API key hash

SLOW_EVERY_TICKS = int(os.environ.get("LAKE_SLOW_EVERY_TICKS", "4"))      # leaderboard, listings, rfps
CATALOG_EVERY_TICKS = int(os.environ.get("LAKE_CATALOG_EVERY_TICKS", "8"))  # spot prices, shocks
PRIVATE_EVERY_TICKS = int(os.environ.get("LAKE_PRIVATE_EVERY_TICKS", "2"))  # own stream + contracts

MAX_ROWS = int(os.environ.get("LAKE_MAX_ROWS", "5000"))
QUERY_TIMEOUT_S = float(os.environ.get("LAKE_QUERY_TIMEOUT_S", "10"))
MAX_SQL_BYTES = 8192
