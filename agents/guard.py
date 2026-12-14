"""The guard: plain code that looks after the stations every tick, without waiting for a model.

A station in a dirty orbit can lose 2% health per tick (2.5 s) and the CFO can think for minutes, so
repairs can't wait for it. Each tick the guard:
- repairs worn stations, the repair station itself first, and keeps that station's battery charged
  (we lost 21 stations when the only one at leo_freeflyer ran flat)
- raises alarms, which wake the CFO and interrupt it mid-turn

Only one repair watcher may run across the team. If repairs we didn't order show up, the guard stands
by, and takes over by itself if they stop. With orders off it only records what it would have done.
"""
from __future__ import annotations

import json
import logging
import os
import re
import threading
import time
from collections import deque

from .orders import Desk, Refused

log = logging.getLogger("guard")

REPAIRER = re.compile(os.environ.get("GUARD_REPAIRERS", r"^compute-(6|\d+f)$"))  # stations with a fabricator
OURS = ("compute-", "beam-", "solar-", "yard-", "farm-", "mine-", "heavy-", "tug-", "probe-")   # as ops/ground_segment/watcher.py
EARNERS = ("compute-", "beam-")   # repaired first; they can also lend battery power
REPAIR_BELOW = 0.92     # damage over about 25% also needs avionics, so never let it get there
DYING, WRECK = 0.35, 0.055
COOLDOWN = 3            # ticks before ordering the same repair again
SHORT_COOLDOWN = 12     # after a refusal for lack of avionics
BATCH = 40
KWH_PER_DAMAGE, MAX_STEP = 62, 0.25   # one repair restores up to 25% and takes 62 kWh per 100%
DONOR_KWH, TRANSFER_KWH, ARRIVES_KWH = 70, 60.0, 54
KEEP_KWH = 45           # top the repair station up below this, before it is needed
STANDBY_TICKS = 12
ALARM_EVERY = 40        # ticks before the same alarm is raised again

RESTORED = re.compile(r"robotic repair restored (asm-\d+) .*?([\d.]+)t parts")
NO_PARTS = re.compile(r"repair at '(\w+)' requires ([\d.]+)t structural_parts \(have ([\d.]+)t\)"
                      r"(?: \+ ([\d.]+)t avionics \(have ([\d.]+)t\))?")
NO_POWER = re.compile(r"repair at '(\w+)' requires ([\d.]+) kWh power")
NO_ROBOT = re.compile(r"repair at '(\w+)' requires co-located robotic")


def health(a: dict) -> float:
    return a.get("health") or 0.0


def alive(a: dict) -> bool:
    return not a.get("in_transit") and health(a) > WRECK


def reachable(a: dict) -> bool:
    return alive(a) and a.get("link_tier") == "high_gain_pass"


def plan_repairs(p: dict, tick: int, hold: dict[str, int]) -> list[dict]:
    """The orders to send this tick, most urgent first. Changes `hold`, nothing else."""
    craft = [a for a in p["assemblies"] if a["label"].startswith(OURS)]
    orders: list[dict] = []
    for node in sorted({a["node_id"] for a in craft}):
        here = [a for a in craft if a["node_id"] == node and reachable(a)]
        robots = [a for a in here if REPAIRER.match(a["label"])]
        if not robots:
            continue
        robot = max(robots, key=lambda a: a.get("battery_kwh") or 0)
        names = {a["label"] for a in robots}
        donors = sorted((a for a in here if a["label"] not in names and a["label"].startswith(EARNERS) and (a.get("battery_kwh") or 0) >= DONOR_KWH),
                        key=lambda a: a["battery_kwh"])
        power = robot.get("battery_kwh") or 0

        def top_up() -> bool:
            nonlocal power
            if not donors:
                return False
            orders.append({"kind": "transfer_power", "from_assembly_id": donors.pop()["label"],
                           "to_assembly_id": robot["label"], "kwh": TRANSFER_KWH})
            power += ARRIVES_KWH
            return True

        if power < KEEP_KWH and tick >= hold.get(f"power:{node}", 0) and top_up():
            hold[f"power:{node}"] = tick + COOLDOWN

        def urgency(a: dict) -> tuple:
            if a["label"] in names:
                return (0, health(a))          # without it nothing else gets repaired
            if health(a) < DYING:
                return (1, health(a))
            return (2 if a["label"].startswith(EARNERS) else 3, -health(a))   # the cheap repairs, before they need avionics

        due = [a for a in here if health(a) < REPAIR_BELOW and tick >= hold.get(a["label"], 0)]
        for a in sorted(due, key=urgency):
            if len(orders) >= BATCH:
                break
            need = min(MAX_STEP, 1 - health(a)) * KWH_PER_DAMAGE + 1
            if power < need and not top_up():
                continue
            orders.append({"kind": "repair_assembly", "assembly_id": a["label"]})
            power -= need
            hold[a["label"]] = tick + COOLDOWN
    return orders


def find_alarms(p: dict, before: dict | None, refusals: list[str]) -> dict[str, str]:
    """What the CFO should know now, keyed so each is raised once. `before` is our state about 40 ticks ago."""
    out: dict[str, str] = {}
    stations = [a for a in p["assemblies"] if a["label"].startswith(EARNERS) and not a.get("in_transit")]
    for node in sorted({a["node_id"] for a in stations}):
        here = [a for a in stations if a["node_id"] == node]
        robots = [a for a in here if REPAIRER.match(a["label"]) and alive(a)]
        if not robots and before and any(REPAIRER.match(a["label"]) and a["node_id"] == node and alive(a)
                                         for a in before["assemblies"]):
            out[f"robot:{node}"] = f"The last repair station at {node} is gone. {len(here)} station(s) there can't be repaired."
        for r in robots:
            if (r.get("battery_kwh") or 0) < 20:
                out[f"battery:{node}"] = (f"Repair station {r['label']} at {node} is down to {r.get('battery_kwh') or 0:.0f} kWh. "
                                          "Repairs stop when it runs out, whatever parts we have.")
        low = sorted((a for a in here if health(a) < 0.80), key=health)
        if low and robots:
            out[f"health:{node}"] = f"Repairs are falling behind at {node}: " + ", ".join(f"{a['label']} {health(a):.0%}" for a in low[:8])
    for a in stations:
        if (a.get("bus_temp_k") or 0) > 370:
            out[f"heat:{a['label']}"] = f"{a['label']} is overheating at {a['bus_temp_k']:.0f} K. Damage starts at 395 K."
    for text in refusals:
        if m := NO_PARTS.search(text):
            node, parts, have, avionics, have_avionics = m.groups()
            if float(have) < float(parts):
                out[f"parts:{node}"] = f"{node} is out of spare parts ({have} t left). Repairs there are failing."
            if avionics and float(have_avionics) < float(avionics):
                out[f"avionics:{node}"] = (f"{node} is out of avionics ({have_avionics} t left). Stations with more than about "
                                           "25% damage there can't be repaired.")
        elif m := NO_POWER.search(text):
            out[f"power:{m[1]}"] = f"Repairs at {m[1]} are failing because the repair station has no power."
        elif m := NO_ROBOT.search(text):
            out[f"robot:{m[1]}"] = f"Repairs at {m[1]} are failing because no repair station is working there."
    if before:
        now = {a["label"] for a in p["assemblies"] if alive(a) or a.get("in_transit")}
        for a in before["assemblies"]:
            if a["label"].startswith(EARNERS) and alive(a) and a["label"] not in now:
                out[f"lost:{a['label']}"] = f"{a['label']} at {a['node_id']} was lost or scrapped."
    if p["cash"] < 1_000_000:
        out["cash"] = f"Cash is down to ${p['cash']:,.0f}."
    return out


class Guard:
    def __init__(self, desk: Desk, wake: threading.Event, logbook=None):
        self.desk, self.wake, self.logbook = desk, wake, logbook
        self.hold: dict[str, int] = {}
        self.ordered: dict[str, int] = {}    # asm id -> tick we ordered its repair
        self.raised: dict[str, int] = {}
        self.history: deque = deque(maxlen=ALARM_EVERY)
        self.cursor: tuple[int, int] | None = None
        self.last_tick = self.standby_until = -1
        self.tally = {"since": None, "good": 0, "bad": 0}
        self._alarms: deque[str] = deque(maxlen=40)
        self.status = {"state": "starting"}

    def take_alarms(self) -> list[str]:
        out = []
        while self._alarms:
            out.append(self._alarms.popleft())
        return out

    def receipts(self) -> list[dict]:
        """Receipts since the last look, whoever sent the orders."""
        db = self.desk.open_db()
        try:
            if self.cursor is None:
                row = db.execute("SELECT stream_epoch, seq FROM packets ORDER BY stream_epoch DESC, seq DESC LIMIT 1").fetchone()
                self.cursor = (row[0], row[1]) if row else (0, 0)
                return []
            e, s = self.cursor
            rows = db.execute("SELECT stream_epoch, seq, tick, data FROM packets WHERE kind='action_receipt' AND "
                              "(stream_epoch > ? OR (stream_epoch = ? AND seq > ?)) ORDER BY stream_epoch, seq", (e, e, s)).fetchall()
        finally:
            db.close()
        if rows:
            self.cursor = (rows[-1][0], rows[-1][1])
        return [{"tick": r[2], **json.loads(r[3])} for r in rows]

    def step(self) -> list[dict]:
        """One look at the world. Returns the orders sent, or that would have been sent."""
        tick, p = self.desk.pulse()
        if tick == self.last_tick:
            return []
        if tick < self.last_tick:  # the server restarted and rolled back
            self.hold.clear(); self.ordered.clear(); self.raised.clear(); self.history.clear()
            self.last_tick = -1
        if self.last_tick < 0:
            self.standby_until = tick + STANDBY_TICKS   # first see whether another watcher is already working
        self.last_tick = tick
        refusals = []
        for r in self.receipts():
            text = r.get("summary") or ""
            if m := RESTORED.search(text):
                self.tally["good"] += 1
                if tick - self.ordered.get(m[1], -99) > STANDBY_TICKS:
                    self.standby_until = tick + STANDBY_TICKS   # someone else is repairing
            elif "repair at" in text and not r.get("ok"):
                self.tally["bad"] += 1
                refusals.append(text)
                if (m := NO_PARTS.search(text)) and m[4] and float(m[5]) < float(m[4]):
                    for a in p["assemblies"]:  # don't spend turns on repairs that need what we haven't got
                        if a["node_id"] == m[1] and health(a) < 1 - MAX_STEP:
                            self.hold[a["label"]] = tick + SHORT_COOLDOWN
        self.raise_alarms(tick, p, refusals)
        self.history.append(p)
        other = tick < self.standby_until
        self.status = {"state": "standing_by_for_other_watcher" if other else "guarding" if self.desk.live else "orders_off",
                       "tick": tick, "other_repair_watcher_seen": other}
        orders = [] if other else plan_repairs(p, tick, self.hold)
        if orders and self.desk.live:
            ids = {a["label"]: a["assembly_id"] for a in p["assemblies"]}
            for o in orders:
                if o["kind"] == "repair_assembly":
                    self.ordered[ids[o["assembly_id"]]] = tick
            # Short wait: the next tick matters more than this one's receipts, which we read anyway.
            # The key comes from the stream epoch and tick, so the same tick's repairs can't be sent twice.
            self.desk.send(f"banjo-guard-{self.cursor[0]}-{tick}", orders, wait_s=4)
        if orders:
            log.info("tick=%s %s %s", tick, "sent" if self.desk.live else "would send", json.dumps(orders))
        self.write_log(tick)
        return orders

    def raise_alarms(self, tick: int, p: dict, refusals: list[str]) -> None:
        for key, text in find_alarms(p, self.history[0] if self.history else None, refusals).items():
            if tick - self.raised.get(key, -ALARM_EVERY) >= ALARM_EVERY:
                self.raised[key] = tick
                self._alarms.append(f"Tick {tick}: {text}")
                log.warning("ALARM tick=%s %s", tick, text)
                self.wake.set()

    def write_log(self, tick: int) -> None:
        """One ledger row per 100 ticks, in the background so GitHub can't slow repairs."""
        if not (self.desk.live and self.logbook) or not self.ordered:
            return
        since = self.tally["since"]
        if since is None:
            self.tally["since"] = tick
        elif tick - since >= 100:
            good, bad = self.tally["good"], self.tally["bad"]
            self.tally = {"since": tick, "good": 0, "bad": 0}
            if good or bad:
                threading.Thread(target=self._log, args=(tick, since, good, bad), daemon=True).start()

    def _log(self, tick: int, since: int, good: int, bad: int) -> None:
        try:
            self.logbook(f"guard-{since}-{tick}", tick, f"Guard repaired stations {good} times since tick {since}", 0,
                         f"{bad} refused", "Debris wear. Automatic")
        except Exception:
            log.exception("ledger row not written")

    def run(self) -> None:
        while True:
            try:
                self.step()
            except Refused as e:
                self.status = {"state": "waiting_for_feed", "reason": str(e)}
            except Exception:
                log.exception("guard step failed; carrying on")
            time.sleep(0.5)
