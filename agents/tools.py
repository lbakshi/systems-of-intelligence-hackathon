"""What the agents can do in the world."""
from __future__ import annotations

import json
import os
import sqlite3
from typing import Any

import httpx

from ground.client import RETRY_STATUS, Client, SpaceRaceError
from ground.config import ROOT

from .orders import Desk, Refused

MAX_CHARS = 60_000

# Deliberately absent: /v1/company/telemetry and /state. Past a small quota shared by the
# whole team they cost $150 to $25,000 of match cash each. Events carry live state instead.
READS = {
    "/v1/company/whoami": "our cash, net economic value, home spaceport, weather",
    "/v1/catalog": "vehicles, modules, recipes, orbits (large: use select)",
    "/v1/schema": "JSON schema of every action (large: use select)",
    "/v1/market/macro": "Earth demand curves",
    "/v1/market/orderbook": "P2P orders; params node_id, commodity",
    "/v1/rfps": "open bid requests",
    "/v1/p2p/listings": "service listings",
    "/v1/p2p/contracts": "our contracts",
    "/v1/leaderboard": "net economic value rankings",
    "/v1/comms": "public messages between companies",
    "/v1/health": "server clock, tick length, match length",
    "/SKILL.md": "the server's own current engineering reference",
    "/docs/actions": "manual: all 48 action kinds. The /docs manuals are saved v18.4 copies and the server has since "
                     "changed version, so /v1/schema and /SKILL.md win where they differ",
    "/docs/protocol": "manual: wire protocol",
    "/docs/physics": "manual: physics",
    "/docs/flight-vm": "manual: flight software language",
    "ops/flight_sw/ascent_v1.py": "our Starter Lifter launch code. Broken since the server restart: reads a value that is gone",
    "ops/flight_sw/ascent_heavy_v2.py": "our current Banjo-Heavy-A launch code; has flown",
    "ops/flight_sw/site_compute_v3.py": "our current compute station code: power, heat, faults, storms, debris dodges",
    "ops/flight_sw/site_probe_v1.py": "our Moon scouting probe code",
    "AGENTS.md": "team guide: rules, tools, who runs what",
    "missions/moon-scout.md": "design of the Moon scouting mission (as of our last deploy)",
    "ops/flight_sw/reentry_v1.py": "our return capsule code; one paid test passed, not flown",
}

READ = {
    "name": "read",
    "description": "Read current game data or a manual. Free.\n" + "\n".join(f"{k}: {v}" for k, v in READS.items()),
    "input_schema": {
        "type": "object",
        "properties": {
            "path": {"type": "string", "enum": list(READS)},
            "params": {"type": "object", "description": "Query parameters, if the path takes any."},
            "select": {"type": "string",
                       "description": "Dotted path into the JSON, e.g. 'modules.0.name', to fetch part of a large reply."},
        },
        "required": ["path"],
        "additionalProperties": False,
    },
}
EVENTS = {
    "name": "events",
    "description": "Look up full game events recorded since our container started, newest first. "
                   "Use seq for one event that was cut short, or kind to review history.",
    "input_schema": {
        "type": "object",
        "properties": {
            "seq": {"type": "integer"},
            "kind": {"type": "string", "description": "e.g. action_receipt, flight_playback, event, order_fill, "
                                                      "telemetry_pulse, dm_received, recon_geoscan"},
            "limit": {"type": "integer", "minimum": 1, "maximum": 100, "description": "Default 10."},
        },
        "additionalProperties": False,
    },
}
QUERY = {
    "name": "query",
    "description": """\
Query Banjoberg, our team's database of the match, with one DuckDB SELECT. Free. Prefer it for anything \
over time: trends, rivals, past receipts, flights and costs. It runs about 10 ticks behind, so confirm \
with read before acting. Filter by tick and use LIMIT or aggregates; a call returns at most 5,000 rows \
and has 10 seconds. JSON columns: payload->>'field'.

db=public, since tick 225:
leaderboard(tick, company_id, name, rank, net_economic_value, cash, credit_debt, fleet_value, infrastructure_value, inventory_value, assembly_count, rud_count, earth_orbit_achieved, rfp_wins, score)
macro_sectors(tick, sector_id, clearing_price_usd, saturation_ratio, tick_world_supply, demand_capacity)
spot_prices(tick, hub, commodity, price)
orders, trades(tick, node_id, commodity, side, limit_price, price, quantity, buyer_id, seller_id)
comms(tick, sender_id, topic, body); listings, rfps, consortiums, public_utilities, shocks (ids, payload)
coverage_gaps(source, from_tick, to_tick): ranges it may have missed

db=private, our own company:
company_packets(tick, kind, data): our whole stream. The latest telemetry_pulse is our current state
receipts(tick, ok, summary, created_id, cost_usd); events
flights(tick, label, outcome, apoapsis_km, periapsis_km, delta_v_ms, propellant_used_t, peak_q_pa)
finance(tick, cash, compute_revenue_usd, cash_delta, compute_revenue_delta, assemblies)
own_score: our leaderboard row over time
decisions, decision_outcomes: what teammates and agents decided, why, and what followed
trace('kit-37443'): table function, the story of any game id
intel: claims bought from rivals. Unverified and possibly false

DESCRIBE is not available; use SELECT * FROM t LIMIT 1 to see columns.""",
    "input_schema": {
        "type": "object",
        "properties": {
            "sql": {"type": "string"},
            "db": {"type": "string", "enum": ["public", "private"], "description": "Default public."},
        },
        "required": ["sql"],
        "additionalProperties": False,
    },
}
ACT = {
    "name": "act",
    "description": "Queue 1 to 64 actions for the next tick. This changes the world and is usually irreversible. "
                   "Success here only means queued: the real outcome arrives later as an action_receipt event. "
                   "Receipts don't say who ordered them, so receipts_so_far can include teammates' orders. "
                   "Read /docs/actions for the exact fields of an action kind before first using it. "
                   "Spending limits are enforced in code: cash never goes below $10M, at most $8M and at most a quarter of our cash goes into one order "
                   "or into any 240 ticks, no borrowing while we have cash, nothing given to other companies. "
                   "For whole flights use fly instead. "
                   "The team ledger is rechecked first. If a teammate logged something new, the order is held once and "
                   "you are shown it: send the order again only if it still makes sense.",
    "input_schema": {
        "type": "object",
        "properties": {
            "reason": {"type": "string", "description": "One sentence for the decision log."},
            "max_cost_usd": {"type": "number", "description": "The most this could cost, in match dollars. Needed only when "
                                                              "an action's price can't be looked up; you will be told."},
            "actions": {
                "type": "array", "minItems": 1, "maxItems": 64,
                "items": {"type": "object", "properties": {"kind": {"type": "string"}}, "required": ["kind"]},
            },
        },
        "required": ["reason", "actions"],
        "additionalProperties": False,
    },
}
LOG = {
    "name": "log",
    "description": "Add a row to our ledger on GitHub, which the whole team reads before acting. Required for every "
                   "order once its receipts arrive, and for failures, losses and launches you held. Take the result "
                   "and cost from the receipts, not from what you expected. State losses plainly, with the cause.",
    "input_schema": {
        "type": "object",
        "properties": {
            "order_ids": {"type": "array", "items": {"type": "string"},
                          "description": "Orders this row covers. Empty for a note that isn't about an order."},
            "tick": {"type": "integer"},
            "action": {"type": "string", "description": "What you did, naming the rocket, kit, station and orbit."},
            "cost": {"type": "number", "description": "Match dollars spent. Negative if earned."},
            "result": {"type": "string"},
            "why": {"type": "string"},
        },
        "required": ["order_ids", "tick", "action", "cost", "result", "why"],
        "additionalProperties": False,
    },
}
EDIT_PLAN = {
    "name": "edit_plan",
    "description": "Change GAME_PLAN.md on GitHub by replacing one exact passage. Teammates and their agents follow this "
                   "file, so edit it when facts, results or priorities change, not to keep a diary: that is the ledger.",
    "input_schema": {
        "type": "object",
        "properties": {
            "old_text": {"type": "string", "description": "Exact passage to replace. Must appear once in the file."},
            "new_text": {"type": "string"},
            "why": {"type": "string", "description": "One line, used as the commit message."},
        },
        "required": ["old_text", "new_text", "why"],
        "additionalProperties": False,
    },
}
DELEGATE = {
    "name": "delegate",
    "description": "Start a specialist agent in the background. It can read the game, its manuals and event history, but "
                   "cannot act or spend. It sees only your brief, so include the goal, the facts it needs, and what "
                   "to report back. Its report arrives in a later update, and you are woken when it does. Use it for "
                   "research worth several minutes, in parallel where topics are independent.",
    "input_schema": {
        "type": "object",
        "properties": {
            "title": {"type": "string", "description": "Short name, e.g. 'RFP analyst'."},
            "brief": {"type": "string"},
        },
        "required": ["title", "brief"],
        "additionalProperties": False,
    },
}


def _select(value: Any, path: str) -> Any:
    for part in path.split("."):
        if isinstance(value, dict) and part not in value:
            raise KeyError(f"no {part!r} here; available: {', '.join(list(value)[:60])}")
        if isinstance(value, list) and not part.lstrip("-").isdigit():  # e.g. nodes.leo_return, actions.fly
            names = {str(x[k]): x for k in ("name", "label", "kind", "id") for x in value if isinstance(x, dict) and x.get(k)}
            if part not in names:
                raise KeyError(f"no {part!r} here; available: {', '.join(list(names)[:80])}")
            value = names[part]
        else:
            value = value[int(part)] if isinstance(value, list) else value[part]
    return value


def _render(value: Any) -> str:
    text = value if isinstance(value, str) else json.dumps(value)
    if len(text) <= MAX_CHARS:
        return text
    if isinstance(value, dict):
        sizes = {k: len(json.dumps(v)) for k, v in value.items()}
        return f"Reply too large ({len(text)} chars). Call again with select. Size of each key: {json.dumps(sizes)}"
    if isinstance(value, list):
        return f"Reply too large: a list of {len(value)} items. Ask for less. First item: {json.dumps(value[0])[:2000]}"
    return text[:MAX_CHARS] + f"\n[truncated, {len(text) - MAX_CHARS} chars not shown]"


def _events(db: sqlite3.Connection, args: dict) -> list[dict]:
    where, values = ["1=1"], []
    for key in ("seq", "kind"):
        if key in args:
            where.append(f"{key} = ?")
            values.append(args[key])
    limit = max(1, min(int(args.get("limit", 10)), 100))
    rows = db.execute(f"SELECT seq, tick, kind, data FROM packets WHERE {' AND '.join(where)} "
                      "ORDER BY stream_epoch DESC, seq DESC LIMIT ?", (*values, limit))
    return [{**dict(r), "data": json.loads(r["data"])} for r in rows]


def _query(args: dict) -> tuple[str, bool]:
    """Banjoberg is a convenience, never a dependency: every failure goes back to Claude, none stops the loop."""
    url, key = os.environ.get("LAKE_PUBLIC_URL", "").rstrip("/"), os.environ.get("LAKE_INTERNAL_KEY", "")
    if not (url and key):
        return "Banjoberg is not configured. Use read and events instead.", True
    body = {"sql": args["sql"]} | ({"db": "private"} if args.get("db") == "private" else {})
    try:
        r = httpx.post(f"{url}/v1/query", headers={"X-API-Key": key}, json=body, timeout=30)
        if r.status_code != 200:
            return f"Banjoberg HTTP {r.status_code}: {r.text[:1500]}", True
        d = r.json()
        text = json.dumps({"columns": d["columns"], "rows": d["rows"]}, default=str)
    except (httpx.HTTPError, ValueError, KeyError) as e:
        return f"Banjoberg is unavailable ({type(e).__name__}). Use read and events instead.", True
    if len(text) > MAX_CHARS:
        return f"Reply too large: {len(d['rows'])} rows, {len(text)} chars. Aggregate, pick columns, or add LIMIT.", True
    return text, False


def run(client: Client, db: sqlite3.Connection, name: str, args: dict, *, call_id: str, desk: Desk | None = None) -> tuple[str, bool]:
    """Returns (result text, is_error).

    Timeouts and 5xx are raised, not returned: we don't know whether the order
    landed, so the loop retries this same call. The idempotency key comes from
    Claude's saved tool-call id, so the server ignores it if it already landed.
    """
    try:
        if name == "read":
            path = args["path"]
            if path not in READS:
                return f"Unknown path. Allowed: {', '.join(READS)}", True
            if path.startswith("/docs/"):
                # Our saved copy. Mid-match the server began answering these with its website's home page.
                value = (ROOT / "agents" / "manuals" / f"{path[6:]}.md").read_text()
            elif not path.startswith("/"):
                value = (ROOT / path).read_text()
            else:
                value = client.get(path, **(args.get("params") or {}))
            if args.get("select") and not isinstance(value, str):
                value = _select(value, args["select"])
            return _render(value), False
        if name == "events":
            return _render(_events(db, args)), False
        if name == "query":
            return _query(args)
        if name == "act":
            if desk is None:
                return "You can't send orders. Put your recommendation in your report.", True
            actions = args["actions"]
            if not isinstance(actions, list) or not 1 <= len(actions) <= 64 \
                    or not all(isinstance(a, dict) and a.get("kind") for a in actions):
                return "actions must be a list of 1 to 64 objects, each with a kind", True
            if call_id not in desk.commitments:
                usd = desk.quote(actions, args.get("max_cost_usd"))
                if not desk.live:
                    return (f"ORDERS ARE OFF: {len(actions)} action(s) costing up to ${usd:,.0f} recorded but not sent. "
                            "No receipt will arrive."), False
                desk.commit(call_id, usd, str(args.get("reason", ""))[:200])
            # An order already committed is a retry that may have landed. It skips the checks and goes straight back
            # to the server, which ignores duplicates, so we never report "nothing was sent" about one that was.
            try:
                reply, receipts = desk.send(f"banjo-agent-{call_id}", actions)
            except SpaceRaceError as e:
                if e.status not in RETRY_STATUS and e.status < 500:
                    desk.release(call_id)  # refused outright, so nothing was spent
                raise
            return json.dumps({**reply, "receipts_so_far": receipts}), False
        return f"Unknown tool {name}", True
    except SpaceRaceError as e:
        if e.status in RETRY_STATUS or e.status >= 500:
            raise
        return str(e), True
    except Refused as e:
        return f"REFUSED, nothing was sent: {e}", True
    except (KeyError, IndexError, ValueError, TypeError) as e:
        return f"Bad tool input: {type(e).__name__}: {e}", True
