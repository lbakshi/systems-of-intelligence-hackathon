"""Short, current facts for the CFO, so it can decide in one or two steps instead of looking everything up."""
from __future__ import annotations

import collections
import difflib
import json
import re

SHOWN_CHARS = 420
MAX_KINDS = 40
LATEST = "SELECT tick, data FROM packets WHERE kind='telemetry_pulse' ORDER BY stream_epoch DESC, seq DESC LIMIT 1"


def events(packets) -> list[str]:
    """One line per kind of event: the newest example, and how many were like it. Failures and messages first."""
    groups: dict[tuple, list] = {}
    for p in packets:
        d = p["data"] if isinstance(p["data"], dict) else {}
        text = str(d.get("summary") or d.get("message") or json.dumps(p["data"]))
        key = (p["kind"], d.get("ok"), re.sub(r"'[^']*'|\w+-\d\w*|[\d.,]+", "#", text)[:90])
        groups.setdefault(key, []).append(p)
    urgent = lambda g: (g[0][1] is not False and g[0][0] not in ("dm_received", "event"), -g[1][-1]["seq"])
    out = []
    for (kind, ok, _), found in sorted(groups.items(), key=urgent)[:MAX_KINDS]:
        text = json.dumps(found[-1])
        if len(text) > SHOWN_CHARS:
            text = text[:SHOWN_CHARS] + f" [cut; full event: events seq={found[-1]['seq']}]"
        out.append(text + (f"  (x{len(found)}, ticks {found[0]['tick']} to {found[-1]['tick']})" if len(found) > 1 else ""))
    if len(groups) > MAX_KINDS:
        out.append(f"{len(groups) - MAX_KINDS} more kinds of routine event not shown; use events to see them.")
    return out


def snapshot(db, world) -> str:
    """Cash, income, stations and rivals right now."""
    row = db.execute(LATEST).fetchone()
    if not row:
        return "No telemetry yet."
    tick, p = row[0], json.loads(row[1])
    lines = [f"Tick {tick}. Cash ${p.get('cash', 0):,.0f}. Debt ${p.get('credit_debt') or 0:,.0f}."]
    old = db.execute("SELECT tick, data FROM packets WHERE kind='telemetry_pulse' AND tick BETWEEN ? AND ? "
                     "ORDER BY stream_epoch DESC, seq DESC LIMIT 1", (tick - 45, tick - 30)).fetchone()
    if old:
        q, n = json.loads(old[1]), tick - old[0]
        rate = lambda k: ((p.get(k) or 0) - (q.get(k) or 0)) / n
        lines.append(f"Income per tick over the last {n} ticks: beamed power ${rate('beamed_power_revenue_usd'):,.0f}, "
                     f"compute ${rate('orbital_compute_revenue_usd'):,.0f}. Cash change ${rate('cash'):,.0f}.")
    nodes = collections.defaultdict(list)
    for a in p.get("assemblies", []):
        nodes["in transit" if a.get("in_transit") else a.get("node_id")].append(a)
    for node, craft in sorted(nodes.items(), key=lambda x: -len(x[1])):
        kinds = collections.Counter(a["label"].split("-")[0] for a in craft)
        weak = min(craft, key=lambda a: a.get("health") or 0)
        hot = max(craft, key=lambda a: a.get("bus_temp_k") or 0)
        faults = [a["label"] for a in craft if a.get("has_fault")]
        lines.append(f"{node}: " + ", ".join(f"{n} {k}" for k, n in kinds.most_common()) + f". Weakest {weak['label']} "
                     f"{weak.get('health') or 0:.0%}, hottest {hot['label']} {hot.get('bus_temp_k') or 0:.0f} K"
                     + (f". Faults: {', '.join(faults[:6])}" if faults else ""))
    try:
        board = world.leaderboard()["leaderboard"][:5]
        lines.append("Top companies by NEV: " + "; ".join(
            f"{r['rank']}. {r.get('name') or r['score'].get('name') or r['score']['company_id']} "
            f"${r['score']['net_economic_value'] / 1e6:.1f}M" for r in board))
    except Exception as e:  # nice to have; never hold up a decision for it
        lines.append(f"Leaderboard not available ({type(e).__name__}).")
    return "\n".join(lines)


def plan_change(old: str | None, new: str) -> str:
    """The whole plan the first time, then only what changed."""
    if old is None:
        return f"GAME_PLAN.md (current):\n{new}"
    diff = [x for x in difflib.unified_diff(old.splitlines(), new.splitlines(), lineterm="", n=0) if not x.startswith(("---", "+++"))]
    return "GAME_PLAN.md just changed. Only the changed lines are below:\n" + "\n".join(diff)
