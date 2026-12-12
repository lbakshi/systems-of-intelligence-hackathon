"""Banjo Data Lake HTTP API: free discovery, pay-per-query SQL.

    GET  /                 how it works, pricing, how to pay (JSON, agent-readable)
    GET  /v1/datasets      free: tables, columns, row counts, tick coverage
    GET  /v1/account       your credit balance              (X-API-Key)
    POST /v1/query         {"sql": "SELECT ..."}  1 credit   (X-API-Key)
    GET  /status           collector health
    /admin/*               grant credits / mint keys / balances (X-Admin-Token)
"""
from __future__ import annotations

import datetime as dt
import decimal
import hmac
import json
import os
import secrets
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import duckdb

from . import billing, settings
from .store import DATASETS, Store

EXAMPLES = [
    "SELECT tick, name, net_economic_value FROM leaderboard WHERE tick = (SELECT max(tick) FROM leaderboard) ORDER BY rank LIMIT 10",
    "SELECT name, max(net_economic_value) - min(net_economic_value) AS nev_gain FROM leaderboard GROUP BY 1 ORDER BY 2 DESC LIMIT 10",
    "SELECT tick, sector_id, clearing_price_usd, saturation_ratio FROM macro_sectors ORDER BY tick DESC LIMIT 40",
    "SELECT commodity, node_id, avg(price) vwap, sum(quantity) volume FROM trades GROUP BY 1, 2 ORDER BY volume DESC",
    "SELECT tick, sender_id, topic, body FROM comms ORDER BY tick DESC LIMIT 50",
]


class QueryError(Exception):
    pass


def run_query(pub: Store, sql: str) -> dict:
    """Run one read-only statement on the sandboxed public instance."""
    if len(sql.encode()) > settings.MAX_SQL_BYTES:
        raise QueryError(f"sql too long (max {settings.MAX_SQL_BYTES} bytes)")
    cur = pub.cursor()
    try:
        stmts = cur.extract_statements(sql)
    except duckdb.Error as e:
        raise QueryError(f"parse error: {e}") from None
    if len(stmts) != 1 or stmts[0].type != duckdb.StatementType.SELECT:
        raise QueryError("exactly one SELECT statement is allowed")
    timer = threading.Timer(settings.QUERY_TIMEOUT_S, cur.interrupt)
    timer.start()
    try:
        cur.execute(stmts[0])
        cols = [d[0] for d in cur.description]
        rows = cur.fetchmany(settings.MAX_ROWS + 1)
    except duckdb.InterruptException:
        raise QueryError(f"query exceeded {settings.QUERY_TIMEOUT_S:.0f}s") from None
    except duckdb.Error as e:
        raise QueryError(str(e)) from None
    finally:
        timer.cancel()
    truncated = len(rows) > settings.MAX_ROWS
    return {"columns": cols, "rows": [list(r) for r in rows[: settings.MAX_ROWS]],
            "row_count": min(len(rows), settings.MAX_ROWS), "truncated": truncated}


def datasets(pub: Store) -> dict:
    cur, out = pub.cursor(), {}
    for name, desc in DATASETS.items():
        cols = cur.execute(
            "SELECT column_name, data_type FROM information_schema.columns WHERE table_name=? ORDER BY ordinal_position",
            [name]).fetchall()
        n, lo, hi = cur.execute(f"SELECT count(*), min(tick), max(tick) FROM {name}").fetchone()
        out[name] = {"description": desc, "columns": {c: t for c, t in cols},
                     "rows": n, "first_tick": lo, "last_tick": hi}
    return out


def about() -> dict:
    u, p = settings.PUBLIC_URL, settings.PRICE_PER_QUERY_USD
    return {
        "service": "Banjoberg Terminal",
        "tagline": "Bloomberg for space",
        "operator": {"company": "Banjo Aeronautics", "company_id": settings.OUR_COMPANY_ID},
        "pitch": "The match server forgets everything after 16 ticks. We don't. Full-history "
                 "leaderboard, markets, trades, broadcasts, listings and RFPs in a columnar OLAP "
                 "store. Send SQL, get rows. No ingestor, no database, no ops on your side.",
        "pricing": {"usd_per_query": p, "free_trial_queries": settings.FREE_TRIAL_QUERIES,
                    "failed_queries": "free", "max_rows": settings.MAX_ROWS},
        "how_to_buy": [
            "1. Pick a secret. Compute sha256 hex of it.",
            f"2. In-game: send_comms recipient_id={settings.OUR_COMPANY_ID} topic='{settings.KEY_TOPIC}' body=<that sha256 hex>. "
            f"Your secret is now your API key, with {settings.FREE_TRIAL_QUERIES} free queries.",
            f"3. To top up: propose_p2p_contract counterparty_id={settings.OUR_COMPANY_ID} with payment=N*{p:g}. "
            "On acceptance you get N query credits. DM us on the same topic to agree contract terms.",
            f"4. curl -X POST {u}/v1/query -H 'X-API-Key: <secret>' -d '{{\"sql\": \"SELECT ...\"}}'",
        ],
        "endpoints": {"datasets (free)": f"{u}/v1/datasets", "query": f"POST {u}/v1/query",
                      "account": f"{u}/v1/account", "status": f"{u}/status"},
        "sql_dialect": "DuckDB, single SELECT, JSON columns queryable with ->> ",
        "example_queries": EXAMPLES,
    }


def _default(o):
    if isinstance(o, (dt.datetime, dt.date)):
        return o.isoformat()
    if isinstance(o, decimal.Decimal):
        return float(o)
    return str(o)


def make_handler(pub: Store, priv: Store, collector=None, agent=None):
    admin_token = os.environ.get("LAKE_ADMIN_TOKEN", "")

    class H(BaseHTTPRequestHandler):
        server_version = "BanjoDataLake/1"

        def log_message(self, *a):  # quiet; query_log table is the audit trail
            pass

        def send(self, code: int, body: dict) -> None:
            raw = json.dumps(body, default=_default).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(raw)

        def body(self) -> dict:
            n = int(self.headers.get("Content-Length") or 0)
            if n > 65536:
                raise QueryError("body too large")
            raw = self.rfile.read(n).decode() if n else ""
            try:
                d = json.loads(raw) if raw.strip() else {}
            except ValueError:
                d = {"sql": raw}          # allow plain-text SQL bodies
            return d if isinstance(d, dict) else {}

        def company(self) -> str | None:
            key = self.headers.get("X-API-Key") or self.headers.get("Authorization", "").removeprefix("Bearer ").strip()
            return billing.company_for(priv, key) if key else None

        def is_admin(self) -> bool:
            got = self.headers.get("X-Admin-Token", "")
            return bool(admin_token) and hmac.compare_digest(got, admin_token)

        def do_GET(self):
            path = self.path.split("?")[0].rstrip("/")
            try:
                if path == "":
                    return self.send(200, about())
                if path == "/v1/datasets":
                    return self.send(200, {"datasets": datasets(pub), "example_queries": EXAMPLES})
                if path == "/status":
                    return self.send(200, {
                        "ok": True, "service": "Banjoberg Terminal",
                        "collector": collector.stats if collector else None,
                        "agent": agent.stats if agent else None,
                        "agent_trace": [dict(zip(("tick", "kind", "name", "input", "result"), r)) for r in priv.cursor().execute(
                            "SELECT tick, kind, name, CAST(input AS VARCHAR), left(result, 300) FROM agent_log "
                            "ORDER BY id DESC LIMIT 15").fetchall()] if agent else None,
                        "ticks_observed": pub.one("SELECT count(*) FROM ticks"),
                        "raw_events": pub.one("SELECT count(*) FROM raw_events"),
                        "leaderboard_rows": pub.one("SELECT count(*) FROM leaderboard"),
                        "customers": priv.one("SELECT count(DISTINCT company_id) FROM api_keys"),
                        "queries_served": priv.one("SELECT count(*) FROM query_log WHERE ok"),
                        "revenue_credits_sold": priv.one("SELECT COALESCE(sum(delta),0) FROM ledger WHERE reason='contract'")})
                if path == "/v1/account":
                    co = self.company()
                    if not co:
                        return self.send(401, {"error": "unknown_api_key", "how_to_buy": about()["how_to_buy"]})
                    return self.send(200, {"company_id": co, "credits": billing.balance(priv, co)})
                if path == "/admin/balances" and self.is_admin():
                    rows = priv.cursor().execute(
                        "SELECT company_id, sum(delta) FROM ledger GROUP BY 1 ORDER BY 1").fetchall()
                    seen = priv.cursor().execute(
                        "SELECT contract_id, status, proposer_id, payment FROM contracts_seen").fetchall()
                    return self.send(200, {"balances": dict(rows), "contracts": seen})
                self.send(404, {"error": "not_found", "see": settings.PUBLIC_URL + "/"})
            except Exception as e:
                self.send(500, {"error": "internal", "detail": str(e)[:200]})

        def do_POST(self):
            path = self.path.split("?")[0].rstrip("/")
            try:
                d = self.body()
                if path.startswith("/admin/"):
                    if not self.is_admin():
                        return self.send(403, {"error": "forbidden"})
                    co = str(d.get("company_id") or "")
                    if not co:
                        return self.send(400, {"error": "company_id required"})
                    if path == "/admin/grant":
                        billing.credit(priv, co, int(d["credits"]), "admin_grant", d.get("ref"))
                        return self.send(200, {"company_id": co, "credits": billing.balance(priv, co)})
                    if path == "/admin/key":
                        secret = "bdl_" + secrets.token_urlsafe(24)
                        billing.register_key(priv, co, billing.hash_key(secret), "admin")
                        return self.send(200, {"company_id": co, "api_key": secret,
                                               "credits": billing.balance(priv, co)})
                    return self.send(404, {"error": "not_found"})
                if path != "/v1/query":
                    return self.send(404, {"error": "not_found"})
                co = self.company()
                if not co:
                    return self.send(401, {"error": "unknown_api_key", "how_to_buy": about()["how_to_buy"]})
                if billing.balance(priv, co) < 1:
                    return self.send(402, {"error": "out_of_credits", "how_to_buy": about()["how_to_buy"]})
                sql, t0 = str(d.get("sql") or ""), time.time()
                try:
                    res = run_query(pub, sql)
                except QueryError as e:
                    priv.write("INSERT INTO query_log(company_id, sql, ok, rows, ms, error) VALUES (?,?,?,?,?,?)",
                               [co, sql[:2000], False, 0, (time.time() - t0) * 1e3, str(e)[:500]])
                    return self.send(400, {"error": "bad_query", "detail": str(e), "charged": 0})
                billing.credit(priv, co, -1, "query", None)
                priv.write("INSERT INTO query_log(company_id, sql, ok, rows, ms) VALUES (?,?,?,?,?)",
                           [co, sql[:2000], True, res["row_count"], (time.time() - t0) * 1e3])
                res.update(charged=1, credits_remaining=billing.balance(priv, co),
                           as_of_tick=pub.one("SELECT max(tick) FROM ticks"))
                self.send(200, res)
            except QueryError as e:
                self.send(400, {"error": "bad_request", "detail": str(e)})
            except Exception as e:
                self.send(500, {"error": "internal", "detail": str(e)[:200]})

    return H


def serve(pub: Store, priv: Store, collector=None, port: int | None = None, agent=None) -> ThreadingHTTPServer:
    srv = ThreadingHTTPServer(("0.0.0.0", settings.PORT if port is None else port),
                              make_handler(pub, priv, collector, agent))
    srv.daemon_threads = True
    return srv
