"""Entrypoint: serves /status and holds the start gate. `python -m agents.main`

AGENT_MODE  paused (default)  no Claude calls, nothing sent to the game
            dry_run           Claude runs for real, but nothing is sent or written to GitHub
            advise            plan edits and ledger notes are written to GitHub; orders are not sent
            live              orders are sent too
The mission is agents/missions/cfo.md. A mission.md on the file share overrides it, and is re-read every cycle.
"""
from __future__ import annotations

import json
import logging
import os
import signal
import socket
import sqlite3
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from ground import db
from ground.client import Client
from ground.config import ROOT, _load_dotenv

from . import flights
from .agent import CFO, CFO_MODEL, MODES, SPECIALIST_MODEL, backoff, claude
from .guard import Guard
from .team import TeamRepo
from .workflows import Workflows

log = logging.getLogger("agent.main")
STATUS: dict = {"company": "Banjo Aeronautics", "cfo_model": CFO_MODEL, "specialist_model": SPECIALIST_MODEL, "state": "starting"}
LIVE_STATUS: dict = {}  # values worked out when someone asks
STREAM: dict = {}       # how to open the recorded stream, once there is one
LOCK_STALE_S = 60
MISSION = ROOT / "agents" / "missions" / "cfo.md"


def stream_status() -> dict:
    """The fields the Azure cookbook's /status check looks for. Unhealthy once the stream goes quiet."""
    out = {"healthy": STATUS.get("mode") == "paused", "stream_epoch": None, "last_seq": None, "last_tick": None, "stream_age_s": None}
    if "open" not in STREAM:
        return out
    try:
        conn = STREAM["open"]()
        try:
            row = conn.execute("SELECT stream_epoch, seq, tick, CAST(strftime('%s','now') - strftime('%s', received_at) AS INTEGER) "
                               "FROM packets ORDER BY stream_epoch DESC, seq DESC LIMIT 1").fetchone()
        finally:
            conn.close()
    except sqlite3.Error:
        return out
    if row:
        out.update(healthy=row[3] < 30, stream_epoch=row[0], last_seq=row[1], last_tick=row[2], stream_age_s=row[3])
    return out


class StatusHandler(BaseHTTPRequestHandler):
    # Public URL: health and counters only. Plans and reasoning stay in the logs.
    def do_GET(self):
        if self.path.rstrip("/") not in ("", "/status"):
            return self.send_error(404)
        body = json.dumps({**stream_status(), **STATUS, **{k: f() for k, f in LIVE_STATUS.items()}}, indent=2).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass


class Lock:
    """One agent at a time. A deploy briefly overlaps the old and new container."""

    def __init__(self, path: Path):
        self.path, self.me, self.held = path, f"{socket.gethostname()}-{os.getpid()}", False

    def acquire(self) -> None:
        while True:
            try:
                with open(self.path, "x") as f:
                    f.write(self.me)
                break
            except FileExistsError:
                try:
                    if time.time() - self.path.stat().st_mtime > LOCK_STALE_S:
                        self.path.unlink(missing_ok=True)
                        continue
                except FileNotFoundError:
                    continue
                STATUS["state"] = "waiting_for_previous_agent"
                time.sleep(5)
        self.held = True
        threading.Thread(target=self._beat, daemon=True).start()

    def _beat(self) -> None:
        while self.held:
            try:
                if self.path.read_text() != self.me:
                    raise FileNotFoundError
                os.utime(self.path)
            except FileNotFoundError:
                log.error("another agent took the lock; exiting")
                os._exit(1)
            except OSError:
                log.exception("lock heartbeat failed")
            time.sleep(10)

    def release(self) -> None:
        if self.held:
            self.held = False
            self.path.unlink(missing_ok=True)


def open_events(path: Path) -> sqlite3.Connection:
    """A read-only view of the ingestor's database. Opened here, used by one agent thread."""
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=30, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def read_mission(data: Path) -> tuple[str, str]:
    """The mission in the repo, unless an operator has put a temporary one on the file share."""
    for path, source in ((data / "mission.md", "override"), (MISSION, "repo")):
        if path.exists() and (text := path.read_text().strip()):
            return text, source
    return "", "none"


def ingest_forever() -> None:
    """Keep the team's stream ingestor running as a child; restart it if it dies."""
    while True:
        code = subprocess.run([sys.executable, "-m", "ground.ingestor"]).returncode
        log.error("ingestor exited (%s); restarting", code)
        time.sleep(1)


def run(mode: str, data: Path, lock: Lock) -> None:
    interval = float(os.environ.get("AGENT_INTERVAL_S", "10"))
    budget = float(os.environ.get("AGENT_MAX_USD", "500"))
    token = os.environ.get("CFO_GITHUB_TOKEN") or os.environ.get("GITHUB_TOKEN", "")
    while not token:  # never run blind to what teammates are doing
        STATUS["state"] = "needs_github_token"
        time.sleep(3600)
    lock.acquire()
    client = Client(source="agent")
    db.connect(client.cfg.db_path).close()  # create it before anyone else opens it
    threading.Thread(target=ingest_forever, daemon=True).start()
    repo = TeamRepo(token)
    agent = CFO(data, client, lambda: open_events(client.cfg.db_path), claude(),
                repo, live=mode == "live", publish=mode == "advise", budget_usd=budget)
    if mode != "dry_run":
        # The guard has its own thread, so stations stay repaired while Claude thinks, fails or runs out of budget.
        agent.guard = Guard(agent.desk, agent.wake, repo.log)
        LIVE_STATUS["guard"] = lambda: agent.guard.status
        threading.Thread(target=agent.guard.run, daemon=True).start()
        agent.workflows = Workflows(data / "workflows.jsonl", agent.open_db, client.rfps, agent.wake)
        LIVE_STATUS["active_workflows"] = lambda: len(agent.workflows.active())
        LIVE_STATUS["workflows"] = lambda: agent.workflows.counts()
        threading.Thread(target=agent.workflows.run, daemon=True).start()
    STREAM["open"] = agent.open_db
    LIVE_STATUS["flight"] = lambda: ", ".join(f"{f['n']} {f['mission']}" for f in agent.flights.flying()) or None
    if mode != "dry_run":  # it only reads, so run it in advise too: problems show before we depend on it
        LIVE_STATUS["flight_recorder_age_s"] = flights.recorder_age
        threading.Thread(target=flights.ops_recorder, daemon=True).start()
    STATUS["state"] = "waiting_for_first_events"
    while not stream_status()["healthy"]:
        time.sleep(1)
    if mode == "live":
        try:
            STATUS["order_check"] = agent.desk.check_orders()
        except Exception as e:
            log.exception("order check failed")
            STATUS["order_check"] = f"FAILED: {type(e).__name__}"
        log.info("order check: %s", STATUS["order_check"])
    failures = 0
    while True:
        STATUS.update(turns=agent.j.turns, specialists_working=len(agent.working()), orders_not_logged=len(agent.j.orders),
                      claude_usd=round(agent.spent(), 2), budget_usd=budget)
        mission, STATUS["mission_from"] = read_mission(data)
        if not mission:
            STATUS["state"] = "waiting_for_mission"
            time.sleep(5)
            continue
        if not agent.may_spend():
            STATUS["state"] = "budget_reached"
            time.sleep(30)
            continue
        try:
            STATUS["state"] = "working"
            done = agent.step(mission)
            failures = 0
            STATUS.update(last_error=None, last_step_at=int(time.time()))
            if done:
                STATUS["state"] = "sleeping"
                agent.wake.wait(interval)  # or sooner, when a specialist reports
                agent.wake.clear()
        except Exception as e:
            failures += 1
            wait = backoff(failures)
            log.exception("step failed; retrying the same step in %ss", wait)
            STATUS.update(state="retrying", last_error=type(e).__name__)
            time.sleep(wait)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    _load_dotenv()
    mode = os.environ.get("AGENT_MODE", "paused")
    if mode not in ("paused", *MODES):
        raise SystemExit(f"AGENT_MODE must be paused, dry_run, advise or live, not {mode!r}")
    data = Path(os.environ.get("AGENT_DATA_DIR", ROOT / "data" / "agent"))
    data.mkdir(parents=True, exist_ok=True)
    STATUS.update(mode=mode, credentials={
        "claude": bool(os.environ.get("ANTHROPIC_API_KEY")),
        "github": bool(os.environ.get("CFO_GITHUB_TOKEN") or os.environ.get("GITHUB_TOKEN")),
        "space_race": bool(os.environ.get("SPACERACE_API_TOKEN")),
        "banjoberg": bool(os.environ.get("LAKE_INTERNAL_KEY")),
        "durable": bool(os.environ.get("DURABLE_API_URL") and os.environ.get("DURABLE_API_TOKEN")),
    })
    port = int(os.environ.get("PORT", "8080"))
    threading.Thread(target=ThreadingHTTPServer(("0.0.0.0", port), StatusHandler).serve_forever, daemon=True).start()
    log.info("mode=%s status on port %d", mode, port)

    lock = Lock(data / "agent.lock")

    def stop(*_):
        lock.release()
        os._exit(0)  # safe at any point: the journal resumes mid-step

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    if mode == "paused":
        STATUS["state"] = "paused"
        while True:
            time.sleep(3600)
    run(mode, data, lock)


if __name__ == "__main__":
    main()
