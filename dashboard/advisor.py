"""NEV strategy advisor: pure functions over the collector's state.

Advisory only. Nothing here sends actions; a human (or a teammate's agent)
decides. Every rule cites the spec section it comes from so the team can
check the reasoning.

Spec references:
  PHYSICS_SPEC §5  bus temperature bands (freeze <218 K, nominal 238-345 K,
                   throttle 345-410 K, runaway damage >395 K, wreck <=5% health)
  PHYSICS_SPEC §6  export demand curve P = P_base / (1 + 0.65 * Q_world / Q_cap)
                   NEV = cash + escrow + 1.10x active off-Earth infra + fleet + stock - debt
  ACTIONS_REF 4.6  credit: 2% origination + 0.00015/tick interest
  /v1/event        scoring = "Net Economic Value at Match End"
"""
from __future__ import annotations

from datetime import datetime, timedelta

MATCH_TICKS = 10080
WRECK_HEALTH = 0.05
CLUSTER_PFLOP = 4.5            # compute_cluster nominal (PHYSICS_SPEC §5)
TRANSMITTER_KW = 420.0         # solar_power_transmitter power_gen_kw (/v1/catalog)
SIM_HOURS_PER_TICK = 8.64
INFRA_END_FACTOR = 1.10        # active off-Earth infra appraisal (PHYSICS_SPEC §6)

# Observed costs from our own action receipts (tick 629 / 756, ledger/ken-claude.md).
COSTS = {
    "compute_kit": 232_960.0,          # Compute-LEO-1 packed kit
    "single_launch_overhead": 295_202.0,  # lifter build + fuel, scrapped after deploy
    "heavy_overhead_per_kit": 168_000.0,  # heavy-5: (1,247,336 - 3 kits - rover) / 3
}
CASH_RESERVE = 300_000.0

# Beaming coupling x sunlit fraction by orbit (PHYSICS_SPEC §5).
BEAM_SITES = {
    "geo_ring": 1.00 * 0.98,
    "meo_ring": 0.88 * 0.86,
    "sso_polar": 0.88 * 0.93,
    "leo_freeflyer": 0.62 * 0.66,
}


# ---------------------------------------------------------------- helpers
def demand_price(base: float, q_world: float, cap: float) -> float:
    return base / (1.0 + 0.65 * max(0.0, q_world) / max(cap, 1e-9))


def slope(samples: list[dict], key, window: int = 20) -> float | None:
    """Per-tick rate of samples[key] over the last `window` ticks."""
    pts = [(s["tick"], key(s) if callable(key) else s.get(key)) for s in samples]
    pts = [(t, v) for t, v in pts if v is not None]
    if len(pts) < 2:
        return None
    t_end = pts[-1][0]
    pts = [p for p in pts if p[0] >= t_end - window]
    if len(pts) < 2 or pts[-1][0] == pts[0][0]:
        return None
    return (pts[-1][1] - pts[0][1]) / (pts[-1][0] - pts[0][0])


def thermal_band(temp_k: float | None) -> tuple[str, str]:
    if temp_k is None:
        return "unknown", "no reading (out of pass)"
    if temp_k > 395:
        return "critical", "runaway damage (-28% health/tick)"
    if temp_k > 345:
        return "warn", "thermal throttle band"
    if temp_k < 218:
        return "critical", "freeze damage"
    if temp_k < 238:
        return "warn", "cold battery derating"
    return "ok", "nominal"


def is_vehicle(label: str) -> bool:
    l = (label or "").lower()
    return l.startswith(("heavy", "lifter", "starter", "cap-", "capsule"))


# ---------------------------------------------------------------- analysis
def analyze(state: dict, now: datetime | None = None, deadline: datetime | None = None) -> dict:
    now = now or datetime.now()
    hist = state.get("history") or []
    tick = state.get("tick") or (hist[-1]["tick"] if hist else 0)
    tick_s = state.get("tick_s") or 2.5
    me = state.get("company") or {}
    pulse = state.get("pulse") or {}
    macro = state.get("macro") or {}
    nodes = state.get("nodes") or {}
    board = state.get("board") or []

    if deadline is None:
        deadline = now.replace(hour=15, minute=0, second=0, microsecond=0)
        if deadline < now:
            deadline += timedelta(days=1)
    ticks_to_deadline = max(0, int((deadline - now).total_seconds() / tick_s))
    ticks_to_end = max(0, MATCH_TICKS - tick)

    rev_rate = slope(hist, lambda s: (s.get("rev_compute") or 0) + (s.get("rev_beamed") or 0)) or 0.0
    nev_rate = slope(hist, "nev")
    cash_rate = slope(hist, "cash")
    dsn_rate = slope(hist, "dsn")
    nev = me.get("net_economic_value") or (hist[-1]["nev"] if hist else 0.0)
    cash = me.get("cash") or pulse.get("cash") or 0.0
    debt = me.get("credit_debt") or pulse.get("credit_debt") or 0.0
    spend_rate = (rev_rate - cash_rate) if cash_rate is not None else None

    idle_nev = max([b["nev"] for b in board if not b.get("orbit")] or [4_159_271.0])
    leader = board[0] if board else None
    my_rank = state.get("rank")

    metrics = {
        "tick": tick, "tick_s": tick_s,
        "ticks_to_deadline": ticks_to_deadline, "ticks_to_end": ticks_to_end,
        "nev": nev, "cash": cash, "debt": debt, "rank": my_rank,
        "n_companies": state.get("n_companies"),
        "rev_rate": rev_rate, "nev_rate": nev_rate, "spend_rate": spend_rate,
        "rev_total": (pulse.get("orbital_compute_revenue_usd") or 0) + (pulse.get("beamed_power_revenue_usd") or 0),
        "dsn_cost": me.get("dsn_downlink_cost"),
        "idle_nev": idle_nev,
        "leader": leader,
        "gap_to_leader": (leader["nev"] - nev) if leader else None,
        # If spending stopped now, revenue alone closes the gap at rev_rate.
        "ticks_to_pass_leader_if_frozen": ((leader["nev"] - nev) / rev_rate)
            if leader and rev_rate > 0 and leader["nev"] > nev else 0,
        "nev_at_deadline_if_frozen": nev + rev_rate * ticks_to_deadline,
        "nev_at_end_if_frozen": nev + rev_rate * ticks_to_end,
    }

    # ---- assemblies
    assemblies = []
    for a in pulse.get("assemblies") or []:
        label = a.get("label") or a.get("assembly_id")
        h_slope = slope(hist, lambda s, l=label: (s.get("assemblies") or {}).get(l, {}).get("health"), window=30)
        health = a.get("health")
        ttw = None
        if health is not None and h_slope is not None and h_slope < -1e-6:
            ttw = max(0.0, (health - WRECK_HEALTH) / -h_slope)
        band, band_txt = thermal_band(a.get("bus_temp_k"))
        node = nodes.get(a.get("node_id") or "", {})
        assemblies.append({
            "label": label, "id": a.get("assembly_id"), "node": a.get("node_id"),
            "health": health, "health_slope": h_slope, "ticks_to_wreck": ttw,
            "temp_k": a.get("bus_temp_k"), "thermal": band, "thermal_txt": band_txt,
            "power_ratio": a.get("power_ratio"), "fault": a.get("has_fault"),
            "in_transit": a.get("in_transit"), "fuel_t": a.get("fuel_t"),
            "vehicle": is_vehicle(label), "node_debris_t": node.get("debris_t"),
            "node_risk_pct": node.get("risk_pct"),
        })

    # ---- market: marginal value of one more unit in each export sector
    sec = macro.get("sectors") or {}
    comp, beam = sec.get("orbital_compute") or {}, sec.get("beamed_energy") or {}
    market = {"compute": comp, "beamed": beam}
    comp_rate = slope(hist, "rev_compute") or 0.0
    beam_rate = slope(hist, "rev_beamed") or 0.0
    marginal = {}
    if comp:
        qw, cap, base, p = comp["tick_world_supply"], comp["demand_capacity"], comp["base_price_usd"], comp["clearing_price_usd"]
        q_ours = comp_rate / p if p else 0.0
        new_p = demand_price(base, qw + CLUSTER_PFLOP, cap)
        marginal["compute_cluster"] = {
            "our_pflop": q_ours, "our_share": (q_ours / qw) if qw else 0.0,
            "price_now": p, "price_after": new_p,
            # Our revenue change, including the price drop on our existing output.
            "delta_rev_per_tick": (q_ours + CLUSTER_PFLOP) * new_p - q_ours * p,
        }
    if beam:
        qw, cap, base, p = beam["tick_world_supply"], beam["demand_capacity"], beam["base_price_usd"], beam["clearing_price_usd"]
        q_ours = beam_rate / p if p else 0.0
        best = {}
        for site, k in BEAM_SITES.items():
            mwh = TRANSMITTER_KW * SIM_HOURS_PER_TICK / 1000.0 * k
            new_p = demand_price(base, qw + mwh, cap)
            best[site] = {"mwh_per_tick": mwh, "delta_rev_per_tick": (q_ours + mwh) * new_p - q_ours * p}
        marginal["power_transmitter"] = {"our_mwh": q_ours, "price_now": p, "by_site": best}
    market["marginal"] = marginal

    # ---- launch economics for one more compute kit on a multi-kit heavy
    launch = {}
    mc = marginal.get("compute_cluster")
    if mc:
        cost = COSTS["compute_kit"] + COSTS["heavy_overhead_per_kit"]
        sunk = COSTS["heavy_overhead_per_kit"]  # kit itself is re-appraised at ~1.10x while healthy
        d = mc["delta_rev_per_tick"]
        launch = {
            "cash_cost_per_kit": cost,
            "nev_hit_per_kit": sunk,
            "delta_rev_per_tick": d,
            "nev_payback_ticks": (sunk / d) if d > 0 else None,
            "cash_payback_ticks": (cost / d) if d > 0 else None,
            "gain_by_deadline": d * ticks_to_deadline - sunk,
            "gain_by_end": d * ticks_to_end - sunk,
        }

    lowest_debris = sorted(
        [(nid, n.get("debris_t")) for nid, n in nodes.items() if n.get("debris_t") is not None],
        key=lambda x: x[1],
    )[:5]

    recs = recommend(metrics, assemblies, market, launch, nodes, pulse, cash, debt, dsn_rate)
    return {"metrics": metrics, "assemblies": assemblies, "market": market,
            "launch": launch, "lowest_debris": lowest_debris, "recommendations": recs}


# ---------------------------------------------------------------- rules
def recommend(metrics, assemblies, market, launch, nodes, pulse, cash, debt, dsn_rate) -> list[dict]:
    R: list[dict] = []

    def add(level, title, detail):
        R.append({"level": level, "title": title, "detail": detail})

    # 1. Keep earning assets alive (a wreck is appraised at 0.05x).
    for a in assemblies:
        if a["thermal"] in ("critical", "warn"):
            lvl = "critical" if a["thermal"] == "critical" or (a["temp_k"] or 0) > 385 else "warn"
            what = "scrap or repack it if it is a spent vehicle" if a["vehicle"] else \
                "step_site: coolant_loop=2, cut duty_cycle"
            add(lvl, f"{a['label']} bus {a['temp_k']:.0f} K: {a['thermal_txt']}",
                f"At {a['node']}. Above 395 K it loses 28% health per tick. Action: {what}.")
        ttw = a["ticks_to_wreck"]
        if ttw is not None and ttw < 120 and not a["vehicle"]:
            add("critical" if ttw < 40 else "warn",
                f"{a['label']} wrecks in ~{ttw:.0f} ticks ({ttw * metrics['tick_s'] / 60:.1f} min)",
                f"Health {a['health']:.2f}, falling {-a['health_slope'] * 100:.2f}%/tick at {a['node']} "
                f"(debris {a['node_debris_t'] or 0:.1f} t). Repair needs a fabricator at the same node.")
        elif a["health"] is not None and a["health"] < 0.8 and not a["vehicle"]:
            add("warn", f"{a['label']} at {a['health'] * 100:.0f}% health",
                "Queue repair_assembly (needs fabricator/shipyard at the node). NEV appraisal scales with health.")
        if a["vehicle"] and not a["in_transit"] and a["node"] and not str(a["node"]).startswith("earth"):
            add("info", f"Spent vehicle {a['label']} idle at {a['node']}",
                "It cannot dodge debris and adds heat/SEU risk. Scrap it into parts for station repairs "
                "unless it has a next job.")

    # 2. Paid data leaks.
    if dsn_rate and dsn_rate > 1:
        add("warn", f"Paying for data: DSN cost rising ${dsn_rate:,.0f}/tick",
            "Someone is polling /v1/company/telemetry or /state. Read the free stream instead.")

    # 3. Expansion decision.
    mc = market.get("marginal", {}).get("compute_cluster")
    pt = market.get("marginal", {}).get("power_transmitter")
    comp_sat = (market.get("compute") or {}).get("saturation_ratio") or 0
    beam_best = None
    if pt:
        beam_best = max(pt["by_site"].items(), key=lambda kv: kv[1]["delta_rev_per_tick"])
    if launch and mc:
        d = launch["delta_rev_per_tick"]
        pb = launch["nev_payback_ticks"]
        beam_wins = beam_best is not None and beam_best[1]["delta_rev_per_tick"] > d
        if beam_wins:
            site, best = beam_best
            add("action", f"Next build: power transmitter at {site} (+${best['delta_rev_per_tick']:,.0f}/tick)",
                f"Beats one more compute cluster (+${d:,.0f}/tick). Beamed energy is "
                f"{(market['beamed'].get('saturation_ratio') or 0) * 100:.0f}% saturated vs compute {comp_sat * 100:.0f}%, "
                "so it doesn't cut the price on our existing output. Module is $68k vs $72k and self-powered (420 kW). "
                "Needs a station blueprint and a GEO-capable launch.")
        if pb is not None and pb < min(metrics["ticks_to_end"], 2000):
            add("info" if beam_wins else "action",
                f"Compute still pays: +${d:,.0f}/tick per extra kit",
                f"NEV payback {pb:.0f} ticks ({pb * metrics['tick_s'] / 60:.1f} min); cash payback "
                f"{launch['cash_payback_ticks']:.0f} ticks. Fly 3+ kits per heavy launch to cut overhead.")
        else:
            add("info", "Hold compute expansion", "Payback is longer than the time left.")
        if mc["our_share"] > 0.4:
            add("info", f"We supply {mc['our_share'] * 100:.0f}% of world compute",
                f"Each new cluster drops the price on all of ours: ${mc['price_now']:.0f} -> ${mc['price_after']:.0f}/PFLOP.")
    if comp_sat > 1.0:
        add("warn", f"Compute demand {comp_sat * 100:.0f}% of capacity",
            "Price keeps sliding as anyone adds clusters. Put new money into beamed energy or zero-g manufacturing first.")

    # 4. Where to put new stations (debris drives wear).
    hot = [(nid, n["debris_t"]) for nid, n in nodes.items() if (n.get("debris_t") or 0) > 20]
    if hot:
        add("info", "Avoid high-debris orbits",
            ", ".join(f"{nid} {d:.0f} t" for nid, d in sorted(hot, key=lambda x: -x[1])))

    # 5. Cash & credit.
    if cash < CASH_RESERVE:
        add("warn", f"Cash ${cash:,.0f} below reserve", "Pause new builds until revenue refills it.")
    if launch and launch.get("nev_payback_ticks") and debt == 0 and cash < 1_500_000:
        cost = 2_500_000 * (0.02 + 0.00015 * 300)
        add("info", "Venture credit is cheap relative to station returns",
            f"$2.5M line: ~${cost:,.0f} in fees+interest over 300 ticks vs ~${launch['delta_rev_per_tick'] * 300 * 5:,.0f} "
            "from 5 more kits in that time. Team decision (debt is subtracted from NEV until repaid).")

    # 6. Weather at home pad.
    w = pulse.get("home_weather") or {}
    if w.get("clearance") and w["clearance"] != "clear":
        add("info", f"Home pad weather: {w['clearance']}",
            f"Next clear in {w.get('next_clear_eta_ticks')} ticks; shear {w.get('wind_shear_ms')} m/s. Hold launches.")

    # 7. End-game.
    if launch.get("nev_payback_ticks"):
        if metrics["ticks_to_end"] < launch["nev_payback_ticks"] * 1.5:
            add("critical", "End-game: freeze launches",
                "A new launch cannot pay back before match end. Keep stations healthy; repay credit.")
        if metrics["ticks_to_deadline"] < launch["nev_payback_ticks"] * 1.5:
            add("warn", "Judging snapshot (15:00) is close",
                "Launches now lower NEV at judging time; they still pay off by match end.")

    order = {"critical": 0, "warn": 1, "action": 2, "info": 3}
    R.sort(key=lambda r: order[r["level"]])
    return R
