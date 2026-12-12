"""Internal joined queries: public x private in one SELECT, internal key only. All offline, $0."""
import json
import threading
import urllib.error
import urllib.request

import pytest

from lake import billing, settings
from lake.api import QueryError, run_joined_query, run_query, serve
from lake.store import open_private, open_public

JOIN = ("SELECT f.tick, f.cash, m.clearing_price_usd FROM private.finance f "
        "JOIN public.macro_sectors m ON m.tick = f.tick ORDER BY f.tick")


@pytest.fixture
def stores():
    pub, priv = open_public(":memory:"), open_private(":memory:")
    pub.writemany("INSERT INTO macro_sectors(tick, sector_id, clearing_price_usd) VALUES (?,?,?)",
                  [(10, "compute", 50.0), (11, "compute", 55.0), (12, "compute", 60.0)])
    priv.writemany("INSERT INTO company_packets(stream_epoch, seq, tick, kind, data) VALUES (1,?,?,?,?)",
                   [(1, 10, "telemetry_pulse", json.dumps({"cash": 1000.0})),
                    (2, 12, "telemetry_pulse", json.dumps({"cash": 1500.0}))])
    billing.register_key(priv, "co-7", billing.hash_key("rival"), "test")
    return pub, priv


def test_joined_select_matches_on_tick(stores):
    pub, priv = stores
    res = run_joined_query(pub, priv, JOIN)
    assert res["columns"] == ["tick", "cash", "clearing_price_usd"]
    assert res["rows"] == [[10, 1000.0, 50.0], [12, 1500.0, 60.0]]


@pytest.mark.parametrize("sql", [
    "SELECT * FROM finance",                                    # unqualified: ambiguous, refused
    "SELECT * FROM main.finance",
    "SELECT * FROM private.no_such_table",
    "SELECT * FROM public.finance",                             # private view is not in the public store
    "SELECT * FROM private.finance; SELECT 1",
    "DROP TABLE private.finance",
    "SELECT * FROM read_text('/etc/passwd')",
    "COPY (SELECT * FROM private.finance) TO '/tmp/x.csv'",
])
def test_joined_rejects(stores, sql):
    with pytest.raises(QueryError):
        run_joined_query(*stores, sql)


def test_joined_is_sandboxed_and_capped(stores, monkeypatch):
    pub, priv = stores
    with pytest.raises(QueryError):
        run_joined_query(pub, priv, "SELECT f.tick FROM private.finance f, read_csv('/etc/passwd') x")
    monkeypatch.setattr(settings, "MAX_JOIN_SOURCE_ROWS", 3)
    with pytest.raises(QueryError, match="at most 3"):
        run_joined_query(pub, priv, JOIN)


def test_public_instance_never_gains_private_tables(stores):
    pub, priv = stores
    run_joined_query(pub, priv, JOIN)
    for sql in ("SELECT * FROM private.finance", "SELECT * FROM finance", "SELECT * FROM api_keys"):
        with pytest.raises(QueryError):
            run_query(pub, sql)


def test_http_joined_needs_internal_key(stores, monkeypatch):
    pub, priv = stores
    monkeypatch.setattr(settings, "INTERNAL_KEY", "team-secret")
    billing.credit(priv, "co-7", 5, "admin_grant", "t")
    srv = serve(pub, priv, port=0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"

    def call(body, key):
        req = urllib.request.Request(base + "/v1/query", data=json.dumps(body).encode(), headers={"X-API-Key": key})
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, json.load(r)
        except urllib.error.HTTPError as e:
            return e.code, json.load(e)

    try:
        code, ok = call({"sql": JOIN, "db": "joined"}, "team-secret")
        assert code == 200 and ok["rows"] == [[10, 1000.0, 50.0], [12, 1500.0, 60.0]] and ok["charged"] == 0
        for db in ("joined", "private"):
            code, err = call({"sql": JOIN, "db": db}, "rival")
            assert code == 403 and err["error"] == "forbidden" and err["charged"] == 0
        assert billing.balance(priv, "co-7") == 5                       # refusals cost nothing
        code, err = call({"sql": JOIN}, "rival")                        # public store has no private schema
        assert code == 400 and billing.balance(priv, "co-7") == 5
    finally:
        srv.shutdown()
