"""Durable mission workflows, after the "Hybrid Swarm" event cookbook.

Every rocket we build is one workflow:

    PLANNED > FUELED > AWAITING_WEATHER > LAUNCHED > IN_TRANSIT > ARRIVED > DEPLOYED > COMPLETE   (or FAILED)

A state changes only when a packet from the game server proves it: an action receipt, a flight playback,
an event or a telemetry pulse. Nothing advances because we sent an order. Each change is one line in an
append-only file, with the packet that proved it, so a restart reads the file and carries on from there.

This also covers any rocket a teammate flies, because it follows the stream and not our own orders.
It wakes the CFO when a flight fails, a survey comes back, a new contract opens or a rocket is stuck on the pad.
It never sends an order.
"""
from __future__ import annotations

import json
import logging
import re
import threading
import time
from collections import Counter, deque
from pathlib import Path
from typing import Callable

log = logging.getLogger("workflows")

ACTIVE = ("PLANNED", "FUELED", "AWAITING_WEATHER", "LAUNCHED", "IN_TRANSIT", "ARRIVED", "DEPLOYED")
KINDS = ("action_receipt", "flight_playback", "event", "telemetry_pulse", "recon_geoscan")
STUCK_TICKS = 60       # on the pad this long: fuel is boiling off
MISSING_PULSES = 4     # telemetry stops listing a craft: it is gone, whatever its last receipt said
RFP_EVERY_S = 60
QUIET_TICKS = 40

BUILT = re.compile(r"^built '((?:heavy|lifter)-\d+\w*)' \((asm-\d+)\)")
FUELED = re.compile(r"^refueled (asm-\d+) at earth_")
ARRIVED = re.compile(r"^(asm-\d+) arrived at (\w+)")
DEPLOYED = re.compile(r"^deployed kit \S+ as '[a-z]+-(\d+)[a-z]*' \(asm-\d+\) at (\w+)")
SCRAPPED = re.compile(r"^scrapped '[^']+' \((asm-\d+)\)")


class Workflows:
    def __init__(self, path: Path, open_db: Callable, rfps: Callable[[], dict] | None, wake: threading.Event):
        self.path, self.open_db, self.rfps, self.wake = path, open_db, rfps, wake
        self.crafts: dict[str, dict] = {}        # asm id -> workflow
        self.cursor: tuple[int, int] = (0, 0)
        self.tick = 0
        self.missing: Counter = Counter()
        self.known_rfps: set[str] | None = None
        self._alarms: deque[str] = deque(maxlen=20)
        self._stuck: set[str] = set()
        self.scans: dict[str, int] = {}
        self.mutex = threading.Lock()
        if path.exists():
            text = path.read_text()
            if text and not text.endswith("\n"):
                with open(path, "a") as f:
                    f.write("\n")  # a crash cut the last line off; don't join the next one to it
            for line in text.splitlines():
                try:
                    self._apply(json.loads(line))
                except (json.JSONDecodeError, KeyError):
                    log.warning("skipping a damaged line in %s", path.name)  # cut off by a crash mid-write

    # -- the record ---------------------------------------------------------
    def _apply(self, r: dict) -> None:
        w = self.crafts.setdefault(r["id"], {"id": r["id"], "label": r["label"], "node": None, "trace": []})
        w.update(state=r["state"], tick=r["tick"], node=r.get("node") or w["node"])
        w["trace"].append(r)
        self.cursor = max(self.cursor, (r["epoch"], r["seq"]))

    def _advance(self, asm: str, state: str, pkt: dict, proof: str, label: str = "", node: str | None = None) -> None:
        w = self.crafts.get(asm)
        if w and w["state"] == state and (node is None or node == w["node"]):
            return
        r = {"id": asm, "label": label or w["label"], "state": state, "tick": pkt["tick"], "epoch": pkt["epoch"], "seq": pkt["seq"],
             "node": node, "packet": pkt["kind"], "proof": proof[:300]}
        with self.mutex:
            with open(self.path, "a") as f:
                f.write(json.dumps(r) + "\n")
            self._apply(r)
        log.info("%s %s tick=%s proof=%s %s", r["label"], state, r["tick"], r["packet"], r["proof"][:120])

    def _alarm(self, tick: int, text: str) -> None:
        self._alarms.append(f"Tick {tick}: {text}")
        self.wake.set()

    def take_alarms(self) -> list[str]:
        out = []
        while self._alarms:
            out.append(self._alarms.popleft())
        return out

    # -- packets ------------------------------------------------------------
    def handle(self, pkt: dict) -> None:
        """One packet: {epoch, seq, tick, kind, data}. A packet already used is ignored."""
        at = (pkt["epoch"], pkt["seq"])
        if at <= self.cursor:
            return
        tick = pkt["tick"] or self.tick
        if tick < self.tick:
            self._alarm(tick, f"The game server restarted and went back from tick {self.tick}. Anything done since tick {tick} "
                              "may be undone, and things we sold or scrapped may be back. Check before relying on it.")
            self.scans.clear()
        self.cursor, self.tick = at, tick
        getattr(self, f"_on_{pkt['kind']}")(pkt, pkt["data"])

    def _on_action_receipt(self, pkt: dict, d: dict) -> None:
        text = d.get("summary") or ""
        if not d.get("ok"):
            return  # a refused order changes nothing
        if m := BUILT.match(text):
            self._advance(m[2], "PLANNED", pkt, text, label=m[1], node=text.split(" at ")[1].split()[0])
        elif (m := FUELED.match(text)) and self._state(m[1]) == "PLANNED":
            self._advance(m[1], "FUELED", pkt, text)
        elif m := DEPLOYED.match(text):
            # Stations carry their rocket's number: compute-35f came on heavy-35.
            for w in list(self.crafts.values()):
                if w["state"] in ("ARRIVED", "DEPLOYED") and w["node"] == m[2] and w["label"].split("-")[1] == m[1]:
                    self._advance(w["id"], "DEPLOYED", pkt, text)
        elif (m := SCRAPPED.match(text)) and self._state(m[1]) in ACTIVE:
            self._advance(m[1], "COMPLETE", pkt, text)

    def _on_flight_playback(self, pkt: dict, d: dict) -> None:
        asm, text = d.get("assembly_id"), d.get("diagnostic") or ""
        ok = d.get("outcome") == "success"
        if self._state(asm) in ACTIVE and (not ok or d.get("phase") == "ascent"):
            self._advance(asm, "LAUNCHED" if ok else "FAILED", pkt, text or str(d.get("outcome")))
        if not ok:
            self._alarm(pkt["tick"], f"{d.get('assembly_label')} failed during {d.get('phase')} ({d.get('outcome')}): {text} "
                                     f"Flight time {d.get('flight_time_s')} s, max-Q {(d.get('peak_q_pa') or 0) / 1000:.0f} kPa, "
                                     f"peak {d.get('peak_g_load')} g. Find the cause before anything else launches.")

    def _on_event(self, pkt: dict, d: dict) -> None:
        text = d.get("message") or ""
        if (m := ARRIVED.match(text)) and self._state(m[1]) in ACTIVE:
            self._advance(m[1], "ARRIVED", pkt, text, node=m[2])

    def _on_telemetry_pulse(self, pkt: dict, d: dict) -> None:
        clearance = (d.get("home_weather") or {}).get("clearance")
        craft = {a["assembly_id"]: a for a in d.get("assemblies") or []}
        for w in list(self.crafts.values()):
            asm, state = w["id"], w["state"]
            a = craft.get(asm)
            if state not in ACTIVE:
                if a and pkt["epoch"] > w["trace"][-1]["epoch"]:  # a restart brought it back
                    node = a.get("node_id") or ""
                    back = "IN_TRANSIT" if a.get("in_transit") else "PLANNED" if node.startswith("earth_") else "ARRIVED"
                    self._advance(asm, back, pkt, f"Back in telemetry after a server restart (it was {state})", node=node)
                    self._alarm(pkt["tick"], f"{w['label']} is back at {node} after a server restart, though it was {state}.")
                continue
            if a is None:
                self.missing[asm] += 1
                if self.missing[asm] >= MISSING_PULSES:
                    self._advance(asm, "FAILED", pkt, f"No longer in our telemetry. Last state: {state}. Destroyed, or undone by a server restart.")
                    self._alarm(pkt["tick"], f"{w['label']} has disappeared from telemetry (it was {state}). "
                                             "Don't count on it or its cargo.")
                continue
            self.missing[asm] = 0
            if state == "FUELED" and clearance and clearance != "clear":
                self._advance(asm, "AWAITING_WEATHER", pkt, f"Pad clearance is {clearance}")
            elif state in ("LAUNCHED", "ARRIVED", "DEPLOYED") and a.get("in_transit"):
                self._advance(asm, "IN_TRANSIT", pkt, f"Telemetry: in transit from {a.get('node_id')}")
            elif state in ("PLANNED", "FUELED", "AWAITING_WEATHER") and asm not in self._stuck and pkt["tick"] - w["trace"][0]["tick"] >= STUCK_TICKS:
                self._stuck.add(asm)
                self._alarm(pkt["tick"], f"{w['label']} has been on the pad for {STUCK_TICKS} ticks (state: {state}). Launch it or scrap it.")

    def _on_recon_geoscan(self, pkt: dict, d: dict) -> None:
        body, last = d.get("body_id"), self.scans.get(d.get("body_id"), -QUIET_TICKS)
        if 0 <= pkt["tick"] - last < QUIET_TICKS:
            return  # a survey arrives in several parts; one wake-up is enough
        self.scans[body] = pkt["tick"]
        self._alarm(pkt["tick"], f"A survey of {d.get('body_id')} is coming in. "
                                 "Use events with kind recon_geoscan to read it.")

    def _state(self, asm: str | None) -> str | None:
        return (self.crafts.get(asm) or {}).get("state")

    # -- contracts ----------------------------------------------------------
    def check_rfps(self) -> None:
        listing = self.rfps()
        rows = {r["id"]: r for r in listing.get("rfps") or []}
        if self.known_rfps is not None:
            for id in rows.keys() - self.known_rfps:
                r = rows[id]
                self._alarm(listing.get("tick") or self.tick, f"New contract open for bids: {id}, pays ${r.get('payout') or 0:,.0f}, "
                            f"bids close tick {r.get('bid_deadline_tick')}, work due tick {r.get('deadline_tick')}. Read /v1/rfps before deciding.")
        self.known_rfps = (self.known_rfps or set()) | rows.keys()

    # -- views --------------------------------------------------------------
    def active(self) -> list[dict]:
        return [w for w in list(self.crafts.values()) if w["state"] in ACTIVE]

    def counts(self) -> dict[str, int]:
        return dict(Counter(w["state"] for w in list(self.crafts.values())))

    def summary(self) -> str:
        return "\n".join(f"- {w['label']} ({w['id']}): {w['state']} at {w['node']} since tick {w['tick']}" for w in self.active())

    # -- loop ---------------------------------------------------------------
    def poll(self) -> None:
        db = self.open_db()
        try:
            e, s = self.cursor
            rows = db.execute(f"SELECT stream_epoch, seq, tick, kind, data FROM packets WHERE kind IN ({','.join('?' * len(KINDS))}) AND "
                              "(stream_epoch > ? OR (stream_epoch = ? AND seq > ?)) ORDER BY stream_epoch, seq LIMIT 2000",
                              (*KINDS, e, e, s)).fetchall()
        finally:
            db.close()
        for r in rows:
            self.handle({"epoch": r[0], "seq": r[1], "tick": r[2], "kind": r[3], "data": json.loads(r[4])})

    def run(self) -> None:
        next_rfps = 0.0
        while True:
            try:
                self.poll()
                if self.rfps and time.time() >= next_rfps:
                    next_rfps = time.time() + RFP_EVERY_S
                    self.check_rfps()
            except Exception:
                log.exception("workflow step failed; carrying on")
            time.sleep(1)


def show(path: Path) -> str:
    """The saved workflows as text, for people. `python -m agents.workflows FILE`"""
    flows = Workflows(path, lambda: None, None, threading.Event())
    out = []
    for w in flows.crafts.values():
        out.append(f"\n{w['label']} ({w['id']}): {w['state']}")
        out += [f"  tick {r['tick']:>5}  {r['state']:<17} {r['packet']:<16} {r['epoch']}:{r['seq']:<6} {r['proof'][:110]}" for r in w["trace"]]
    return "\n".join(out) or "no workflows yet"


if __name__ == "__main__":
    import sys
    print(show(Path(sys.argv[1])))
