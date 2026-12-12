"""Polls free Space Race endpoints and keeps a rolling per-tick history.

Free calls only: /v1/health, /v1/company/stream, /v1/leaderboard (every 3 s),
/v1/market/macro (15 s), /v1/catalog (60 s, for live debris). Never touches
/v1/company/telemetry or /state, which are metered (DSN fees).
"""
from __future__ import annotations

import json
import threading
import time
from collections import deque
from pathlib import Path

from ground.client import Client
from ground.config import ROOT

HISTORY_FILE = ROOT / "data" / "dashboard_history.jsonl"
MAX_HISTORY = 3000


class Collector:
    def __init__(self, client: Client | None = None, interval: float = 3.0, history_file: Path = HISTORY_FILE):
        self.client = client or Client(source="dashboard")
        self.interval = interval
        self.history_file = history_file
        self.lock = threading.Lock()
        self.state: dict = {"history": [], "events": [], "errors": []}
        self._history: deque = deque(maxlen=MAX_HISTORY)
        self._events: deque = deque(maxlen=80)
        self._cursor = 0
        self._epoch = None
        self._last = {"macro": 0.0, "catalog": 0.0}
        self._load_history()

    # ------------------------------------------------------------ persistence
    def _load_history(self) -> None:
        if not self.history_file.exists():
            return
        for line in self.history_file.read_text().splitlines()[-MAX_HISTORY:]:
            try:
                self._history.append(json.loads(line))
            except json.JSONDecodeError:
                continue

    def _append_sample(self, sample: dict) -> None:
        if self._history and self._history[-1]["tick"] >= sample["tick"]:
            self._history[-1] = sample if self._history[-1]["tick"] == sample["tick"] else self._history[-1]
            return
        self._history.append(sample)
        self.history_file.parent.mkdir(parents=True, exist_ok=True)
        with self.history_file.open("a") as f:
            f.write(json.dumps(sample) + "\n")

    # ------------------------------------------------------------ polling
    def _poll_stream(self) -> dict | None:
        pulse = None
        for _ in range(5):
            s = self.client.stream(after_seq=self._cursor, limit=1000)
            if self._epoch is not None and s.get("stream_epoch") != self._epoch:
                self._cursor = 0
            self._epoch = s.get("stream_epoch")
            for p in s.get("packets") or []:
                self._cursor = max(self._cursor, p.get("seq", 0))
                if p.get("kind") == "telemetry_pulse":
                    pulse = p.get("data") or pulse
                elif p.get("kind") != "hello":
                    d = p.get("data") or {}
                    text = d.get("message") or d.get("summary") or json.dumps(d)[:200]
                    self._events.append({"tick": p.get("tick"), "kind": p.get("kind"),
                                         "ok": d.get("ok"), "text": text})
            if not s.get("has_more"):
                break
        return pulse

    def poll_once(self) -> None:
        errors = []
        now = time.time()
        upd: dict = {}
        try:
            h = self.client.health()
            upd["tick"], upd["tick_s"] = h.get("tick"), (h.get("tick_ms") or 2500) / 1000.0
        except Exception as e:  # noqa: BLE001 - keep the loop alive
            errors.append(f"health: {e}")
        try:
            pulse = self._poll_stream()
            if pulse:
                upd["pulse"] = pulse
        except Exception as e:  # noqa: BLE001
            errors.append(f"stream: {e}")
        try:
            lb = self.client.leaderboard()
            rows = lb.get("leaderboard") or []
            me_id = self.state.get("company_id")
            if me_id is None:
                me_id = self.client.whoami().get("company_id")
                upd["company_id"] = me_id
            board = []
            for r in rows:
                sc = r.get("score") or {}
                board.append({"rank": r.get("rank"), "name": sc.get("name"), "id": sc.get("company_id"),
                              "nev": sc.get("net_economic_value") or 0.0,
                              "orbit": sc.get("earth_orbit_achieved"),
                              "rev": (sc.get("orbital_compute_revenue_usd") or 0) + (sc.get("beamed_power_revenue_usd") or 0)})
                if sc.get("company_id") == me_id:
                    upd["company"], upd["rank"] = sc, r.get("rank")
            upd["board"], upd["n_companies"] = board, len(board)
        except Exception as e:  # noqa: BLE001
            errors.append(f"leaderboard: {e}")
        if now - self._last["macro"] > 15:
            try:
                m = self.client.macro()
                upd["macro"] = (m.get("macro_economy") or {}) or {"sectors": m.get("sectors") or {}}
                self._last["macro"] = now
            except Exception as e:  # noqa: BLE001
                errors.append(f"macro: {e}")
        if now - self._last["catalog"] > 60:
            try:
                c = self.client.catalog()
                upd["nodes"] = {n["id"]: {"debris_t": n.get("orbital_debris_t"), "risk_pct": n.get("collision_risk_pct")}
                                for n in c.get("nodes") or [] if n.get("orbital_debris_t") is not None}
                self._last["catalog"] = now
            except Exception as e:  # noqa: BLE001
                errors.append(f"catalog: {e}")

        with self.lock:
            self.state.update(upd)
            self.state["events"] = list(self._events)
            self.state["errors"] = errors
            self.state["updated_at"] = now
            me, pulse = self.state.get("company") or {}, self.state.get("pulse") or {}
            tick = self.state.get("tick") or pulse.get("tick")
            if tick and me:
                self._append_sample({
                    "tick": tick, "t": now,
                    "nev": me.get("net_economic_value"), "cash": me.get("cash"),
                    "rev_compute": me.get("orbital_compute_revenue_usd") or pulse.get("orbital_compute_revenue_usd"),
                    "rev_beamed": me.get("beamed_power_revenue_usd") or pulse.get("beamed_power_revenue_usd"),
                    "dsn": me.get("dsn_downlink_cost"), "rank": self.state.get("rank"),
                    "assemblies": {a.get("label") or a.get("assembly_id"):
                                   {"health": a.get("health"), "temp": a.get("bus_temp_k"), "node": a.get("node_id")}
                                   for a in pulse.get("assemblies") or []},
                })
            self.state["history"] = list(self._history)

    def snapshot(self) -> dict:
        with self.lock:
            return dict(self.state)

    def run_forever(self) -> None:
        while True:
            t0 = time.time()
            self.poll_once()
            time.sleep(max(0.2, self.interval - (time.time() - t0)))

    def start(self) -> threading.Thread:
        t = threading.Thread(target=self.run_forever, daemon=True, name="collector")
        t.start()
        return t
