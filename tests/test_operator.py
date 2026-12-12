"""CEO operator guard: scope, caps, lineage. No network, no model calls."""
import json
from types import SimpleNamespace as NS

import pytest

from agents import operator as op
from lake.store import open_private, open_public


class FakeGame:
    def __init__(self):
        self.sent = []

    def actions(self, actions, idempotency_key=None):
        self.sent.append((idempotency_key, actions))
        return {"ok": True, "queued": len(actions)}


@pytest.fixture
def oper(tmp_path, monkeypatch):
    monkeypatch.delenv("CEO_GITHUB_TOKEN", raising=False)
    pub, priv = open_public(tmp_path / "l.duckdb"), open_private(tmp_path / "p.duckdb")
    pub.writemany("INSERT INTO spot_prices(tick, hub, commodity, price) VALUES (?,?,?,?)",
                  [(100, "earth_uchinoura", "structural_parts", 3400.0), (100, "earth_mojave", "structural_parts", 3600.0)])
    pub.write("INSERT INTO ticks(tick) VALUES (100)")
    game = FakeGame()
    return op.Operator(pub, priv, game=game, llm=NS()), game, priv


def test_fleet_actions_and_banjoberg_listings_are_refused(oper):
    o, game, _ = oper
    for bad in ({"kind": "launch_transit", "assembly_id": "asm-1"}, {"kind": "scrap_assembly", "assembly_id": "asm-1"},
                {"kind": "repair_assembly", "assembly_id": "asm-1"}, {"kind": "draw_credit", "amount": 1e6},
                {"kind": "cancel_listing", "listing_id": "lst-1"},
                {"kind": "publish_service_listing", "service_kind": "survey_intel", "node_id": "earth", "unit_price": 1, "capacity": 1, "description": "x"},
                {"kind": "propose_p2p_contract", "counterparty_id": "co-36927", "terms": {}, "payment": 1, "duration_ticks": 10}):
        assert o.send(100, [bad], "test", None, {"lst-1"}).startswith("error"), bad
    assert game.sent == []


def test_caps_and_a_good_order(oper):
    o, game, priv = oper
    buy = {"kind": "spot_trade", "node_id": "earth", "commodity": "structural_parts", "delta_tonnes": 10}
    assert o.send(100, [buy], "stock parts", None, set()).startswith("sent")         # 10 t x ~$3.5k x 1.15 = ~$40k
    assert len(game.sent) == 1 and game.sent[0][1] == [buy]
    huge = dict(buy, delta_tonnes=500)                                                # ~$2M, over the per-pulse cap
    assert "per-pulse cap" in o.send(101, [huge], "too big", None, set())
    unknown = dict(buy, commodity="unobtainium")
    assert "cannot estimate" in o.send(102, [unknown], "x", None, set())
    assert len(game.sent) == 1
    assert priv.one("SELECT count(*) FROM decisions WHERE actor='ceo-operator'") == 1
    assert priv.one("SELECT count(*) FROM alerts WHERE kind='operator'") == 1
    assert o.spent(100) > 30000


def test_window_cap(oper, monkeypatch):
    o, game, _ = oper
    monkeypatch.setattr(op, "CAP_WINDOW", 50000.0)
    buy = {"kind": "spot_trade", "node_id": "earth", "commodity": "structural_parts", "delta_tonnes": 10}
    assert o.send(100, [buy], "1", None, set()).startswith("sent")
    assert "cap per" in o.send(101, [buy], "2", None, set())
    assert len(game.sent) == 1


def test_off_switch(oper):
    o, _, _ = oper
    o.set_live(False)
    assert o.live() is False
    o.set_live(True)
    assert o.live() is True
