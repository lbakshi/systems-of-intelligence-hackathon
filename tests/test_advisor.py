from datetime import datetime

from dashboard.advisor import analyze, demand_price, slope, thermal_band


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
