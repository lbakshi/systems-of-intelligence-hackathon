"""Lake unit tests: all offline, $0."""
import hashlib
import json
import threading
import urllib.error
import urllib.request

import httpx
import pytest

from lake import billing, settings
from lake.api import QueryError, run_query, serve
from lake.collector import Collector
from lake.store import open_private, open_public

FEEDS = {
    "/v1/market/orderbook": {"tick": 8, "orders": [{"id": "ord-1", "company_id": "co-1", "node_id": "leo", "commodity": "lox",
                                                     "side": "sell", "limit_price": 1200.0, "quantity": 5.0}],
                             "recent_trades": [{"id": "fill-1", "tick": 7, "node_id": "leo", "commodity": "lox",
                                                "buyer_id": "co-1", "seller_id": "co-2", "price": 1280.0, "quantity": 12.5}],
                             "macro_economy": {"sectors": {"rare_metals": {"base_price_usd": 105000.0, "clearing_price_usd": 99000.0,
                                                                           "demand_capacity": 138.0, "saturation_ratio": 0.1,
                                                                           "tick_world_supply": 2.0, "unit_label": "tonne"}}}},
    "/v1/comms": {"messages": [{"id": "msg-1", "tick": 7, "sender_id": "co-2", "topic": "lox", "body": "selling"}]},
    "/v1/leaderboard": {"leaderboard": [{"rank": 1, "score": {"company_id": "co-1", "name": "A", "net_economic_value": 5e6, "cash": 4e6}}]},
    "/v1/p2p/listings": {"listings": [{"id": "lst-1", "company_id": "co-2", "service_kind": "haulage", "unit_price": 9.0}]},
    "/v1/rfps": {"rfps": [{"id": "rfp-1"}], "consortiums": [], "public_utilities": []},
    "/v1/catalog": {"spot_prices_by_hub": {"earth": {"lox": 140.4}}, "active_shocks": [], "recent_impacts": []},
}


@pytest.fixture
def stores():
    return open_public(":memory:"), open_private(":memory:")


def collector(pub, priv=None):
    http = httpx.Client(base_url="http://sim", transport=httpx.MockTransport(
        lambda req: httpx.Response(200, json=FEEDS[req.url.path])))
    return Collector(pub, priv, http=http)


def test_collect_is_idempotent_and_typed(stores):
    pub, _ = stores
    c = collector(pub)
    assert c.once() == 8
    assert c.once() is None            # same tick: nothing new
    c.last_tick = -1
    c.once()                           # full re-poll must not duplicate
    q = lambda s: run_query(pub, s)["rows"]
    assert q("SELECT count(*) FROM trades") == [[1]]
    assert q("SELECT tick, price, quantity FROM trades") == [[7, 1280.0, 12.5]]
    assert q("SELECT name, net_economic_value FROM leaderboard") == [["A", 5e6]]
    assert q("SELECT clearing_price_usd FROM macro_sectors") == [[99000.0]]
    assert q("SELECT side, limit_price FROM orders") == [["sell", 1200.0]]
    assert q("SELECT body FROM comms") == [["selling"]]
    assert q("SELECT price FROM spot_prices WHERE hub='earth' AND commodity='lox'") == [[140.4]]


@pytest.mark.parametrize("sql", [
    "DROP TABLE leaderboard",
    "SELECT 1; SELECT 2",
    "INSERT INTO ticks(tick) VALUES (1)",
    "ATTACH 'x.db'",
    "COPY ticks TO '/tmp/x.csv'",
    "SELECT * FROM read_csv('/etc/passwd')",
    "SELECT * FROM read_text('/etc/passwd')",
    "PRAGMA database_list",
    "SET memory_limit='100GB'",
    "INSTALL httpfs",
])
def test_sandbox_rejects(stores, sql):
    with pytest.raises(QueryError):
        run_query(stores[0], sql)


def test_private_data_unreachable_from_public(stores):
    pub, priv = stores
    billing.register_key(priv, "co-9", billing.hash_key("s3cret"), "test")
    for t in ("api_keys", "ledger", "company_packets"):
        with pytest.raises(QueryError):
            run_query(pub, f"SELECT * FROM {t}")


def test_billing_dm_contract_and_idempotency(stores):
    _, priv = stores
    h = hashlib.sha256(b"my-secret").hexdigest()
    billing.on_dm(priv, {"id": "msg-1", "sender_id": "co-7", "topic": "other", "body": h})
    assert billing.company_for(priv, "my-secret") is None
    for _ in range(2):   # replayed DM must not double the free trial
        billing.on_dm(priv, {"id": "msg-2", "sender_id": "co-7", "topic": settings.KEY_TOPIC, "body": f"key: {h}"})
    assert billing.company_for(priv, "my-secret") == "co-7"
    assert billing.balance(priv, "co-7") == settings.FREE_TRIAL_QUERIES
    c = {"id": "p2p-1", "status": "proposed", "proposer_id": "co-7", "payment": 10 * settings.PRICE_PER_QUERY_USD}
    billing.on_contracts(priv, [c], 5)
    assert billing.balance(priv, "co-7") == settings.FREE_TRIAL_QUERIES   # not paid until accepted
    for _ in range(3):
        billing.on_contracts(priv, [dict(c, status="active")], 6)
    assert billing.balance(priv, "co-7") == settings.FREE_TRIAL_QUERIES + 10
    billing.on_contracts(priv, [{"id": "p2p-2", "status": "active", "proposer_id": settings.OUR_COMPANY_ID, "payment": 1e6}], 6)
    assert billing.balance(priv, settings.OUR_COMPANY_ID) == 0          # our own proposals never mint credits


def test_http_paywall(stores, monkeypatch):
    pub, priv = stores
    monkeypatch.setattr(settings, "FREE_TRIAL_QUERIES", 1)
    collector(pub).once()
    billing.register_key(priv, "co-7", billing.hash_key("k"), "test")
    srv = serve(pub, priv, port=0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"

    def call(path, sql=None, key=None):
        req = urllib.request.Request(base + path, data=json.dumps({"sql": sql}).encode() if sql else None,
                                     headers={"X-API-Key": key} if key else {})
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, json.load(r)
        except urllib.error.HTTPError as e:
            return e.code, json.load(e)

    try:
        assert call("/")[1]["pricing"]["usd_per_query"] == settings.PRICE_PER_QUERY_USD
        assert call("/v1/datasets")[1]["datasets"]["trades"]["rows"] == 1
        assert call("/v1/query", "SELECT 1")[0] == 401
        assert call("/v1/query", "SELECT 1", "wrong")[0] == 401
        code, bad = call("/v1/query", "DROP TABLE ticks", "k")
        assert code == 400 and bad["charged"] == 0                      # failed queries are free
        code, ok = call("/v1/query", "SELECT count(*) AS n FROM leaderboard", "k")
        assert code == 200 and ok["rows"] == [[1]] and ok["credits_remaining"] == 0
        assert call("/v1/query", "SELECT 1", "k")[0] == 402             # out of credits
        assert call("/admin/balances")[0] == 404                        # admin disabled without a token
    finally:
        srv.shutdown()
