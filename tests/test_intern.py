import inspect

from agents import intern, rnd


def row(cid, name, **score):
    return {"rank": 1, "score": {"company_id": cid, "name": name, **score}}


def test_cannot_send_orders():
    src = inspect.getsource(intern)
    for banned in (".post(", ".put(", "/v1/company/actions", "test-stand", "ground.client"):
        assert banned not in src


def test_gaps_lists_only_metrics_where_a_rival_leads():
    board = [row(rnd.COMPANY, "Banjo", booster_recovered_count=0, contracts_completed=2, utility_revenue=0.0,
                 vacuum_shipyard_deployed=False, earth_orbit_achieved=True, reliability_score=0.92),
             row("co-1", "Bluehats", booster_recovered_count=22, contracts_completed=0, utility_revenue=15900.0,
                 vacuum_shipyard_deployed=True, earth_orbit_achieved=True, reliability_score=0.85),
             row("co-2", "deepkang", booster_recovered_count=14, contracts_completed=1, utility_revenue=0.0,
                 vacuum_shipyard_deployed=True, earth_orbit_achieved=True, reliability_score=0.89)]
    got = {g["metric"]: g for g in intern.gaps(board)}
    assert set(got) == {"booster_recovered_count", "utility_revenue", "vacuum_shipyard_deployed"}
    assert got["booster_recovered_count"]["held_by"] == "Bluehats" and got["booster_recovered_count"]["rivals_ahead"] == 2
    assert got["vacuum_shipyard_deployed"]["held_by"] == "Bluehats, deepkang"
    assert intern.gaps([row("co-1", "Bluehats")]) == []          # we are not on the board


def test_switches_off_on_time_or_budget():
    assert intern.expired({"start_tick": 2400, "spent_usd": 0.5}, 2500) is None
    assert "ticks are up" in intern.expired({"start_tick": 2400, "spent_usd": 0.5}, 2400 + intern.TTL_TICKS)
    assert "budget" in intern.expired({"start_tick": 2400, "spent_usd": intern.MAX_USD}, 2401)


def test_configure_points_the_harness_at_the_intern(monkeypatch):
    for name in ("MASTER", "ROLE", "SYSTEM", "AGENT", "STATE", "MAX_USD", "MAX_WAKE_USD", "MIN_GAP_TICKS", "IDLE_WAKE_TICKS"):
        monkeypatch.setattr(rnd, name, getattr(rnd, name))      # restored after the test
    monkeypatch.setitem(rnd.PRICE, intern.MODEL, (0.0, 0.0))
    intern.configure()
    assert rnd.MASTER == "claude-fable-5-2" and rnd.PRICE[rnd.MASTER] == (8.00, 40.00)
    assert rnd.AGENT == "john-intern" and rnd.STATE.name == "intern_state.json"
    assert rnd.MAX_USD == intern.MAX_USD and rnd.MIN_GAP_TICKS == intern.EVERY_TICKS
