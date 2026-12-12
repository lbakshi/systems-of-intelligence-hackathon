"""DuckDB OLAP store for the Banjo Data Lake.

Two separate database files, on purpose:

- PUBLIC  (lake.duckdb):  everything scraped from the match server's public
  feeds. This is the only file customer SQL can ever touch.
- PRIVATE (private.duckdb): our own company stream, API keys and the billing
  ledger. Never attached to the public instance.
"""
from __future__ import annotations

import contextlib
import json
import threading
from pathlib import Path
from typing import Any, Iterable

import duckdb

PUBLIC_SCHEMA = """
CREATE TABLE IF NOT EXISTS ticks (
  tick BIGINT PRIMARY KEY, observed_at TIMESTAMP DEFAULT now(),
  companies INTEGER, paused BOOLEAN
);
-- Every item from every public feed, verbatim. Snapshot feeds get one row per
-- (source, tick, item_id); event feeds (trades, comms) one row per item ever.
CREATE TABLE IF NOT EXISTS raw_events (
  source VARCHAR NOT NULL, tick BIGINT NOT NULL, item_id VARCHAR NOT NULL,
  payload JSON NOT NULL, ingested_at TIMESTAMP DEFAULT now(),
  PRIMARY KEY (source, tick, item_id)
);
CREATE TABLE IF NOT EXISTS leaderboard (
  tick BIGINT NOT NULL, company_id VARCHAR NOT NULL, name VARCHAR, rank INTEGER,
  net_economic_value DOUBLE, cash DOUBLE, escrowed_cash DOUBLE, credit_debt DOUBLE,
  fleet_value DOUBLE, infrastructure_value DOUBLE, inventory_value DOUBLE,
  assembly_count INTEGER, rud_count INTEGER, earth_orbit_achieved BOOLEAN,
  rfp_wins INTEGER, contracts_completed INTEGER, utility_revenue DOUBLE,
  reliability_score DOUBLE, score JSON,
  PRIMARY KEY (tick, company_id)
);
CREATE TABLE IF NOT EXISTS macro_sectors (
  tick BIGINT NOT NULL, sector_id VARCHAR NOT NULL, base_price_usd DOUBLE,
  clearing_price_usd DOUBLE, demand_capacity DOUBLE, saturation_ratio DOUBLE,
  tick_world_supply DOUBLE, unit_label VARCHAR,
  PRIMARY KEY (tick, sector_id)
);
CREATE TABLE IF NOT EXISTS spot_prices (
  tick BIGINT NOT NULL, hub VARCHAR NOT NULL, commodity VARCHAR NOT NULL,
  price DOUBLE, detail JSON,
  PRIMARY KEY (tick, hub, commodity)
);
CREATE OR REPLACE VIEW orders AS
  SELECT tick, item_id AS order_id, payload->>'company_id' AS company_id,
         payload->>'node_id' AS node_id, payload->>'commodity' AS commodity,
         payload->>'side' AS side, CAST(payload->>'limit_price' AS DOUBLE) AS limit_price,
         CAST(payload->>'quantity' AS DOUBLE) AS quantity, payload
  FROM raw_events WHERE source = 'orderbook_order';
CREATE OR REPLACE VIEW trades AS
  SELECT tick, item_id AS trade_id, payload->>'node_id' AS node_id,
         payload->>'commodity' AS commodity, payload->>'buyer_id' AS buyer_id,
         payload->>'seller_id' AS seller_id, CAST(payload->>'price' AS DOUBLE) AS price,
         CAST(payload->>'quantity' AS DOUBLE) AS quantity, payload
  FROM raw_events WHERE source = 'trade';
CREATE OR REPLACE VIEW comms AS
  SELECT tick, item_id AS message_id, payload->>'sender_id' AS sender_id,
         payload->>'topic' AS topic, payload->>'body' AS body, payload
  FROM raw_events WHERE source = 'comms';
CREATE OR REPLACE VIEW listings AS
  SELECT tick, item_id AS listing_id, payload->>'company_id' AS company_id,
         payload->>'service_kind' AS service_kind, payload->>'node_id' AS node_id,
         CAST(payload->>'unit_price' AS DOUBLE) AS unit_price,
         CAST(payload->>'capacity' AS DOUBLE) AS capacity,
         payload->>'description' AS description, payload
  FROM raw_events WHERE source = 'listing';
CREATE OR REPLACE VIEW rfps AS
  SELECT tick, item_id AS rfp_id, payload FROM raw_events WHERE source = 'rfp';
CREATE OR REPLACE VIEW consortiums AS
  SELECT tick, item_id AS consortium_id, payload FROM raw_events WHERE source = 'consortium';
CREATE OR REPLACE VIEW public_utilities AS
  SELECT tick, item_id AS utility_id, payload FROM raw_events WHERE source = 'public_utility';
CREATE OR REPLACE VIEW shocks AS
  SELECT tick, item_id AS shock_id, payload FROM raw_events WHERE source IN ('active_shock', 'recent_impact');
"""

PRIVATE_SCHEMA = """
CREATE TABLE IF NOT EXISTS company_packets (
  stream_epoch BIGINT NOT NULL, seq BIGINT NOT NULL, tick BIGINT, kind VARCHAR,
  data JSON, ingested_at TIMESTAMP DEFAULT now(),
  PRIMARY KEY (stream_epoch, seq)
);
CREATE TABLE IF NOT EXISTS kv (k VARCHAR PRIMARY KEY, v VARCHAR);
CREATE TABLE IF NOT EXISTS api_keys (
  key_hash VARCHAR PRIMARY KEY, company_id VARCHAR NOT NULL,
  created_at TIMESTAMP DEFAULT now(), source VARCHAR
);
CREATE SEQUENCE IF NOT EXISTS ledger_seq;
CREATE TABLE IF NOT EXISTS ledger (
  id BIGINT PRIMARY KEY DEFAULT nextval('ledger_seq'), company_id VARCHAR NOT NULL,
  delta BIGINT NOT NULL, reason VARCHAR NOT NULL, ref VARCHAR,
  created_at TIMESTAMP DEFAULT now()
);
CREATE UNIQUE INDEX IF NOT EXISTS ledger_ref ON ledger(reason, ref);
CREATE TABLE IF NOT EXISTS contracts_seen (
  contract_id VARCHAR PRIMARY KEY, status VARCHAR, proposer_id VARCHAR,
  payment DOUBLE, first_tick BIGINT, last_tick BIGINT, payload JSON
);
CREATE TABLE IF NOT EXISTS query_log (
  created_at TIMESTAMP DEFAULT now(), company_id VARCHAR, sql VARCHAR, ok BOOLEAN,
  rows BIGINT, ms DOUBLE, error VARCHAR
);
"""

# What customers are told exists (name -> description). Everything is public-feed data.
DATASETS = {
    "ticks": "One row per sim tick we observed (wall-clock timestamp, company count).",
    "leaderboard": "Full NEV leaderboard for every company at every sampled tick (the server only shows 'now').",
    "macro_sectors": "Earth export demand curves per sector per tick: clearing price, saturation, world supply.",
    "spot_prices": "Earth and hub spot prices per commodity per sampled tick.",
    "orders": "Resting P2P limit orders, snapshotted every observed tick.",
    "trades": "Every uniform-price batch trade ever cleared (server forgets after 16 ticks).",
    "comms": "Every public broadcast ever sent (server forgets after 16 ticks).",
    "listings": "P2P service listings, snapshotted per sampled tick.",
    "rfps": "Sealed-bid RFPs, snapshotted per sampled tick (payload JSON).",
    "consortiums": "Consortium proposals, snapshotted per sampled tick (payload JSON).",
    "public_utilities": "Public utility tariffs, snapshotted per sampled tick (payload JSON).",
    "shocks": "Active macro shocks / recent impacts from the catalog (payload JSON).",
    "raw_events": "Verbatim JSON of every item above, keyed by (source, tick, item_id).",
}


class Store:
    """Thin thread-safe wrapper: one DuckDB instance, a write lock, per-thread cursors."""

    def __init__(self, path: Path | str, schema: str, *, sandbox: bool = False):
        if str(path) != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = duckdb.connect(str(path))
        self.conn.execute(schema)
        if sandbox:
            # Customer SQL runs on this instance: no filesystem / network / extensions.
            self.conn.execute("SET enable_external_access = false")
            self.conn.execute("SET autoinstall_known_extensions = false")
            self.conn.execute("SET autoload_known_extensions = false")
            self.conn.execute("SET memory_limit = '1GB'")
            self.conn.execute("SET lock_configuration = true")
        self.lock = threading.RLock()
        self._tx: duckdb.DuckDBPyConnection | None = None

    def cursor(self) -> duckdb.DuckDBPyConnection:
        return self.conn.cursor()

    @contextlib.contextmanager
    def transaction(self):
        """Group writes into one commit. Matters on network disks, where every commit is an fsync."""
        with self.lock:
            if self._tx is not None:      # nested: join the outer transaction
                yield
                return
            cur = self.conn.cursor()
            cur.execute("BEGIN")
            self._tx = cur
            try:
                yield
                cur.execute("COMMIT")
            except BaseException:
                cur.execute("ROLLBACK")
                raise
            finally:
                self._tx = None

    def write(self, sql: str, params: Iterable[Any] | None = None):
        with self.lock:
            cur = self._tx or self.conn.cursor()
            return cur.execute(sql, list(params) if params is not None else None)

    def writemany(self, sql: str, rows: list[tuple]) -> None:
        if rows:
            with self.transaction():
                self._tx.executemany(sql, rows)

    def one(self, sql: str, params: Iterable[Any] | None = None):
        row = self.cursor().execute(sql, list(params) if params is not None else None).fetchone()
        return row[0] if row else None

    def checkpoint(self) -> None:
        with self.lock:
            self.conn.execute("CHECKPOINT")


def open_public(path: Path | str) -> Store:
    return Store(path, PUBLIC_SCHEMA, sandbox=True)


def open_private(path: Path | str) -> Store:
    return Store(path, PRIVATE_SCHEMA)


def put_raw(store: Store, source: str, tick: int, items: list[tuple[str, Any]]) -> None:
    store.writemany(
        "INSERT OR IGNORE INTO raw_events(source, tick, item_id, payload) VALUES (?,?,?,?)",
        [(source, tick, str(i), json.dumps(p)) for i, p in items],
    )
