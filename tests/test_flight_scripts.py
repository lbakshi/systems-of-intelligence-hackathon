"""Our real mission scripts, run by the CFO's flight runner against a fake game server. $0, about 40 s."""
import json
import re
import sqlite3
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

import os

# The mission scripts read these as they are imported. GitHub has no .env, so give them harmless values.
os.environ.setdefault("SPACERACE_API_URL", "http://127.0.0.1:1")
os.environ.setdefault("SPACERACE_API_TOKEN", "sr-test")

from agents.flights import Flights
from agents.orders import Desk
from ground import db
from ops.ground_segment.store import SCHEMA


class Server:
    """Just enough physics: orders succeed at once, a launch arrives after four ticks, a tick is 0.4 s."""

    def __init__(self, tmp):
        self.ops_path, self.ground_path, self.craft, self.kits, self.kinds = tmp / "ops.db", tmp / "ground.db", {}, {}, []
        self.lock, self.seq, self.tick, self.keys, self.log = threading.Lock(), 0, 100, set(), []
        c = sqlite3.connect(self.ops_path); c.executescript(SCHEMA); c.close()
        self.ground = db.connect(self.ground_path); self.ground.close()
        outer = self

        class H(BaseHTTPRequestHandler):
            def do_GET(self):
                self.reply({"nodes": [{"id": n, "orbital_debris_t": 1.0, "collision_risk_pct": 1.0} for n in ("leo_return", "leo_freeflyer", "eml4_shipyard", "geo_ring")],
                            "spot_prices_by_hub": {"earth_uchinoura": {}}})

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                self.reply(outer.order(body))

            def reply(self, data):
                out = json.dumps(data).encode()
                self.send_response(200); self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)

            def log_message(self, *a): pass

        self.http = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.url = f"http://127.0.0.1:{self.http.server_port}"
        self.running = True
        threading.Thread(target=self.http.serve_forever, daemon=True).start()
        self.pulse()
        threading.Thread(target=self.clock, daemon=True).start()

    def put(self, kind, data):
        self.seq += 1
        if kind == "action_receipt":
            data = {**data, "tick": self.tick}
        c = sqlite3.connect(self.ops_path, timeout=10)
        c.execute("INSERT INTO packets VALUES(1,?,?,?,?,?)", (self.seq, self.tick, kind, json.dumps(data), time.time())); c.commit(); c.close()
        g = db.connect(self.ground_path)
        db.store_packet(g, 1, {"seq": self.seq, "tick": self.tick, "kind": kind, "data": data}); g.close()

    def pulse(self):
        self.put("telemetry_pulse", {"cash": 20e6, "home_weather": {"clearance": "clear"}, "assemblies": [dict(a) for a in self.craft.values()]})

    def clock(self):
        while self.running:
            time.sleep(0.4)
            with self.lock:
                self.tick += 1
                for a in self.craft.values():
                    if a["in_transit"] and self.tick >= a["eta"]:
                        a.update(in_transit=False, node_id=a.pop("to"))
                # A teammate's orders, on another machine, land on the same stream every tick.
                self.put("action_receipt", {"ok": True, "summary": f"robotic repair restored asm-9{self.tick} to 100%"})
                self.put("action_receipt", {"ok": False, "summary": f"target assembly 'asm-9{self.tick}' battery is already full"})
                self.pulse()

    def add(self, label, node):
        self.craft[label] = {"label": label, "assembly_id": f"asm-{len(self.log)}", "node_id": node, "in_transit": False,
                             "link_tier": "high_gain_pass", "fuel_t": 0.0, "health": 1.0}

    def order(self, body):
        with self.lock:
            assert body["idempotency_key"] not in self.keys
            self.keys.add(body["idempotency_key"])
            for a in body["actions"]:
                self.log.append((self.tick, a))
                k = a["kind"]
                ship = self.craft.get(a.get("assembly_id"), {}).get("assembly_id")
                text = {"build_assembly": ("packed payload kit " if a.get("packed") else "built ") + f"'{a.get('label')}' (x-1) at earth for $1",
                        "spot_trade": f"bought {a.get('delta_tonnes', 0):.2f}t {a.get('commodity')} at earth for $1", "refuel_assembly": f"refueled {ship} at x",
                        "bind_flight_software": f"bound Ascent GNC '{a.get('program_id')}' (gnc-1) to {ship}",
                        "bind_site_autonomy": f"bound Edge Site Autonomy '{a.get('program_id')}' (edge-1) to {ship} (0-lag)",
                        "set_policy": f"updated policy on {ship}", "deploy_kit": f"deployed kit kit-1 as '{a.get('label')}' (asm-1) at x",
                        "launch_transit": f"Lambert departure {ship}: x" if a.get("transfer_mode") else "ORBIT ACHIEVED (flt-1)",
                        "scrap_assembly": f"scrapped '{a.get('assembly_id')}' ({ship}) at x"}[k]
                if k == "build_assembly" and not a.get("packed"):
                    self.add(a["label"], a["node_id"])
                elif k == "launch_transit":
                    c = self.craft[a["assembly_id"]]
                    c.update(in_transit=True, to=a["destination_node"], eta=self.tick + 4)
                    self.kits.update({kit: a["assembly_id"] for kit in a["kits"]})
                elif k == "deploy_kit":
                    self.add(a["label"], self.craft[self.kits[a["kit_id"]]]["node_id"])
                elif k == "refuel_assembly":
                    self.craft[a["assembly_id"]]["fuel_t"] += a["lox_tonnes"] + a["lh2_tonnes"]
                elif k == "scrap_assembly":
                    del self.craft[a["assembly_id"]]
                self.put("action_receipt", {"ok": True, "summary": text})
            return {"ok": True, "queued": len(body["actions"])}


@pytest.fixture
def s(tmp_path, monkeypatch):
    server = Server(tmp_path)
    monkeypatch.setenv("ACT_LOCK", str(tmp_path / "lock"))
    monkeypatch.setenv("OPS_DB", str(server.ops_path))
    monkeypatch.setenv("SPACERACE_API_URL", server.url)
    monkeypatch.setenv("SPACERACE_API_TOKEN", "sr-test")
    monkeypatch.setenv("SPACERACE_COMPANY_ID", "co-36927")

    def open_db():
        c = sqlite3.connect(server.ground_path, timeout=10); c.row_factory = sqlite3.Row
        return c
    client = type("C", (), {"catalog": lambda self: {"nodes": [{"id": "leo_return", "orbital_debris_t": 1.0}]}})()
    monkeypatch.setattr(Flights, "check_launch_code", lambda self, script: None)
    server.flights = Flights(tmp_path, Desk(tmp_path, client, open_db, True), threading.Event())
    yield server
    server.running = False
    server.http.shutdown()


def fly(s, **trip):
    s.flights.start("c1", {"why": "x", **trip}, "heavy-30")
    for _ in range(900):
        if news := s.flights.news():
            assert news[0]["state"] == "finished", news[0]["result"]
            return
        time.sleep(0.1)
    raise AssertionError(s.flights.dir.joinpath("501.log").read_text())


def test_supply_flight(s):
    fly(s, mission="supply", node="leo_return", goods={"silicon": 20}, blueprints=["Compute-LEO-1"])
    assert list(s.craft) == ["compute-501a"] and s.craft["compute-501a"]["node_id"] == "leo_return"


def test_fuel_flight(s):
    fly(s, mission="fuel", lox_t=44, lh2_t=8)
    assert s.craft == {} and {"lox": 44.0, "lh2": 8.0} in [a.get("cargo") for _, a in s.log]


def test_carry_burns_on_the_exact_tick(s):
    depart = s.tick + 45
    fly(s, mission="carry", dest="eml4_shipyard", lox_t=80, lh2_t=14, blueprints=["Compute-High-1", "Compute-Fab-1"],
        windows=[{"depart_tick": depart, "tof_hours": 124}])
    burn = next(t for t, a in s.log if a.get("transfer_mode") == "lambert")
    assert burn in (depart - 1, depart)
    assert {k: v["node_id"] for k, v in s.craft.items()} == {"compute-501a": "eml4_shipyard", "compute-501f": "eml4_shipyard"}


def test_beam_flight(s):
    fly(s, mission="beam", count=2)
    assert {k: v["node_id"] for k, v in s.craft.items()} == {"beam-5010": "leo_return", "beam-5011": "leo_return"}


def test_geo_flight(s):
    fly(s, mission="geo")
    assert {k: v["node_id"] for k, v in s.craft.items()} == {f"beam-{n}": "geo_ring" for n in range(5010, 5016)}
    assert [a for _, a in s.log if a["kind"] == "set_policy"][0]["duty_cycle"] == 1.5
