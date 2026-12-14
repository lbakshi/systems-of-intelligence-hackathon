"""Spending limits, the repair guard and flights. Fake game server, $0."""
import re
import sqlite3
import sys
import threading
import time

import httpx
import pytest

from agents import flights, guard, tools
from agents.flights import Flights
from agents.guard import Guard, find_alarms, plan_repairs
from agents.orders import Desk, Refused
from ground import db
from ground.client import SpaceRaceError


def craft(label, node="leo_return", health=1.0, kwh=130.0, **kw):
    return {"label": label, "assembly_id": f"asm-{abs(hash(label)) % 10**6}", "node_id": node, "health": health, "battery_kwh": kwh,
            "in_transit": False, "link_tier": "high_gain_pass", "bus_temp_k": 310.0, **kw}


class Game:
    def __init__(self, path):
        self.path, self.seq, self.epoch, self.sent, self.error = path / "g.db", 0, 1, [], None
        self.db = db.connect(self.path)
        self.deals, self.debris = [], 1.0
        code = (tools.ROOT / "ops/flight_sw/ascent_heavy_v2.py").read_text()
        self.telem = {k: "" for k in re.findall(r'telem\["(\w+)"\]', code)}

    def open(self):
        c = sqlite3.connect(self.path, check_same_thread=False)
        c.row_factory = sqlite3.Row
        return c

    def put(self, kind, tick, data):
        self.seq += 1
        db.store_packet(self.db, self.epoch, {"seq": self.seq, "tick": tick, "kind": kind, "data": data})

    def pulse(self, tick, *assemblies, cash=20e6):
        self.put("telemetry_pulse", tick, {"cash": cash, "assemblies": list(assemblies)})

    def receipt(self, tick, summary, ok=True):
        self.put("action_receipt", tick, {"ok": ok, "summary": summary})

    def catalog(self):
        return {"spot_prices_by_hub": {"earth_uchinoura": {"lox": 100.0}},
                "nodes": [{"id": n, "orbital_debris_t": self.debris} for n in ("leo_return", "leo_freeflyer", "eml4_shipyard")]}

    def get(self, path):
        if path == "/v1/schema":
            return {"flight_computer_docs": {"telem_keys": self.telem}}
        return {"contracts": self.deals}

    def actions(self, actions, idempotency_key):
        if self.error:
            raise self.error
        self.sent.append((idempotency_key, actions))
        return {"ok": True, "deduplicated": True}


@pytest.fixture
def g(tmp_path, monkeypatch):
    monkeypatch.setenv("ACT_LOCK", str(tmp_path / "lock"))
    game = Game(tmp_path)
    game.pulse(100)
    return game


def desk(g, live=True):
    return Desk(g.path.parent, g, g.open, live)


def act(g, d, *actions, id="o1", **kw):
    return tools.run(g, None, "act", {"reason": "r", "actions": list(actions), **kw}, call_id=id, desk=d)


# -- spending limits ---------------------------------------------------------
def test_cash_floor_and_order_limit(g):
    g.pulse(101, cash=11_000_000)
    with pytest.raises(Refused, match="cash floor"):
        desk(g).commit("a", 1_000_001, "x")
    desk(g).commit("a", 1_000_000, "x")            # exactly down to the floor
    with pytest.raises(Refused, match="cash floor"):
        desk(g).commit("b", 1, "x")                # the first one may not have left our balance yet
    g.pulse(800, cash=100_000_000)
    with pytest.raises(Refused, match="limit for one order"):
        desk(g).commit("d", 8_000_001, "x")
    desk(g).commit("d", 8_000_000, "x")


def test_below_the_floor_free_orders_work_but_borrowing_does_not(g):
    g.pulse(101, cash=5_000_000)
    assert not act(g, desk(g), {"kind": "set_policy", "assembly_id": "a"})[1]
    text, bad = act(g, desk(g), {"kind": "draw_credit", "amount": 1}, id="o2")
    assert bad and "borrow" in text and len(g.sent) == 1
    text, bad = act(g, desk(g), {"kind": "spot_trade", "commodity": "lox", "delta_tonnes": 1}, id="o3")
    assert bad and "cash floor" in text and len(g.sent) == 1


def test_a_flight_still_spending_counts_against_the_floor_and_survives_a_restart(g):
    desk(g).commit("f1", 8_000_000, "flight")
    g.pulse(200)                                   # long after, but the flight hasn't spent it all
    d = desk(g)                                    # a new desk, as after a restart
    d.in_flight = lambda: {"f1"}
    with pytest.raises(Refused, match="cash floor"):
        d.commit("o2", 3_000_000, "x")
    d.in_flight = set
    d.commit("o2", 3_000_000, "x")                 # it finished, so our cash balance is the whole story


def test_prices_buying_and_unknown_costs(g):
    d = desk(g)
    assert d.quote([{"kind": "spot_trade", "commodity": "lox", "delta_tonnes": 10, "node_id": "earth"}]) == pytest.approx(1350)
    assert d.quote([{"kind": "spot_trade", "commodity": "lox", "delta_tonnes": -10}]) == 0
    g.receipt(100, "packed payload kit 'k' (kit-1, blueprint Compute-LEO-1, 13.2t) at earth_uchinoura for $250,000")
    assert d.quote([{"kind": "build_assembly", "blueprint_id": "Compute-LEO-1"}]) == 250_000
    text, bad = act(g, d, {"kind": "build_earth_pad", "spaceport_id": "x"})
    assert bad and "max_cost_usd" in text and g.sent == []
    assert not act(g, d, {"kind": "build_earth_pad", "spaceport_id": "x"}, max_cost_usd=1e6)[1]
    assert act(g, d, {"kind": "build_earth_pad", "spaceport_id": "x"}, id="o2", max_cost_usd=float("nan"))[1]


@pytest.mark.parametrize("action", [
    {"kind": "draw_credit", "amount": 1},
    {"kind": "transfer_cargo", "to_company_id": "co-1", "node_id": "n", "cargo": {"lox": 1}},
    {"kind": "set_trusted_peers", "allow_all_transfers": True},
    {"kind": "accept_p2p_contract", "contract_id": "p1"},
])
def test_never_allowed(g, action):
    g.deals = [{"id": "p1", "terms": {"kind": "software_license", "program_id": "ken_ascent_heavy_v1"}}]
    text, bad = act(g, desk(g), action, max_cost_usd=0)
    assert bad and "REFUSED" in text and g.sent == []


def test_power_between_our_own_stations_is_allowed(g):
    assert not act(g, desk(g), {"kind": "transfer_power", "from_assembly_id": "a", "to_assembly_id": "b", "kwh": 60})[1]


def test_no_spending_when_the_feed_is_stale(g):
    g.db.execute("UPDATE packets SET received_at = datetime('now', '-5 minutes')")
    assert "feed is down" in act(g, desk(g), {"kind": "spot_trade", "commodity": "lox", "delta_tonnes": 1})[0]


def test_retry_of_an_order_that_may_have_landed_is_never_called_unsent(g):
    d, order = desk(g), {"kind": "spot_trade", "commodity": "lox", "delta_tonnes": 1}
    g.error = httpx.ReadTimeout("lost reply")
    with pytest.raises(httpx.ReadTimeout):
        act(g, d, order)
    g.error = None
    g.db.execute("UPDATE packets SET received_at = datetime('now', '-5 minutes')")
    text, bad = act(g, desk(g), order)
    assert not bad and g.sent[0][0] == "banjo-agent-o1"


def test_outright_refusal_gives_the_money_back(g):
    d = desk(g)
    g.error = SpaceRaceError(422, "bad")
    assert act(g, d, {"kind": "spot_trade", "commodity": "lox", "delta_tonnes": 1})[1]
    assert d.commitments["o1"]["usd"] == 0


def test_orders_off_sends_and_commits_nothing(g):
    d = desk(g, live=False)
    assert "ORDERS ARE OFF" in act(g, d, {"kind": "spot_trade", "commodity": "lox", "delta_tonnes": 1})[0]
    with pytest.raises(Refused):
        d.send("k", [])
    assert g.sent == [] and d.commitments == {}


def test_receipts_are_returned_with_the_order(g):
    def actions(actions, idempotency_key):
        g.receipt(101, "bought 1t lox")
        return {"ok": True}
    g.actions = actions
    assert desk(g).send("k", [{}])[1][0]["summary"] == "bought 1t lox"


# -- repairs -----------------------------------------------------------------
def kinds(orders): return [(o["kind"], o.get("assembly_id") or o["from_assembly_id"]) for o in orders]


def test_repair_station_comes_first_and_is_recharged_before_it_runs_flat():
    p = {"assemblies": [craft("compute-8f", health=0.85, kwh=10), craft("compute-9a", health=0.3), craft("compute-9b", health=0.9)]}
    got = kinds(plan_repairs(p, 5, {}))
    assert got[0][0] == "transfer_power"
    assert [x for x in got if x[0] == "repair_assembly"] == [("repair_assembly", "compute-8f"), ("repair_assembly", "compute-9a"),
                                                             ("repair_assembly", "compute-9b")]


def test_no_repairs_beyond_the_power_we_have():
    p = {"assemblies": [craft("compute-8f", kwh=20)] + [craft(f"compute-9{c}", health=0.8, kwh=10) for c in "abc"]}
    assert kinds(plan_repairs(p, 5, {})) == [("repair_assembly", "compute-9a")]


def test_no_orders_without_a_repair_station_or_contact():
    worn = craft("compute-9a", health=0.5)
    assert plan_repairs({"assemblies": [worn]}, 5, {}) == []
    assert plan_repairs({"assemblies": [worn, craft("compute-8f", health=0.03)]}, 5, {}) == []
    assert plan_repairs({"assemblies": [{**worn, "link_tier": "none"}, craft("compute-8f")]}, 5, {}) == []


def ready(g, live=True):
    """A guard past its opening look round."""
    gd = Guard(desk(g, live), threading.Event())
    gd.step()
    g.pulse(100 + guard.STANDBY_TICKS)
    gd.step()
    return gd


def test_guard_repairs_when_nobody_else_does(g):
    gd = ready(g)
    g.pulse(120, craft("compute-8f"), craft("compute-9a", health=0.9))
    gd.step()
    assert kinds(g.sent[0][1]) == [("repair_assembly", "compute-9a")]


def test_guard_stands_by_for_another_watcher_then_takes_over(g):
    gd = ready(g)
    worn = craft("compute-9a", health=0.9)
    g.receipt(119, "robotic repair restored asm-1 to 100% (+10%, 6 kWh, 0.50t parts)")
    g.pulse(120, craft("compute-8f"), worn)
    gd.step()
    assert g.sent == [] and gd.status["other_repair_watcher_seen"]
    g.pulse(133, craft("compute-8f"), worn)
    gd.step()
    assert len(g.sent) == 1
    g.receipt(134, f"robotic repair restored {worn['assembly_id']} to 100% (+10%, 6 kWh, 0.50t parts)")
    g.pulse(140, craft("compute-8f"), worn)
    gd.step()
    assert len(g.sent) == 2  # its own receipt doesn't make it stand by


def test_guard_with_orders_off_only_watches(g):
    gd = ready(g, live=False)
    g.pulse(120, craft("compute-8f"), craft("compute-9a", health=0.9))
    assert gd.step() and g.sent == []


def test_guard_survives_a_server_rollback(g):
    gd = ready(g)
    g.epoch, g.seq = 2, 0
    g.pulse(50, craft("compute-8f"), craft("compute-9a", health=0.9))
    gd.step()
    g.pulse(63, craft("compute-8f"), craft("compute-9a", health=0.9))
    gd.step()
    assert len(g.sent) == 1


def test_alarms_name_the_limit_that_is_failing_and_wake_the_cfo(g):
    gd = ready(g)
    g.receipt(119, "off-Earth robotic repair at 'leo_return' requires 1.24t structural_parts (have 60.46t) + 0.31t avionics (have 0.10t)", ok=False)
    g.pulse(120, craft("compute-8f", kwh=5), craft("compute-9a", health=0.5))
    gd.step()
    said = " ".join(gd.take_alarms())
    assert gd.wake.is_set() and "out of avionics (0.10 t" in said and "down to 5 kWh" in said and "spare parts" not in said
    g.pulse(121, craft("compute-8f", kwh=5), craft("compute-9a", health=0.5))
    gd.step()
    assert gd.take_alarms() == []  # not repeated every tick


def test_lost_station_alarm():
    before = {"cash": 2e6, "assemblies": [craft("compute-8f"), craft("compute-9a")]}
    out = find_alarms({"cash": 2e6, "assemblies": [craft("compute-9a")]}, before, [])
    assert "robot:leo_return" in out and "lost:compute-8f" in out


# -- flights -----------------------------------------------------------------
SUPPLY = {"mission": "supply", "why": "x", "node": "leo_return", "goods": {"silicon": 20}, "blueprints": ["Compute-LEO-1"]}


def fleet(g, live=True, script="print('ok')"):
    f = Flights(g.path.parent, desk(g, live), threading.Event())
    f.command = lambda rec: [sys.executable, "-c", script]
    return f


@pytest.fixture(autouse=True)
def recorder(monkeypatch):
    monkeypatch.setattr(flights, "recorder_age", lambda: 1)


def test_no_flight_without_a_working_recorder(g, monkeypatch):
    monkeypatch.setattr(flights, "recorder_age", lambda: None)
    with pytest.raises(Refused, match="recorder"):
        fleet(g).start("c1", SUPPLY, "")


def landed(f):
    for _ in range(300):
        if f.news():
            return f.news()[0]
        time.sleep(0.02)
    raise AssertionError("never finished")


def test_flight_runs_once_with_an_unused_number(g):
    f = fleet(g)
    assert "heavy-504" in f.start("c1", SUPPLY, "reserved heavy-29 and heavy-503")
    done = landed(f)
    assert done["state"] == "finished" and done["args"] == ["supply.py", "504", "leo_return", "silicon=20", "Compute-LEO-1"]
    assert "already ordered" in f.start("c1", SUPPLY, "")
    assert f.desk.commitments["c1"]["usd"] > 800_000
    f.mark_reported([done])
    assert fleet(g).news() == []


def test_stopped_flight_reports_its_log(g):
    f = fleet(g, script="raise SystemExit('STOP at launch: weather')")
    f.start("c1", SUPPLY, "")
    done = landed(f)
    assert done["state"] == "stopped early" and "STOP at launch" in done["result"]


def test_flight_limit_and_restart_is_reported_not_repeated(g, monkeypatch):
    monkeypatch.setattr("agents.flights.MAX_FLIGHTS", 1)
    f = fleet(g, script="import time; time.sleep(2)")
    f.start("c1", SUPPLY, "")
    with pytest.raises(Refused, match="under way"):
        f.start("c2", SUPPLY, "")
    after = fleet(g)
    assert after.news()[0]["state"] == "interrupted" and not after.flying()
    assert "already ordered" in after.start("c1", SUPPLY, "")


def test_flight_checks(g):
    f = fleet(g)
    for bad in ({"goods": {"silicon": 60}}, {"goods": {"gold": 1}}, {"goods": {"silicon": -5}}, {"blueprints": ["Compute-Fab-1"]}, {"node": None}):
        with pytest.raises(ValueError):
            f.start("c", {**SUPPLY, **bad}, "")
    g.debris = 70.0
    f.desk._catalog = (0, {})
    with pytest.raises(Refused, match="debris"):
        f.start("c", SUPPLY, "")
    assert f.flights == {} and f.desk.commitments == {}


def test_carry_needs_time_to_prepare(g):
    trip = {"mission": "carry", "why": "x", "dest": "eml4_shipyard", "lox_t": 80, "lh2_t": 14, "blueprints": ["Compute-High-1", "Compute-Fab-1"]}
    f = fleet(g)
    with pytest.raises(ValueError, match="ticks away"):
        f.start("c", {**trip, "windows": [{"depart_tick": 110, "tof_hours": 124}]}, "")
    f.start("c", {**trip, "windows": [{"depart_tick": 170, "tof_hours": 130}, {"depart_tick": 150, "tof_hours": 124}]}, "heavy-1")
    assert landed(f)["args"] == ["clean_orbit.py", "carry", "501", "eml4_shipyard", "80", "14", "150:124,170:130", "Compute-High-1", "Compute-Fab-1"]


def test_flight_with_orders_off_buys_nothing(g):
    f = fleet(g, live=False)
    assert "ORDERS ARE OFF" in f.start("c1", SUPPLY, "") and f.flights == {}


def test_scripts_do_not_get_our_other_keys(g, monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "secret")
    f = fleet(g, script="import os; print(os.environ.get('GITHUB_TOKEN'), os.environ['BANJO_LIVE'])")
    f.start("c1", SUPPLY, "")
    assert landed(f)["result"].strip() == "None 1"


def test_manuals_are_our_saved_copies():
    for page in ("actions", "physics", "protocol", "flight-vm"):
        text, bad = tools.run(None, None, "read", {"path": f"/docs/{page}"}, call_id="x")
        assert not bad and text.startswith("# Space Race")


def test_no_launch_when_the_server_drops_a_value_our_code_reads(g):
    del g.telem["local_g_ms2"]
    with pytest.raises(Refused, match="local_g_ms2"):
        fleet(g).start("c1", SUPPLY, "")


def test_fuel_flight_can_add_avionics(g):
    f = fleet(g)
    f.start("c1", {"mission": "fuel", "why": "x", "lox_t": 40, "lh2_t": 7, "goods": {"avionics": 3}}, "")
    assert landed(f)["args"] == ["clean_orbit.py", "supply", "501", "40", "7", "3"]


def test_order_check_proves_orders_arrive_once(g, tmp_path):
    g.pulse(50, craft("compute-35f"), craft("compute-35a"))
    d = Desk(tmp_path, g, g.open, live=True)
    replies = iter([{"ok": True, "deduplicated": False}, {"ok": True, "deduplicated": True}])

    def actions(batch, idempotency_key):
        g.sent.append((idempotency_key, batch))
        reply = next(replies)
        if not reply["deduplicated"]:
            g.receipt(51, "updated policy on asm-1")
        return reply
    g.actions = actions
    assert d.check_orders() == "ok"
    assert g.sent[0] == g.sent[1] and g.sent[0][1][0]["assembly_id"] == craft("compute-35a")["assembly_id"]


def test_select_finds_list_items_by_name():
    value = {"nodes": [{"id": "leo_return", "debris": 3}], "actions": [{"kind": "fly", "fields": 1}]}
    assert tools._select(value, "nodes.leo_return.debris") == 3 and tools._select(value, "actions.fly.fields") == 1
    assert tools._select(value, "nodes.0.id") == "leo_return"
    with pytest.raises(KeyError, match="leo_return"):
        tools._select(value, "nodes.mars")


def test_guard_repairs_beam_stations_before_rockets():
    p = {"cash": 2e7, "assemblies": [craft("compute-8f"), craft("heavy-9", health=0.9), craft("beam-3", health=0.9)]}
    assert [o["assembly_id"] for o in plan_repairs(p, 1, {})] == ["beam-3", "heavy-9"]


def test_beam_flight(g):
    f = fleet(g)
    f.start("c1", {"mission": "beam", "why": "x", "count": 6}, "")
    assert landed(f)["args"] == ["beam.py", "501", "5010", "6"]
    with pytest.raises(ValueError, match="1 to 6"):
        f.start("c2", {"mission": "beam", "why": "x", "count": 7}, "")


def test_geo_flight(g):
    f = fleet(g)
    f.start("c1", {"mission": "geo", "why": "x"}, "")
    a = landed(f)
    assert a["args"][:3] == ["geo.py", "501", "5010"] and re.match(r"\d+:\d+", a["args"][3]) and 3_700_000 < a["usd"] < 4_000_000
    with pytest.raises(ValueError, match="no other fields"):
        f.start("c2", {"mission": "geo", "why": "x", "goods": {"silicon": 1}}, "")


def test_digest_groups_routine_events_and_keeps_failures():
    from agents import digest
    P = lambda i, ok, text: {"seq": i, "tick": i, "kind": "action_receipt", "data": {"ok": ok, "summary": text}}
    got = digest.events([P(i, True, f"robotic repair restored asm-{i} to 100% (+{i}%)") for i in range(300)] + [P(301, False, "insufficient lox")])
    assert len(got) == 2 and "insufficient lox" in got[0] and "(x300, ticks 0 to 299)" in got[1]


def test_digest_snapshot_and_plan_change(g):
    from agents import digest
    g.pulse(140, craft("beam-1", node="geo_ring", health=0.5), craft("beam-2", node="geo_ring"), cash=21e6)
    text = digest.snapshot(g.open(), g)
    assert "Cash $21,000,000" in text and "geo_ring: 2 beam. Weakest beam-1 50%" in text and "Cash change $25,000" in text
    change = digest.plan_change("a\nb\nc", "a\nB\nc")
    assert "+B" in change and "-b" in change and "\na" not in change


def test_two_flights_at_once_but_not_three(g, monkeypatch):
    f = fleet(g)
    gate = threading.Event()
    monkeypatch.setattr(f, "_fly", lambda x: gate.wait(5))
    trip = {"mission": "beam", "why": "x", "count": 1}
    f.start("a", trip, ""); f.start("b", trip, "")
    assert [x["n"] for x in f.flying()] == [501, 502]
    with pytest.raises(Refused, match="At most 2"):
        f.start("c", trip, "")
    gate.set()
