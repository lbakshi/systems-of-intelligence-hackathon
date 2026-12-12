from datetime import datetime

from dashboard.advisor import analyze, demand_price, robust_trend, slope, thermal_band
from dashboard.collector import diff_samples, rec_key


def test_demand_curve_matches_live_sample():
    # /v1/market/macro at tick 867: supply 58.572, cap 93.255 -> $440.26
    assert abs(demand_price(620.0, 58.572126336442736, 93.255) - 440.26) < 0.05


def test_thermal_bands():
    assert thermal_band(326.6)[0] == "ok"
    assert thermal_band(388.2)[0] == "warn"
    assert thermal_band(396.0)[0] == "critical"
    assert thermal_band(210.0)[0] == "critical"


def test_slope():
    hist = [{"tick": t, "nev": 100.0 + 5 * t} for t in range(10)]
    assert slope(hist, "nev") == 5.0


def _state():
    hist = []
    for i, t in enumerate(range(100, 121)):
        hist.append({"tick": t, "nev": 3e6 + 10_000 * i, "cash": 1.5e6 + 15_000 * i,
                     "rev_compute": 1e6 + 18_000 * i, "rev_beamed": 0.0, "dsn": 43_000.0,
                     "assemblies": {"compute-2": {"health": 0.90 - 0.01 * i},
                                    "heavy-4": {"health": 0.92}}})
    return {
        "tick": 120, "tick_s": 2.5, "history": hist, "rank": 40, "n_companies": 3,
        "company": {"net_economic_value": 3.2e6, "cash": 1.8e6, "credit_debt": 0.0, "dsn_downlink_cost": 43_000.0},
        "pulse": {"orbital_compute_revenue_usd": 1.36e6, "assemblies": [
            {"label": "compute-2", "node_id": "leo_freeflyer", "health": 0.70, "bus_temp_k": 326.6, "power_ratio": 1.0},
            {"label": "heavy-4", "node_id": "sel1_sentinel", "health": 0.92, "bus_temp_k": 388.2, "power_ratio": 1.0},
        ], "home_weather": {"clearance": "clear"}},
        "macro": {"sectors": {
            "orbital_compute": {"base_price_usd": 620.0, "clearing_price_usd": 440.26, "demand_capacity": 93.255,
                                "tick_world_supply": 58.57, "saturation_ratio": 0.628},
            "beamed_energy": {"base_price_usd": 480.0, "clearing_price_usd": 461.36, "demand_capacity": 118.96,
                              "tick_world_supply": 7.39, "saturation_ratio": 0.062}}},
        "nodes": {"leo_freeflyer": {"debris_t": 3.9}, "sso_polar": {"debris_t": 126.9}},
        "board": [{"rank": 1, "name": "teamx", "nev": 4_159_271.0, "orbit": False},
                  {"rank": 40, "name": "Banjo", "nev": 3.2e6, "orbit": True}],
    }


def test_analyze_flags_and_economics():
    out = analyze(_state(), now=datetime(2026, 12, 12, 12, 0), deadline=datetime(2026, 12, 12, 15, 0))
    m = out["metrics"]
    assert abs(m["rev_rate"] - 18_000) < 1e-6
    assert m["ticks_to_deadline"] == 4320
    titles = " | ".join(r["title"] for r in out["recommendations"])
    assert "heavy-4 bus 388 K" in titles          # thermal throttle band on the spent vehicle
    assert "compute-2 wrecks in" in titles        # 1%/tick decline -> ~65 ticks
    assert "Avoid high-debris orbits" in titles
    mc = out["market"]["marginal"]["compute_cluster"]
    # Adding a cluster cannibalises our own price, so it is worth less than 4.5 x price.
    assert 0 < mc["delta_rev_per_tick"] < 4.5 * 440.26
    assert out["launch"]["nev_payback_ticks"] > 0
    # No bus-temp alerts for nominal stations.
    assert not any("compute-2 bus" in r["title"] for r in out["recommendations"])


def test_blocked_business_not_recommended():
    out = analyze(_state(), now=datetime(2026, 12, 12, 12, 0), deadline=datetime(2026, 12, 12, 15, 0))
    assert not any("transmitter" in r["title"] for r in out["recommendations"])
    assert out["market"]["marginal"]["power_transmitter"]["blocked"]
    assert set(out["metrics"]["windows"]) == {"1m", "5m", "15m"}


def test_diff_samples_and_rec_key():
    a = {"tick": 1, "rank": 2, "p_compute": 300.0, "cash": 1e6, "dsn": 10.0,
         "assemblies": {"c1": {"health": 0.80, "temp": 320, "node": "leo"}, "c2": {"health": 0.9, "node": "leo"}}}
    b = {"tick": 2, "rank": 1, "p_compute": 290.0, "cash": 8e5, "dsn": 216.0,
         "assemblies": {"c1": {"health": 0.95, "temp": 350, "node": "leo"}, "c3": {"health": 1.0, "node": "sel1"}}}
    kinds = sorted(c["kind"] for c in diff_samples(a, b))
    assert kinds == ["asset_added", "asset_lost", "dsn_fee", "overheat", "price", "rank", "repair", "spend"]
    assert rec_key({"level": "warn", "title": "compute-2 at 71% health"}) == rec_key({"level": "warn", "title": "compute-2 at 64% health"})
    assert rec_key({"level": "warn", "title": "compute-2 at 71% health"}) != rec_key({"level": "warn", "title": "compute-3 at 71% health"})


def test_robust_trend_ignores_one_off_hits_and_repairs():
    # Flat at 0.72 after a one-tick 28% hit, plus a repair jump: no decline.
    assert robust_trend([1.0, 1.0, 0.72, 0.72, 0.72, 0.72, 0.72, 0.72, 0.84, 0.84]) == 0.0
    assert robust_trend([0.90, 0.89, 0.88, 0.87, 0.86, 0.85, 0.84]) < 0


def test_shock_and_revenue_drop_flagged():
    st = _state()
    # Revenue was 36k/tick for 300 ticks, then 11k/tick for the last 20.
    hist, rev = [], 0.0
    for t in range(1, 341):
        rev += 36_000 if t <= 320 else 11_000
        hist.append({"tick": t, "nev": 5e6 + 20_000 * t, "cash": 2e6, "rev_compute": rev, "assemblies": {}})
    st.update({"history": hist, "tick": 340,
               "shocks": [{"kind": "solar_flare", "end_tick": 360, "severity": 2.4, "description": "CME"}]})
    titles = " | ".join(r["title"] for r in analyze(st)["recommendations"])
    assert "solar_flare active: 20 ticks left" in titles
    assert "Revenue down" in titles


def test_no_wreck_countdown_when_repairs_keep_up():
    st = _state()
    hist = []
    for t in range(60):
        h = 0.98 - 0.0025 * (t % 30)            # wears 0.25%/tick, repaired back every 30 ticks
        hist.append({"tick": t, "nev": 5e6, "cash": 2e6, "rev_compute": 1000.0 * t,
                     "assemblies": {"compute-2": {"health": h}}})
    st["history"] = hist
    st["pulse"]["assemblies"] = [{"label": "compute-2", "node_id": "leo_freeflyer", "health": hist[-1]["assemblies"]["compute-2"]["health"],
                                  "bus_temp_k": 326.0, "power_ratio": 1.0}]
    out = analyze(st)
    assert not any("wrecks in" in r["title"] for r in out["recommendations"])


def test_game_plan_pauses_compute_and_points_to_rare_metals():
    st = _state()
    st["macro"]["sectors"]["rare_metals"] = {"base_price_usd": 105000.0, "clearing_price_usd": 105000.0,
                                             "demand_capacity": 160.0, "tick_world_supply": 0.0, "saturation_ratio": 0.0}
    out = analyze(st, now=datetime(2026, 12, 12, 12, 0), deadline=datetime(2026, 12, 12, 15, 0))
    titles = " | ".join(r["title"] for r in out["recommendations"])
    # Formula payback x2 realism exceeds the 300-tick cap -> paused, never an unconditional "grow".
    assert "Compute growth paused (game plan)" in titles
    assert "Grow compute" not in titles
    assert "Next market: rare metals $105,000/t, nobody selling yet" in titles


def _hist(revs):
    hist, total = [], 0.0
    for t, r in enumerate(revs, start=1):
        total += r
        hist.append({"tick": t, "nev": 5e6 + 10_000 * t, "cash": 2e6, "rev_compute": total,
                     "p_compute": 300.0, "assemblies": {}})
    return hist


def test_regime_records_pattern_then_opens_and_closes_incident(tmp_path):
    from dashboard.regime import RegimeTracker
    rt = RegimeTracker(tmp_path / "p.jsonl", tmp_path / "i.jsonl")
    st = _state()
    revs = [30_000.0] * 400
    st.update({"history": _hist(revs), "tick": 400, "changes": [], "events": [], "impacts": []})
    v = rt.update(st, analyze(st))
    assert v["state"] in ("stable", "growing") and (tmp_path / "p.jsonl").exists()
    # Revenue collapses under a shock: incident opens with a shock diagnosis and lost revenue.
    for t in range(401, 420):
        revs.append(8_000.0)
        st.update({"history": _hist(revs), "tick": t,
                   "shocks": [{"kind": "solar_flare", "start_tick": 401, "end_tick": 440, "severity": 2, "description": "CME"}]})
        v = rt.update(st, analyze(st))
    assert v["state"] == "dropping"
    assert v["incident"]["diagnosis"][0]["cause"].startswith("World shock")
    assert v["incident"]["diagnosis"][0]["quick_actions"] and v["incident"]["diagnosis"][0]["prevention"]
    assert v["incident"]["rev_lost"] > 0
    # Recovery closes it and writes the incident record.
    for t in range(420, 470):
        revs.append(32_000.0)
        st.update({"history": _hist(revs), "tick": t, "shocks": []})
        v = rt.update(st, analyze(st))
    assert v["incident"] is None and v["incidents"] and (tmp_path / "i.jsonl").exists()


def test_rival_tracker_detects_jump_and_moves(tmp_path):
    from dashboard.rivals import RivalTracker
    rt = RivalTracker(tmp_path / "r.jsonl")
    row = lambda nev, n, orbit, rev: {"rank": 2, "score": {  # noqa: E731
        "company_id": "co-1", "name": "Bluehats", "net_economic_value": nev, "assembly_count": n,
        "earth_orbit_achieved": orbit, "orbital_compute_revenue_usd": rev}}
    me = {"rank": 1, "score": {"company_id": "co-me", "name": "Banjo", "net_economic_value": 9e6}}
    rt.update(100, [me, row(4.0e6, 1, False, 0)], "co-me")
    rt.update(130, [me, row(4.6e6, 4, True, 50_000)], "co-me")
    v = rt.view()
    assert [m["name"] for m in v["movers"]] == ["Bluehats"]          # we are excluded
    assert v["movers"][0]["nev_5m"] == 600_000
    moves = v["changes"][0]["moves"]
    assert "reached Earth orbit" in moves and any(m.startswith("+3 assets") for m in moves)


def test_launch_economics_subtract_debris_upkeep():
    """Tick 1780 lesson: repair-supply flights cost ~$1k+/station/tick in debris orbits,
    so a new station's net gain is its revenue minus that upkeep."""
    out = analyze(_state(), now=datetime(2026, 12, 12, 12, 0), deadline=datetime(2026, 12, 12, 15, 0))
    lc = out["launch"]
    assert lc["upkeep_per_tick"] >= 1_000.0
    assert abs(lc["delta_rev_per_tick"] - (lc["gross_delta_rev_per_tick"] - lc["upkeep_per_tick"])) < 1e-6


def test_rival_and_regime_views_are_thread_safe(tmp_path):
    """Collector thread adds teams while the HTTP thread renders: no 'changed size during iteration'."""
    import threading

    from dashboard.regime import RegimeTracker
    from dashboard.rivals import RivalTracker
    rt = RivalTracker(tmp_path / "r.jsonl")
    errors, stop = [], threading.Event()

    def writer():
        for i in range(3000):
            rt.update(i, [{"rank": 2, "score": {"company_id": f"co-{i}", "name": f"t{i}",
                                               "net_economic_value": 1e6 + i, "assembly_count": i % 5}}], "co-me")
        stop.set()

    def reader():
        try:
            while not stop.is_set():
                rt.view()
        except Exception as e:  # noqa: BLE001
            errors.append(e)

    threads = [threading.Thread(target=writer), threading.Thread(target=reader)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert not errors
    view = RegimeTracker(tmp_path / "p.jsonl", tmp_path / "i.jsonl").view()
    view["patterns"].append("mutated")     # a copy: callers can't corrupt tracker state
    assert RegimeTracker(tmp_path / "p.jsonl", tmp_path / "i.jsonl").view()["patterns"] == []


def test_leadership_parses_ledgers_and_schedules(tmp_path):
    from dashboard.leadership import LeadershipWatcher, classify, parse_ledger
    led = """# Ledger: ken-cfo
| Time (PT) | Tick | Action | Cost | Result | Why |
|---|---|---|---|---|---|
| 12:22 | 1930 | ADVICE ONLY, no order sent: CFO review of the loss | $0 | LOSS: 20 stations | debris <!-- x --> |
| 12:39 | 2392 | Azure: redeployed `banjo-cfo` | $0 | advise mode | setup |
| 13:01 | 2950 | Bought 10 t lox at earth | $2,400 | done | refuel |
"""
    rows = parse_ledger(led, "CFO")
    assert [r["kind"] for r in rows] == ["advice", "deploy", "order"]
    assert rows[0]["tick"] == 1930 and rows[0]["why"] == "debris"
    assert classify("PROPOSAL (fleet, needs a human)", "$0") == "proposal"
    w = LeadershipWatcher(repo=tmp_path, log_file=tmp_path / "l.jsonl")
    w.ledgers = {"CFO": rows}
    w.status = {"ceo": {"phase": "DONE", "last_run_tick": 2829, "last_headline": "hold the fleet at 18", "runs": 1},
                "operator": {"live": True, "pulses": 5, "orders_sent": 0, "holds": 4, "proposals": 1,
                             "last": {"tick": 2943, "result": "hold: nothing beats its cost"}},
                "recent_alerts": [{"tick": 2829, "kind": "ceo_brief", "message": "CEO brief: hold the fleet at 18"}]}
    v = w.view(2960)
    c = v["cards"]
    assert c["CEO"]["next_due_tick"] == 3129 and c["CEO"]["due_in"] == 169
    assert c["CEO operator"]["next_due_tick"] == 2983 and c["CEO operator"]["status"] == "live"
    assert c["CFO"]["last_tick"] == 2950 and c["CFO"]["ticks_since"] == 10
    assert [r["tick"] for r in v["timeline"]][:3] == [2950, 2943, 2829]
    w._record(v["timeline"])
    w._record(v["timeline"])                       # no duplicates on repeat
    assert len((tmp_path / "l.jsonl").read_text().splitlines()) == len(v["timeline"])
    # Operator container restarts: live counters reset, but our record keeps its last decision.
    w2 = LeadershipWatcher(repo=tmp_path, log_file=tmp_path / "l.jsonl")
    w2.status = {"operator": {"live": True, "pulses": 0, "last": None}}
    op = w2.view(2960)["cards"]["CEO operator"]
    assert op["last_tick"] == 2943 and op["restarted"] and op["last_decision"].startswith("hold")


def test_dashboard_page_script_parses(tmp_path):
    """A JS syntax error (e.g. a duplicate `const`) blanks the whole page; the Python tests can't see it."""
    import re
    import shutil
    import subprocess
    from pathlib import Path

    import pytest
    node = shutil.which("node")
    if not node:
        pytest.skip("node not installed")
    html = (Path(__file__).resolve().parent.parent / "dashboard" / "index.html").read_text()
    js = tmp_path / "page.js"
    js.write_text("\n".join(re.findall(r"<script>(.*?)</script>", html, re.S)))
    r = subprocess.run([node, "--check", str(js)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_spend_parsing_and_unrecorded_bursts(tmp_path):
    from dashboard.spend import ReceiptLog, parse_cost, parse_usd, reconcile
    assert parse_usd("bought 415.00t lox at earth_uchinoura for $72090 ($174/t)") == 72090
    assert parse_usd("built 'heavy-8' (asm-37394) at earth_uchinoura for $289,599") == 289599
    assert parse_usd("bound Ascent GNC to asm-1") == 0
    assert parse_cost("$2,068,546") == 2068546 and parse_cost("$0") == 0 and parse_cost("-$40") == 0
    log = ReceiptLog(tmp_path / "r.jsonl")
    log.record(2900, "bought 100t lox for $25000 ($250/t)", True)
    log.record(2900, "bought 100t lox for $25000 ($250/t)", True)     # duplicate packet
    log.record(2903, "built 'heavy-30' for $300000", True)
    log.record(2904, "refused: insufficient cash for $9999", False)    # failed: not a charge
    log.record(3100, "bought 10t lch4 for $5000", True)
    assert len(log.snapshot()) == 3
    # ken-scout logged the 3100 purchase; nobody logged the 2900-2903 burst (the CFO-trial case).
    rows = [{"agent": "ken-scout", "tick": 3098, "usd": 5000.0}]
    out = reconcile(log.snapshot(), rows, 3200)
    status = {b["start"]: b["status"] for b in out["bursts"]}
    assert status == {3100: "recorded", 2900: "unrecorded"}
    assert out["unrecorded_total"] == 325000 and out["receipts_total"] == 330000
    assert out["logged_by_agent"] == {"ken-scout": 5000.0}
    assert ReceiptLog(tmp_path / "r.jsonl").snapshot() == log.snapshot()   # persisted


def test_spend_pending_and_proposals_not_spend(tmp_path):
    from dashboard.leadership import NOT_SPEND, classify
    from dashboard.spend import ReceiptLog, reconcile
    log = ReceiptLog(tmp_path / "r.jsonl")
    log.record(4080, "bought 5.50t avionics for $164966", True)
    out = reconcile(log.snapshot(), [], 4090)            # 10 ticks old: ledgers may still log it
    assert out["bursts"][0]["status"] == "pending" and out["unrecorded_total"] == 0 and out["pending_total"] == 164966
    assert reconcile(log.snapshot(), [], 4200)["bursts"][0]["status"] == "unrecorded"
    assert classify("PROPOSAL (fleet, needs a human or ken-scout): Re-check the floor", "$2,500,000") in NOT_SPEND
