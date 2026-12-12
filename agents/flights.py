"""Flights the CFO can order. Each runs one of our mission scripts (ops/tools) as a child process.

Engine burns can have a one-tick window (2.5 s), far too fast for a model. So the CFO chooses the
flight, and the script that has already flown it does the timing. Before starting one we check its
cost against the order desk's limits, and its load, orbit and departure times.

A container restart kills a flight part-way. It is then reported as interrupted, never restarted:
the craft and cargo are still wherever they were, and the CFO decides what to do with them.
"""
from __future__ import annotations

import json
import logging
import math
import os
import re
import subprocess
import sys
import threading
from pathlib import Path
from typing import Callable

from ground.config import ROOT

from .orders import BLUEPRINTS, Desk, Refused

log = logging.getLogger("flights")

MAX_FLIGHTS = 2
MAX_LOAD_T = 52.0                 # heaviest load flown
MASS = {"Compute-LEO-1": 13.2, "Compute-High-1": 12.3, "Compute-Fab-1": 12.4}
GOODS = {"silicon": 2_600, "structural_parts": 5_900, "avionics": 36_000, "lox": 400, "lh2": 900}  # $/t, rounded up
ROCKET_USD = 620_000              # Banjo-Heavy-A, its fuel, and a margin for price swings
LOW_ORBITS = ("leo_return", "leo_freeflyer")
CLEAN_ORBITS = ("eml4_shipyard", "lunar_gateway", "sel1_sentinel", "meo_ring")
BEAM_T, BEAM_USD = 7.8, 105_000
MAX_DEBRIS_T = {"supply": 12.0, "beam": 30.0, "geo": 400.0, "fuel": 400.0, "carry": 400.0}   # the scripts' own limits
MAX_WAIT_TICKS = 50               # a carrier parked at leo_return overheats and dies after about 40 ticks
PREP_TICKS = 25                   # buy, fuel, launch and refuel before a burn
SHIP_DRY_T, VE_KMS = 24.861, 463.7907 * 9.80665 / 1000

FLY = {
    "name": "fly",
    "description": f"""\
Buy, fuel and fly one Banjo-Heavy-A rocket with a mission script that handles all the timing. It runs in the \
background for minutes and reports when it finishes or stops; you are woken. At most {MAX_FLIGHTS} at once. Costs, \
load, debris and departure times are checked first. Never repeat a flight because it is slow, and after one that \
stopped, read its log and the receipts, then finish the job with act: the rocket and cargo are usually still usable.

mission=supply: goods and stations to a low orbit, start them, scrap the rocket there for about 22 t of spare parts.
  node, goods (tonnes; {', '.join(GOODS)}), blueprints (Compute-LEO-1 or Compute-High-1).
mission=geo (ops/tools/geo.py): six power-beaming stations to geo_ring, started at 150% power. Takes no other fields. It flies four fuel \
rockets, then the carrier, and picks its own departure times. About $3.8M and 60 to 200 ticks. It refuels from our shared storage at \
leo_return, so don't start it while a teammate's geo batch is on its way there.
mission=beam (ops/tools/beam.py): power-beaming stations to leo_return, {BEAM_T} t each, started at full power. count (1 to 6). The rocket is scrapped there.
mission=fuel: fuel to storage at leo_return, for a later carry. lox_t, lh2_t, and goods={{"avionics": t}} \
if wanted. About a fifth of stored hydrogen was gone 30 ticks after two real deliveries, so send it just before it is needed, with 25% extra.
mission=carry: stations to a clean orbit. Launches to leo_return, refuels from storage there, burns at the tick you \
give, deploys and starts the stations, scraps the rocket. The fuel must already be in storage. dest ({', '.join(CLEAN_ORBITS)}), \
lox_t, lh2_t (to load from storage), windows (from plan_transfer; order it 25 to 50 ticks before the first, and keep the second, a fallback, close behind), blueprints (at most one \
Compute-Fab-1, the repair station).
Load limit {MAX_LOAD_T:.0f} t. Station masses: {', '.join(f'{k} {v} t' for k, v in MASS.items())}.""",
    "input_schema": {
        "type": "object",
        "properties": {
            "mission": {"type": "string", "enum": ["supply", "geo", "beam", "fuel", "carry"]},
            "count": {"type": "integer", "minimum": 1, "maximum": 6, "description": "Beam stations to carry."},
            "why": {"type": "string", "description": "One sentence: the return you expect."},
            "node": {"type": "string", "enum": list(LOW_ORBITS)},
            "goods": {"type": "object", "additionalProperties": {"type": "number"}},
            "blueprints": {"type": "array", "items": {"type": "string", "enum": list(MASS)}, "maxItems": 4},
            "dest": {"type": "string", "enum": list(CLEAN_ORBITS)},
            "lox_t": {"type": "number"},
            "lh2_t": {"type": "number"},
            "windows": {"type": "array", "minItems": 1, "maxItems": 2, "items": {
                "type": "object", "properties": {"depart_tick": {"type": "integer"}, "tof_hours": {"type": "number"}},
                "required": ["depart_tick", "tof_hours"], "additionalProperties": False}},
        },
        "required": ["mission", "why"],
        "additionalProperties": False,
    },
}
PLAN_TRANSFER = {
    "name": "plan_transfer",
    "description": "Find departure windows from leo_return to a clean orbit, with the burn each needs and the fuel to load "
                   "for it. Free, takes a few seconds. These are our own estimates: one real burn came out 4% below ours "
                   "and another 22% above, so the fuel figure carries 25% spare.",
    "input_schema": {
        "type": "object",
        "properties": {
            "dest": {"type": "string", "enum": list(CLEAN_ORBITS)},
            "from_tick": {"type": "integer"},
            "to_tick": {"type": "integer", "description": "At most 120 ticks after from_tick."},
            "payload_t": {"type": "number", "description": "Mass of the stations carried."},
        },
        "required": ["dest", "from_tick", "to_tick", "payload_t"],
        "additionalProperties": False,
    },
}


def plan_transfer(args: dict) -> str:
    from astro.lambert import transfer_dv
    dest, start, payload = args["dest"], int(args["from_tick"]), float(args["payload_t"])
    end = min(int(args["to_tick"]), start + 120)
    if dest not in CLEAN_ORBITS or end < start or not 0 < payload <= MAX_LOAD_T:
        raise ValueError("check dest, the tick range and payload_t")
    tofs = range(400, 4000, 150) if dest == "sel1_sentinel" else range(40, 500, 12)
    rows = []
    for tick in range(start, end + 1):
        options = [(r["dv_total_kms"], tof) for tof in tofs if (r := transfer_dv("leo_return", dest, tick, tof))]
        if options:
            rows.append((*min(options), tick))
    # Fuel left in the rocket after launching this payload, from real flights.
    onboard = max(0.0, 49.6 + (12.35 - payload) * 0.858)
    out = []
    for dv, tof, tick in sorted(rows)[:8]:
        need = (SHIP_DRY_T + payload) * (math.exp(dv * 1.25 / VE_KMS) - 1)
        load = max(0.0, need - onboard)
        out.append({"depart_tick": tick, "tof_hours": tof, "arrive_tick": tick + math.ceil(tof / 8.64), "burn_kms": round(dv, 2),
                    "load_lox_t": round(load * 6 / 7, 1), "load_lh2_t": round(load / 7, 1)})
    return json.dumps({"windows": out, "fuel_left_after_launch_t": round(onboard, 1)})


class Flights:
    """One flight at a time, with each flight's state saved so a restart can't lose track of it."""

    def __init__(self, data: Path, desk: Desk, wake: threading.Event):
        self.desk, self.wake = desk, wake
        desk.in_flight = lambda: {f["id"] for f in self.flying()}
        self.dir = data / "flights"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.mutex = threading.Lock()
        self.flights: dict[str, dict] = {}
        self.stream_db = os.environ.get("OPS_DB", "/tmp/ops.db")  # kept by the scripts' own recorder
        for path in self.dir.glob("*.json"):
            f = json.loads(path.read_text())
            if f["state"] == "flying":
                f["state"] = "interrupted"
                f["result"] = "Our container restarted during this flight, which stopped the script."
                self._save(f)
            self.flights[f["id"]] = f

    def _save(self, f: dict) -> None:
        tmp = self.dir / f"{f['n']}.tmp"
        tmp.write_text(json.dumps(f))
        tmp.replace(self.dir / f"{f['n']}.json")
        self.flights[f["id"]] = f

    def flying(self) -> list[dict]:
        return [f for f in list(self.flights.values()) if f["state"] == "flying"]

    # -- checks ------------------------------------------------------------
    def check_launch_code(self, script: str) -> None:
        """Refuse to fly if the server no longer gives our launch code a value it reads.

        A mid-match server restart once removed one, and the rocket ($543k) blew up on the pad.
        """
        program = re.search(r"ken_(ascent_heavy_v\d+)", "".join(
            (ROOT / "ops" / "tools" / f).read_text() for f in (script, "clean_orbit.py")))[1]  # beam.py launches through clean_orbit
        path = ROOT / "ops" / "flight_sw" / f"{program}.py"
        if not path.exists():
            raise Refused(f"we don't have the source of {program}, so it can't be checked against the server.")
        from ops.tools.lint_vm import lint
        if errors := lint(path.read_text()):
            raise Refused(f"our launch code {program} breaks the flight computer's rules: {'; '.join(errors[:3])}")
        reads = set(re.findall(r"""telem(?:\[|\.get\()\s*["'](\w+)["']""", path.read_text()))
        gives = set(self.desk.client.get("/v1/schema")["flight_computer_docs"]["telem_keys"])
        if missing := sorted(reads - gives):
            raise Refused(f"the server no longer provides {', '.join(missing)}, which our launch code {program} reads. "
                          "It would blow up on the pad. The code needs fixing and testing first.")

    def prepare(self, a: dict) -> tuple[list[str], float]:
        """Script arguments after the flight number, and the most it should cost. Raises ValueError or Refused."""
        kind, bps = a["mission"], list(a.get("blueprints") or [])
        goods = {k: float(v) for k, v in (a.get("goods") or {}).items()}
        lox, lh2 = float(a.get("lox_t") or 0), float(a.get("lh2_t") or 0)
        if unknown := (set(bps) - set(MASS)) | (set(goods) - set(GOODS)):
            raise ValueError(f"not something these flights carry: {', '.join(sorted(unknown))}")
        if min([lox, lh2, *goods.values()]) < 0 or not all(map(math.isfinite, [lox, lh2, *goods.values()])):
            raise ValueError("amounts must be zero or more")
        if self.desk.live and not _fresh(recorder_age()):
            raise Refused("the flight scripts' recorder has no fresh data, so a flight would fail. Try again shortly.")
        if kind == "supply":
            node = a.get("node")
            if node not in LOW_ORBITS or not (goods or bps) or "Compute-Fab-1" in bps:
                raise ValueError("supply needs node, and goods or blueprints (not Compute-Fab-1)")
            load, cost = sum(goods.values()) + sum(MASS[b] for b in bps), sum(GOODS[g] * q for g, q in goods.items())
            args = ["supply.py", "{n}", node, ",".join(f"{g}={q:g}" for g, q in goods.items()), *bps]
        elif kind == "beam":
            count = int(a.get("count") or 0)
            if not 1 <= count <= 6 or goods or bps:
                raise ValueError("beam needs count, 1 to 6, and carries nothing else")
            node, load, cost = "leo_return", count * BEAM_T, count * BEAM_USD
            # Station labels must be new too. Flight 501 builds beam-5010 to beam-5015.
            args = ["beam.py", "{n}", "{n}0", str(count)]
        elif kind == "geo":
            if goods or bps or lox or lh2 or a.get("windows") or a.get("count") not in (None, 6):
                raise ValueError("geo takes no other fields: it always carries six stations and plans its own fuel and departure")
            from ops.tools.invest import windows  # the same departure times the team's own runner uses
            if not (when := windows(self.desk.pulse()[0])):
                raise Refused("no affordable departure to geo_ring in the next 200 ticks. Try again later.")
            node, load = "leo_return", 6 * BEAM_T
            cost = 6 * BEAM_USD + 4 * (ROCKET_USD + 42 * GOODS["lox"] + 10 * GOODS["lh2"])  # the carrier itself is added below
            args = ["geo.py", "{n}", "{n}0", when]
        elif kind == "fuel":
            avionics = goods.pop("avionics", 0.0)
            if goods or bps or lox + lh2 <= 0:
                raise ValueError("fuel needs lox_t and lh2_t. The only goods it can add are avionics")
            node, load = "leo_return", lox + lh2 + avionics
            cost = lox * GOODS["lox"] + lh2 * GOODS["lh2"] + avionics * GOODS["avionics"]
            args = ["clean_orbit.py", "supply", "{n}", f"{lox:g}", f"{lh2:g}", *([f"{avionics:g}"] if avionics else [])]
        elif kind == "carry":
            node, load, cost = "leo_return", sum(MASS[b] for b in bps), 0.0
            windows = sorted((int(w["depart_tick"]), float(w["tof_hours"])) for w in a.get("windows") or [])
            if a.get("dest") not in CLEAN_ORBITS or not bps or not windows or bps.count("Compute-Fab-1") > 1:
                raise ValueError("carry needs dest, windows, and blueprints with at most one Compute-Fab-1")
            tick = self.desk.pulse()[0]
            if windows[0][0] < tick + PREP_TICKS:
                raise ValueError(f"the first departure must be at least {PREP_TICKS} ticks away. It is now tick {tick}")
            if windows[0][0] > tick + MAX_WAIT_TICKS:
                raise ValueError(f"the first departure is {windows[0][0] - tick} ticks away. A parked carrier overheats, so order this "
                                 f"{PREP_TICKS} to {MAX_WAIT_TICKS} ticks before departure")
            args = ["clean_orbit.py", "carry", "{n}", a["dest"], f"{lox:g}", f"{lh2:g}",
                    ",".join(f"{t}:{tof:g}" for t, tof in windows), *bps]
        else:
            raise ValueError("unknown mission")
        self.check_launch_code(args[0])
        if load > MAX_LOAD_T:
            raise ValueError(f"{load:.1f} t is over the {MAX_LOAD_T:.0f} t limit")
        debris = next(x["orbital_debris_t"] for x in self.desk.catalog()["nodes"] if x["id"] == node)
        if debris > MAX_DEBRIS_T[kind]:
            raise Refused(f"{node} has {debris:.0f} t of debris. This flight's limit is {MAX_DEBRIS_T[kind]:.0f} t.")
        return args, ROCKET_USD + cost + sum(BLUEPRINTS[b] for b in bps)

    def _number(self, used: str) -> int:
        """A flight number nobody has used. It names the rocket and its orders, so it must be new."""
        db = self.desk.open_db()
        try:
            seen = " ".join(r[0] for r in db.execute("SELECT data FROM packets WHERE kind IN ('action_receipt','telemetry_pulse') "
                                                     "ORDER BY stream_epoch DESC, seq DESC LIMIT 500"))
        finally:
            db.close()
        numbers = [int(x) for x in re.findall(r"heavy-(\d+)", used + " " + seen)] + [f["n"] for f in self.flights.values()]
        # Teammates number theirs from 1 and plan ahead, so ours start at 501 and can't clash.
        return max([x for x in numbers if 500 < x < 1000], default=500) + 1

    # -- flying ------------------------------------------------------------
    def start(self, id: str, a: dict, used: str) -> str:
        """`used` is text naming every rocket the team has flown or reserved (ledgers and plan)."""
        with self.mutex:
            if f := self.flights.get(id):
                return f"Flight {f['n']} was already ordered by this call. State: {f['state']}."
            if len(busy := self.flying()) >= MAX_FLIGHTS:
                raise Refused(f"flights {', '.join(str(f['n']) for f in busy)} are still under way. At most {MAX_FLIGHTS} at once.")
            args, cost = self.prepare(a)
            n = self._number(used)
            args = [x.replace("{n}", str(n)) for x in args]
            if not self.desk.live:
                return (f"ORDERS ARE OFF, so nothing was bought. This flight passed every check except the spending limits, which are "
                        f"applied when orders are on. Up to ${cost:,.0f}, as: {' '.join(args)}")
            self.desk.commit(id, cost, f"flight {n}: {a['mission']}")
            f = {"id": id, "n": n, "mission": a["mission"], "args": args, "usd": cost, "state": "flying", "result": "", "reported": False}
            self._save(f)  # before it starts, so a crash here can never fly it twice
            threading.Thread(target=self._fly, args=(f,), daemon=True).start()
        return f"Flight {n} (rocket heavy-{n}) has started, for up to ${cost:,.0f}. You will be woken when it finishes or stops."

    def command(self, f: dict) -> list[str]:
        return [sys.executable, "-u", str(ROOT / "ops" / "tools" / f["args"][0]), *f["args"][1:]]

    def _fly(self, f: dict) -> None:
        path = self.dir / f"{f['n']}.log"
        env = {**os.environ, "BANJO_LIVE": "1", "ACT_STRICT": "1", "DB_PATH": self.stream_db, "ACT_LOCK": self.desk.lock_path}
        if f["mission"] in ("fuel", "carry"):
            env["MAX_DEBRIS"] = str(MAX_DEBRIS_T[f["mission"]])  # they only pass through leo_return
        for secret in ("ANTHROPIC_API_KEY", "GITHUB_TOKEN", "CFO_GITHUB_TOKEN", "LAKE_INTERNAL_KEY", "DURABLE_API_TOKEN"):
            env.pop(secret, None)  # the scripts only need the game token
        try:
            with open(path, "w") as out:
                code = subprocess.run(self.command(f), cwd=ROOT, env=env, stdout=out, stderr=subprocess.STDOUT, timeout=3 * 3600).returncode
        except Exception as e:
            log.exception("flight %s could not run", f["n"])
            code = f"{type(e).__name__}"
        tail = path.read_text()[-2500:] if path.exists() else ""
        f = {**f, "state": "finished" if code == 0 else "stopped early", "result": tail}
        with self.mutex:
            self._save(f)
        log.info("flight %s %s", f["n"], f["state"])
        self.wake.set()

    def news(self) -> list[dict]:
        return [f for f in self.flights.values() if f["state"] != "flying" and not f["reported"]]

    def mark_reported(self, flights: list[dict]) -> None:
        with self.mutex:
            for f in flights:
                self._save({**f, "reported": True})


def recorder_age() -> int | None:
    """Seconds since the scripts' recorder last heard from the game. None if it never has."""
    import sqlite3
    import time
    try:
        db = sqlite3.connect(f"file:{os.environ.get('OPS_DB', '/tmp/ops.db')}?mode=ro", uri=True)
        try:
            last = db.execute("SELECT max(recv) FROM packets").fetchone()[0]
        finally:
            db.close()
        return None if last is None else int(time.time() - last)
    except sqlite3.Error:
        return None


def _fresh(age: int | None) -> bool:
    return age is not None and age < 30


def ops_recorder() -> None:
    """The mission scripts read the stream from their own small database, so keep their recorder running."""
    import time
    while True:
        env = {**os.environ, "DB_PATH": os.environ.get("OPS_DB", "/tmp/ops.db")}
        code = subprocess.run([sys.executable, "-m", "ground_segment.ingestor"], cwd=ROOT / "ops", env=env).returncode
        log.error("mission recorder exited (%s); restarting", code)
        time.sleep(1)
