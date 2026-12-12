"""The order desk: every order our cloud agents send goes through here, and so does every spending limit.

GAME_PLAN.md's spending rules, enforced in code so no model can talk itself past them:
- never spend our cash below $10M
- commit at most $8M to one order or flight
- commit at most a quarter of our cash to one order or flight, and at most a quarter over any
  10 minutes, so a big bet can't be split up to get around the limit
- no borrowing while we have spare cash
- nothing is given away to another company, and no real program is licensed out

Orders are sent one batch at a time. Receipts don't say which batch they belong to, so the mission
scripts in ops/tools share the same lock file (ACT_LOCK) and never read each other's receipts.
"""
from __future__ import annotations

import fcntl
import json
import os
import re
import sqlite3
import threading
import time
from pathlib import Path
from typing import Callable

from ground.client import Client

RESERVE = 10_000_000
MAX_ORDER = 8_000_000
BORROW_BELOW = 500_000  # separate from RESERVE, so raising the floor never makes borrowing easier
SHARE = 0.25
WINDOW_TICKS = 240   # 10 minutes
SETTLING_TICKS = 40  # a commitment may not have left our cash balance yet
STALE_S = 60
ASK_MARKUP = 1.35    # buying moves the price; the worst of our real fills was about 1.3x the listed one
BUILT = re.compile(r"built '.*' \(\S+\) at \S+ for \$([\d,]+)")
PACKED = re.compile(r"packed payload kit .*blueprint ([^,]+),.* for \$([\d,]+)")
BLUEPRINTS = {"Banjo-Heavy-A": 289_599, "Compute-LEO-1": 233_000, "Compute-High-1": 219_500, "Compute-Fab-1": 178_500}
GIVES_AWAY = {"transfer_cargo", "transfer_power", "transfer_propellant"}
# Can cost money, at a price only the sender can know. They must say the most it could cost.
ASK = {"build_earth_pad", "commission_shipyard_build", "subscribe_power_grid", "earth_surface_transfer",
       "accept_p2p_contract", "claim_consortium_leg", "set_peering_policy"}


class Refused(Exception):
    """Against the rules. Nothing was sent."""


class Desk:
    def __init__(self, data: Path, client: Client, open_db: Callable[[], sqlite3.Connection], live: bool):
        self.client, self.open_db, self.live = client, open_db, live
        self.path = data / f"commitments-{'live' if live else 'off'}.jsonl"
        self.lock_path = os.environ.setdefault("ACT_LOCK", "/tmp/banjo-act.lock")
        self.mutex = threading.RLock()
        self.commitments: dict[str, dict] = {}
        self._catalog: tuple[float, dict] = (0.0, {})
        if self.path.exists():
            for line in self.path.read_text().splitlines():
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue  # half a record from a crash
                self.commitments[rec["id"]] = rec

    # -- what we know ------------------------------------------------------
    def pulse(self) -> tuple[int, dict]:
        """Our latest state from the recorded stream. Refuses to act on old news."""
        db = self.open_db()
        try:
            row = db.execute("SELECT tick, data, strftime('%s','now') - strftime('%s', received_at) AS age FROM packets "
                             "WHERE kind='telemetry_pulse' ORDER BY stream_epoch DESC, seq DESC LIMIT 1").fetchone()
        finally:
            db.close()
        if not row or row["age"] > STALE_S:
            raise Refused("our live feed is down or just starting, so our cash and state are unknown. Try again shortly.")
        return row["tick"], json.loads(row["data"])

    def catalog(self) -> dict:
        at, value = self._catalog
        if time.time() - at > 20:
            value = self.client.catalog()
            self._catalog = (time.time(), value)
        return value

    def _blueprint(self, name: str) -> float | None:
        """Last price we really paid, else the known one."""
        db = self.open_db()
        try:
            for (data,) in db.execute("SELECT data FROM packets WHERE kind='action_receipt' AND data LIKE ? "
                                      "ORDER BY stream_epoch DESC, seq DESC LIMIT 1", (f"%blueprint {name},%",)):
                if m := PACKED.search(json.loads(data).get("summary") or ""):
                    return float(m[2].replace(",", ""))
        finally:
            db.close()
        return BLUEPRINTS.get(name)

    # -- prices ------------------------------------------------------------
    def price(self, a: dict) -> float | None:
        """The most this action should cost. None means we can't tell."""
        kind = a["kind"]
        num = lambda k: abs(float(a.get(k) or 0))
        if kind == "spot_trade":
            if float(a["delta_tonnes"]) <= 0:
                return 0.0
            hub = "earth_uchinoura" if a.get("node_id") in (None, "earth") else a["node_id"]
            listed = self.catalog()["spot_prices_by_hub"].get(hub, {}).get(a["commodity"])
            return None if listed is None else num("delta_tonnes") * listed * ASK_MARKUP
        if kind == "build_assembly":
            cost = self._blueprint(a["blueprint_id"])
            return None if cost is None else cost * (1.08 if a.get("insured") else 1.0)
        if kind == "propose_p2p_contract":
            return num("payment")
        if kind == "post_market_order":
            return num("limit_price") * num("quantity") * 1.005 if a.get("side") == "buy" else 0.0
        if kind == "buy_depot_fuel":
            return num("max_unit_price") * sum(float(q) for q in a["propellant"].values())
        if kind == "submit_rfp_bid":
            return num("ask_payout") * 0.10
        if kind == "propose_consortium":
            return num("sponsor_bounty")
        if kind == "repay_credit":
            return num("amount")
        if kind in ASK:
            return None
        return 0.0

    def _forbidden(self, a: dict, cash: float) -> str | None:
        kind = a["kind"]
        if kind == "draw_credit" and cash > BORROW_BELOW:
            return "we don't borrow while we have spare cash"
        if kind in GIVES_AWAY and a.get("to_company_id") not in (None, "", self.client_company()):
            return "that gives our goods or power to another company"
        if kind == "set_trusted_peers" and (a.get("allow_all_transfers") or a.get("trusted_companies")):
            return "that lets other companies move goods in and out of our craft"
        if kind == "accept_p2p_contract":
            deal = next((c for c in self.client.get("/v1/p2p/contracts")["contracts"] if c["id"] == a.get("contract_id")), None)
            terms = (deal or {}).get("terms") or {}
            if terms.get("kind") == "software_license":
                return "software licences are handled by the Banjoberg sales agent"
        return None

    def client_company(self) -> str:
        return os.environ.get("SPACERACE_COMPANY_ID", "co-36927")

    def quote(self, actions: list[dict], declared: float | None = None) -> float:
        """Cost of a batch, after checking each action is allowed at all."""
        _, p = self.pulse()
        prices = []
        if declared is not None and not 0 <= float(declared) < float("inf"):
            raise Refused("max_cost_usd must be zero or more")
        for a in actions:
            if why := self._forbidden(a, p["cash"]):
                raise Refused(f"{a['kind']}: {why}.")
            prices.append(self.price(a))
        known = sum(x for x in prices if x is not None)
        if None in prices and declared is None:
            kinds = ", ".join(sorted({a["kind"] for a, x in zip(actions, prices) if x is None}))
            raise Refused(f"can't price {kinds}. Work out the most it could cost and send it again with max_cost_usd.")
        return max(known, float(declared or 0))

    # -- limits ------------------------------------------------------------
    def commit(self, id: str, usd: float, what: str) -> None:
        """Reserve the money, or raise Refused. Repeating an id never counts twice."""
        with self.mutex:
            if id in self.commitments:
                return
            tick, p = self.pulse()
            if usd > 0:
                cash = p["cash"]
                recent = [c for c in self.commitments.values() if c["tick"] > tick - WINDOW_TICKS]
                spent = sum(c["usd"] for c in recent)
                settling = sum(c["usd"] for c in recent if c["tick"] > tick - SETTLING_TICKS)
                if usd > MAX_ORDER:
                    raise Refused(f"${usd:,.0f} is over the ${MAX_ORDER:,} limit for one order or flight. "
                                  "Put it in the plan as a proposal instead of splitting it up.")
                if cash - settling - usd < RESERVE:
                    raise Refused(f"${usd:,.0f} would take us below the ${RESERVE:,} cash floor. Cash is ${cash:,.0f}, "
                                  f"and ${settling:,.0f} was committed in the last {SETTLING_TICKS} ticks.")
                limit = SHARE * (cash + spent)
                if spent + usd > limit:
                    raise Refused(f"${usd:,.0f} is over the limit. We may commit a quarter of our cash (${limit:,.0f}) in any "
                                  f"{WINDOW_TICKS} ticks, and ${spent:,.0f} is already used.")
            self._save({"id": id, "tick": tick, "usd": round(usd, 2), "what": what})

    def release(self, id: str) -> None:
        """The server refused it, so the money was never spent."""
        with self.mutex:
            if id in self.commitments:
                self._save({**self.commitments[id], "usd": 0.0})

    def _save(self, rec: dict) -> None:
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
            f.flush()
            os.fsync(f.fileno())
        self.commitments[rec["id"]] = rec

    # -- proving it works --------------------------------------------------
    def check_orders(self) -> str:
        """Send one free order that changes nothing, then the same one again.

        It proves on the real server that orders arrive, get receipts, and can't run twice.
        It sets a running compute station to the settings our scripts already gave it.
        """
        _, p = self.pulse()
        station = next((a for a in p["assemblies"] if re.match(r"compute-\w*[a-eg-z0-9]$", a["label"]) and not a.get("in_transit")
                        and (a.get("health") or 0) > 0.5 and a.get("link_tier") == "high_gain_pass"), None)
        if not station:
            return "skipped: no station in contact"
        key = f"banjo-check-{int(time.time())}"
        order = [{"kind": "set_policy", "assembly_id": station["assembly_id"], "enabled": True, "duty_cycle": 1.0, "priority": 1}]
        _, receipts = self.send(key, order, wait_s=15)
        again, _ = self.send(key, order, wait_s=0)
        if not again.get("deduplicated"):
            return "FAILED: a repeated order was not recognised as a repeat"
        ours = [r for r in receipts if "policy" in (r.get("summary") or "")]  # teammates' receipts arrive here too
        if not ours:
            return "unclear: accepted, but no receipt seen within 15 s"
        return "ok" if ours[0].get("ok") else f"FAILED: {ours[0].get('summary')}"

    # -- sending -----------------------------------------------------------
    def send(self, key: str, actions: list[dict], wait_s: float = 10) -> tuple[dict, list[dict]]:
        """Send one batch and return (server reply, receipts seen so far). Safe to repeat with the same key."""
        if not self.live:
            raise Refused("orders are off")
        with open(self.lock_path, "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            db = self.open_db()
            try:
                last = db.execute("SELECT stream_epoch e, seq s FROM packets ORDER BY stream_epoch DESC, seq DESC LIMIT 1").fetchone()
                e, s = (last["e"], last["s"]) if last else (0, 0)
                reply = self.client.actions(actions, idempotency_key=key)
                got: list[dict] = []
                end = time.time() + (0 if reply.get("deduplicated") else wait_s)
                while time.time() < end and len(got) < len(actions):
                    time.sleep(0.3)
                    got = [{"tick": r["tick"], **json.loads(r["data"])} for r in db.execute(
                        "SELECT tick, data FROM packets WHERE kind='action_receipt' AND (stream_epoch > ? OR "
                        "(stream_epoch = ? AND seq > ?)) ORDER BY stream_epoch, seq", (e, e, s))]
                return reply, got
            finally:
                db.close()
