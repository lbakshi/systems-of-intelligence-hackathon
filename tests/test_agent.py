"""The agent loop, with a fake Claude and a fake game server. Costs $0."""
import base64
import hashlib
import json
import sqlite3
import threading
import time
from types import SimpleNamespace as NS

import httpx
import pytest

from agents import tools
from agents.agent import CFO, CFO_MODEL, MAX_SPECIALISTS, SPECIALIST_MODEL, SPECIALIST_SYSTEM, clean, cost_usd
from agents.journal import Journal
from agents.team import TeamRepo
from ground import db
from ground.client import SpaceRaceError
from scripts.ledger import HEAD


class Block(NS):
    def to_dict(self):
        return dict(self.__dict__)


def text(t): return Block(type="text", text=t)
def use(id, name, **input): return Block(type="tool_use", id=id, name=name, input=input)
def act(id): return use(id, "act", reason="r", actions=[{"kind": "spot_trade", "commodity": "lox", "delta_tonnes": 1}])
def hire(id, title="Scout"): return use(id, "delegate", title=title, brief="find out")


class Claude:
    """Replies to the CFO in order. Specialists get `team` replies (default: report at once)."""

    def __init__(self, *replies, team=(), hold=None):
        self.replies, self.team, self.hold, self.requests = list(replies), list(team), hold, []
        self.beta = NS(messages=NS(stream=self._stream))

    def _stream(self, **kw):
        specialist = kw["system"] == SPECIALIST_SYSTEM
        assert kw["model"] == (SPECIALIST_MODEL if specialist else CFO_MODEL)
        if specialist:
            if self.hold:
                self.hold.wait(5)
            stop, blocks = self.team.pop(0) if self.team else ("end_turn", [text("buy LOX")])
        else:
            self.requests.append(json.loads(json.dumps(kw)))
            stop, blocks = self.replies.pop(0)
        msg = NS(content=blocks, stop_reason=stop, model="m", usage=NS(input_tokens=1000, output_tokens=100, iterations=None))
        ctx = NS(get_final_message=lambda: msg)
        return type("S", (), {"__enter__": lambda s: ctx, "__exit__": lambda s, *a: False})()


TURN = (1000 * 8 + 100 * 40) / 1e6
SPECIALIST_TURN = (1000 * 2 + 100 * 10) / 1e6


class World:
    def __init__(self, path, fail=0):
        self.keys, self.fail, self.path = [], fail, path / "ground.db"
        self.db = db.connect(self.path)
        db.store_packet(self.db, 0, {"seq": -1, "tick": 9, "kind": "telemetry_pulse", "data": {"cash": 20e6, "assemblies": []}})
        self.emit(0, 1)
        self.github = GitHub()

    def catalog(self):
        return {"spot_prices_by_hub": {"earth_uchinoura": {"lox": 100.0}}, "nodes": []}

    def open(self):
        c = sqlite3.connect(self.path, check_same_thread=False)
        c.row_factory = sqlite3.Row
        return c

    def emit(self, epoch, seq):
        db.store_packet(self.db, epoch, {"seq": seq, "tick": 9, "kind": "event", "data": {"message": f"hi {seq}"}})

    def actions(self, actions, idempotency_key):
        self.keys.append(idempotency_key)
        if self.fail:
            self.fail -= 1
            raise httpx.ReadTimeout("lost reply")
        return {"ok": True, "queued": len(actions), "deduplicated": True}  # so the desk does not wait for receipts


@pytest.fixture
def w(tmp_path, monkeypatch):
    monkeypatch.setenv("ACT_LOCK", str(tmp_path / "lock"))
    return World(tmp_path)


class GitHub:
    """GitHub's contents API, in memory. `race` simulates a teammate committing just before our write."""

    def __init__(self):
        self.files = {"GAME_PLAN.md": "# Plan\nGrow compute.\n",
                      "ledger/ken-claude.md": HEAD.format("ken-claude") + "| 11:00 | 1 | old row | $0 | ok | x |\n"}
        self.race, self.writes, self.drop_reply = None, 0, False

    def repo(self):
        return TeamRepo("t", httpx.Client(transport=httpx.MockTransport(self.handle)))

    def add(self, who, text):
        self.files[f"ledger/{who}.md"] += f"| 11:01 | 2 | {text} | $0 | ok | x |\n"

    def handle(self, req):
        path = req.url.path.split("/contents/")[1]
        sha = lambda p: hashlib.sha1(self.files[p].encode()).hexdigest()
        if req.method == "GET":
            if path == "ledger":
                return httpx.Response(200, json=[{"name": p[7:], "path": p} for p in self.files if p.startswith("ledger/")])
            if path not in self.files:
                return httpx.Response(404)
            return httpx.Response(200, json={"content": base64.b64encode(self.files[path].encode()).decode(), "sha": sha(path)})
        if self.race:
            self.race, race = None, self.race
            race()
        body = json.loads(req.content)
        if body.get("sha") != (sha(path) if path in self.files else None):
            return httpx.Response(409)
        self.files[path] = base64.b64decode(body["content"]).decode()
        self.writes += 1
        if self.drop_reply:
            self.drop_reply = False
            raise httpx.ReadTimeout("lost reply")
        return httpx.Response(200, json={})


def make(w, claude, live=True, publish=False):
    return CFO(w.path.parent, w, w.open, claude, w.github.repo(), live=live, publish=publish)


def cycle(agent, mission="win"):
    for _ in range(20):
        if agent.step(mission):
            return
    raise AssertionError("cycle never finished")


def wait_for(cond):
    for _ in range(200):
        if cond():
            return
        time.sleep(0.02)
    raise AssertionError("timed out")


def journal(w): return w.path.parent / "journal-live.jsonl"


def test_cycle_acts_then_finishes(w):
    a = make(w, Claude(("tool_use", [act("t1")]), ("end_turn", [text("done")])))
    cycle(a)
    assert w.keys == ["banjo-agent-t1"]
    assert [m["role"] for m in a.j.messages] == ["user", "system", "assistant", "user", "assistant"]
    assert a.spent() == pytest.approx(2 * TURN)


def test_dry_run_never_sends(w):
    cycle(make(w, Claude(("tool_use", [act("t1")]), ("end_turn", [text("ok")])), live=False))
    assert w.keys == []


def test_crash_during_action_resumes_with_same_key(w):
    w.fail = 1
    a = make(w, Claude(("tool_use", [act("t1")])))
    a.step("win"); a.step("win")
    with pytest.raises(httpx.ReadTimeout):
        a.step("win")
    cycle(make(w, Claude(("end_turn", [text("ok")]))))  # new process, same journal
    assert w.keys == ["banjo-agent-t1", "banjo-agent-t1"]  # server dedupes the second


def test_restart_rebuilds_identical_history_and_drops_torn_line(w):
    a = make(w, Claude(("end_turn", [text("one")])))
    cycle(a)
    with open(journal(w), "a") as f:
        f.write('{"messages": [{"ro')
    b = make(w, Claude(("end_turn", [text("two")])))
    assert (b.j.messages, b.j.cursor, b.j.cost_usd) == (a.j.messages, a.j.cursor, a.j.cost_usd)
    cycle(b)
    assert "0 new event(s)" in b.j.messages[-2]["content"]
    make(w, Claude())  # journal still parses


def test_history_is_append_only(w):
    c = Claude(("tool_use", [act("t1")]), ("end_turn", [text("a")]), ("end_turn", [text("b")]), ("end_turn", [text("c")]))
    a = make(w, c)
    cycle(a); cycle(a); cycle(a, "new mission")
    for prev, cur in zip(c.requests, c.requests[1:]):
        assert cur["messages"][:len(prev["messages"])] == prev["messages"]
        assert (cur["system"], cur["tools"]) == (prev["system"], prev["tools"])
    missions = [m["content"] for m in a.j.messages if m["role"] == "system"]
    assert len(missions) == 2 and "new mission" in missions[1]


def test_mission_resent_after_compaction(w):
    a = make(w, Claude(("end_turn", [Block(type="compaction", content="s"), text("a")]), ("end_turn", [text("b")])))
    cycle(a); cycle(a)
    assert sum(m["role"] == "system" for m in a.j.messages) == 2


def test_code_change_drops_old_thinking(w):
    cycle(make(w, Claude(("end_turn", [Block(type="thinking", thinking="", signature="s"), text("a")]))))
    assert [b["type"] for b in Journal(journal(w), "v2").messages[-1]["content"]] == ["text"]


def test_cut_off_tool_call_is_not_run(w):
    cycle(make(w, Claude(("max_tokens", [act("t1")]), ("end_turn", [text("ok")]))))
    assert w.keys == []


def test_stream_epoch_reset(w):
    a = make(w, Claude(("end_turn", [text("a")]), ("end_turn", [text("b")])))
    cycle(a)
    db.set_cursor(w.db, 1, 0)
    w.emit(1, 1)
    cycle(a)
    assert a.j.cursor == [1, 1] and "restarted" in a.j.messages[-2]["content"]


def test_lost_events_are_flagged_and_lookup_works(w):
    a = make(w, Claude(("end_turn", [text("a")]), ("tool_use", [use("e", "events", seq=5)]), ("end_turn", [text("b")])))
    cycle(a)
    w.emit(0, 5)
    cycle(a)
    assert "Events 2 to 4 were lost" in a.j.messages[-4]["content"]
    assert "hi 5" in a.j.messages[-2]["content"][0]["content"]


def test_rejected_action_is_reported_to_claude(w):
    w.actions = lambda *a, **k: (_ for _ in ()).throw(SpaceRaceError(422, "bad kind"))
    a = make(w, Claude(("tool_use", [act("t1")]), ("end_turn", [text("ok")])))
    cycle(a)
    assert a.j.messages[-2]["content"][0]["is_error"]


def test_paid_snapshot_is_not_reachable():
    out, bad = tools.run(None, None, "read", {"path": "/v1/company/telemetry"}, call_id="x")
    assert bad and "Unknown path" in out


# -- specialists ---------------------------------------------------------
def test_specialist_reports_back_once_and_is_billed(w):
    a = make(w, Claude(("tool_use", [hire("s1")]), ("end_turn", [text("hired")]), ("end_turn", [text("b")]), ("end_turn", [text("c")])))
    cycle(a)
    assert a.wake.wait(5)
    cycle(a)
    assert "Report from Scout:\nbuy LOX" in a.j.messages[-2]["content"]
    cycle(a)
    assert "Report" not in a.j.messages[-2]["content"]
    assert a.spent() == pytest.approx(4 * TURN + SPECIALIST_TURN)
    assert make(w, Claude()).spent() == pytest.approx(4 * TURN + SPECIALIST_TURN)


def test_cfo_keeps_working_while_specialist_runs(w):
    hold = threading.Event()
    a = make(w, Claude(("tool_use", [hire("s1"), act("t1")]), ("end_turn", [text("a")]), ("end_turn", [text("b")]), hold=hold))
    cycle(a); cycle(a)
    assert w.keys and "Still working: Scout" in a.j.messages[-2]["content"]
    hold.set()


def test_interrupted_specialist_resumes_after_restart(w):
    stuck = Claude(("tool_use", [hire("s1")]), ("end_turn", [text("a")]), hold=threading.Event())
    a = make(w, stuck)
    cycle(a)
    b = make(w, Claude(("end_turn", [text("b")])))  # new process: picks s1 up from its journal
    assert list(b.team) == ["s1"] and b.wake.wait(5)
    cycle(b)
    assert "Report from Scout" in b.j.messages[-2]["content"]


def test_specialist_cannot_act(w):
    a = make(w, Claude(("tool_use", [hire("s1")]), ("end_turn", [text("a")]),
                       team=[("tool_use", [act("sneaky")]), ("end_turn", [text("r")])]))
    cycle(a)
    assert a.wake.wait(5) and w.keys == []


def test_specialist_limit(w):
    hold = threading.Event()
    a = make(w, Claude(("tool_use", [hire(f"s{i}") for i in range(MAX_SPECIALISTS + 1)]), ("end_turn", [text("a")]), hold=hold))
    cycle(a)
    assert [r["is_error"] for r in a.j.messages[-2]["content"]] == [False] * MAX_SPECIALISTS + [True]
    hold.set()


def test_clean_after_fallback_and_cost_iterations():
    got = clean([{"type": "tool_use"}, {"type": "fallback"}, {"type": "text", "text": "x"}], keep_tools=True)
    assert [b["type"] for b in got] == ["fallback", "text"]
    step = NS(input_tokens=1_000_000)
    assert cost_usd(NS(input_tokens=1, iterations=[step, step]), CFO_MODEL) == 16.0


def test_one_cap_covers_rehearsals_and_stops_early(w):
    cycle(make(w, Claude(("tool_use", [hire("s1")]), ("end_turn", [text("a")])), live=False))
    wait_for(lambda: "cost_usd" in (w.path.parent / "team-dry_run" / "s1.jsonl").read_text())
    live = make(w, Claude())
    assert live.spent() == pytest.approx(2 * TURN + SPECIALIST_TURN)
    assert live.may_spend()
    live.j.cost_usd = 490
    assert not live.may_spend()


# -- shared plan and ledger ----------------------------------------------
def log(id, *orders, result="ok"):
    return use(id, "log", order_ids=list(orders), tick=9, action="Bought LOX", cost=5, result=result, why="fuel")


def test_updates_carry_plan_and_only_new_ledger_rows(w):
    a = make(w, Claude(*[("end_turn", [text("x")])] * 4))
    cycle(a)
    first = a.j.messages[0]["content"]
    assert "Grow compute." in first and "old row" in first
    cycle(a)
    assert "Grow compute." not in a.j.messages[-2]["content"] and "old row" not in a.j.messages[-2]["content"]
    w.github.add("ken-claude", "Launched heavy-9")
    w.github.files["GAME_PLAN.md"] += "Stop compute.\n"
    cycle(a)
    third = a.j.messages[-2]["content"]
    assert "Launched heavy-9" in third and "old row" not in third and "Stop compute." in third


def test_plan_and_ledger_resent_after_compaction(w):
    a = make(w, Claude(("end_turn", [Block(type="compaction", content="s"), text("a")]), ("end_turn", [text("b")])))
    cycle(a); cycle(a)
    assert "Grow compute." in a.j.messages[-3]["content"] and "old row" in a.j.messages[-3]["content"]


def test_order_is_held_once_when_a_teammate_just_acted(w):
    a = make(w, Claude(("tool_use", [act("t1")]), ("tool_use", [act("t2")]), ("end_turn", [text("ok")])))
    a.step("win"); a.step("win")  # Claude has decided to send t1...
    w.github.add("ken-claude", "Already bought it")
    cycle(a)
    held = a.j.messages[3]["content"][0]
    assert held["is_error"] and "Already bought it" in held["content"]
    assert w.keys == ["banjo-agent-t2"]


def test_retried_order_is_not_held(w):
    w.fail = 1
    a = make(w, Claude(("tool_use", [act("t1")])))
    a.step("win"); a.step("win")
    with pytest.raises(httpx.ReadTimeout):
        a.step("win")  # may have landed
    w.github.add("ken-claude", "News")
    cycle(make(w, Claude(("end_turn", [text("ok")]))))
    assert w.keys == ["banjo-agent-t1"] * 2


def test_reminded_until_logged(w):
    a = make(w, Claude(("tool_use", [act("t1")]), ("end_turn", [text("a")]),
                       ("tool_use", [log("l1", "t1")]), ("end_turn", [text("b")]), ("end_turn", [text("c")])))
    cycle(a); cycle(a)
    assert "not logged yet: t1" in a.j.messages[-4]["content"]
    row = w.github.files["ledger/ken-cfo.md"].splitlines()[-1]
    assert "Bought LOX" in row and "$5" in row
    cycle(a)
    assert "not logged" not in a.j.messages[-2]["content"]


def test_log_survives_lost_reply_without_duplicate(w):
    w.github.drop_reply = True
    a = make(w, Claude(("tool_use", [log("l1")]), ("end_turn", [text("a")])))
    a.step("win"); a.step("win")
    with pytest.raises(httpx.ReadTimeout):
        a.step("win")
    cycle(a)
    assert w.github.files["ledger/ken-cfo.md"].count("Bought LOX") == 1


def test_plan_edit_keeps_a_teammates_simultaneous_edit(w):
    def teammate():
        w.github.files["GAME_PLAN.md"] += "Teammate line.\n"
    w.github.race = teammate
    w.github.repo().edit_plan("Grow compute.", "Hold compute.", "price fell")
    assert w.github.files["GAME_PLAN.md"] == "# Plan\nHold compute.\nTeammate line.\n"


def test_secrets_and_bad_edits_are_refused(w):
    a = make(w, Claude(("tool_use", [log("l1", result="key sk-ant-abc"), use("p", "edit_plan", old_text="nope", new_text="y", why="z")]),
                       ("end_turn", [text("a")])))
    cycle(a)
    assert [r["is_error"] for r in a.j.messages[-2]["content"]] == [True, True] and w.github.writes == 0


def test_dry_run_writes_nothing_to_github(w):
    a = make(w, Claude(("tool_use", [log("l1"), use("p", "edit_plan", old_text="Grow compute.", new_text="y", why="z")]),
                       ("end_turn", [text("a")])), live=False)
    cycle(a)
    assert w.github.writes == 0


def test_specialists_are_given_the_game_plan(w):
    a = make(w, Claude(("tool_use", [hire("s1")]), ("end_turn", [text("a")])))
    cycle(a)
    brief = a.team["s1"].j.messages[0]["content"]
    assert brief.startswith("find out") and "Grow compute." in brief


def test_advise_writes_the_plan_but_never_orders(w):
    edit = use("p", "edit_plan", old_text="Grow compute.", new_text="Scout the Moon.", why="z")
    a = make(w, Claude(("tool_use", [act("t1"), log("l1"), edit]), ("end_turn", [text("a")])), live=False, publish=True)
    cycle(a)
    assert w.keys == [] and "Scout the Moon." in w.github.files["GAME_PLAN.md"]
    row = w.github.files["ledger/ken-cfo.md"].splitlines()[-1]
    assert "ADVICE ONLY, no order sent: Bought LOX" in row and "| $0 |" in row


def test_one_budget_covers_every_mode(w):
    cycle(make(w, Claude(("end_turn", [text("a")])), live=False))
    cycle(make(w, Claude(("end_turn", [text("a")])), live=False, publish=True))
    assert make(w, Claude()).spent() == pytest.approx(2 * TURN)


def test_every_bundled_file_the_agents_can_read_exists():
    assert all((tools.ROOT / p).is_file() for p in tools.READS if not p.startswith("/"))


def test_banjoberg_failures_never_stop_the_loop(monkeypatch):
    ask = lambda: tools.run(None, None, "query", {"sql": "SELECT 1", "db": "private"}, call_id="q")
    monkeypatch.delenv("LAKE_INTERNAL_KEY", raising=False)
    assert ask()[1]  # not configured
    monkeypatch.setenv("LAKE_PUBLIC_URL", "https://lake.test")
    monkeypatch.setenv("LAKE_INTERNAL_KEY", "k")
    sent = {}

    def post(url, headers, json, timeout):
        sent.update(url=url, headers=headers, json=json)
        return httpx.Response(200, json={"columns": ["a"], "rows": [[1]]})
    monkeypatch.setattr(tools.httpx, "post", post)
    assert ask() == ('{"columns": ["a"], "rows": [[1]]}', False)
    assert sent["json"] == {"sql": "SELECT 1", "db": "private"} and sent["headers"] == {"X-API-Key": "k"}

    def down(*a, **k):
        raise httpx.ConnectError("down")
    monkeypatch.setattr(tools.httpx, "post", down)
    assert ask()[1]


def test_alarm_interrupts_a_turn_already_under_way(w):
    a = make(w, Claude(("tool_use", [use("r1", "read", path="/docs/physics")]), ("end_turn", [text("a")])))
    queue = []
    a.guard = type("G", (), {"take_alarms": lambda s: [queue.pop()] if queue else []})()
    a.step("win"); a.step("win")
    queue.append("Tick 9: battery low")
    cycle(a)
    result = a.j.messages[-2]["content"][-1]["content"]
    assert result.endswith("ALARM FROM OUR GUARD:\nTick 9: battery low")


def test_cfo_orders_a_flight_and_hears_back(w, monkeypatch):
    monkeypatch.setattr("agents.flights.recorder_age", lambda: 1)
    monkeypatch.setattr("agents.flights.Flights.check_launch_code", lambda self, script: None)
    w.catalog = lambda: {"spot_prices_by_hub": {}, "nodes": [{"id": "leo_return", "orbital_debris_t": 1}]}
    w.github.files["ledger/ken-claude.md"] += "| 1 | 1 | heavy-41 reserved | $0 | ok | x |\n"
    fly = use("f1", "fly", mission="fuel", why="refuel", lox_t=40, lh2_t=7)
    a = make(w, Claude(("tool_use", [fly]), ("end_turn", [text("a")]), ("end_turn", [text("b")])))
    import sys
    a.flights.command = lambda f: [sys.executable, "-c", "print('landed fine')"]
    cycle(a)
    assert "STARTED: fuel flight. Flight 501" in w.github.files["ledger/ken-cfo.md"]
    assert a.j.orders == {"f1": "refuel"} and "heavy-501" in a.j.messages[-2]["content"][0]["content"]
    wait_for(a.flights.news)
    cycle(a)
    seen = a.j.messages[-2]["content"]
    assert "Flight 501 (fuel) finished" in seen and "landed fine" in seen and a.flights.news() == []


def test_going_live_starts_from_the_advisory_notes_once(w):
    cycle(make(w, Claude(("end_turn", [text("Protect leo_return first.")])), live=False, publish=True))
    a = make(w, Claude(("end_turn", [text("ok")]), ("end_turn", [text("ok")])))
    cycle(a)
    assert "Protect leo_return first." in a.j.messages[0]["content"]
    cycle(a)
    updates = [m["content"] for m in a.j.messages if m["role"] == "user"]
    assert len(updates) == 2 and "Protect leo_return first." not in updates[1]
    assert make(w, Claude()).handover == ""


def test_a_stale_cycle_gets_the_newest_plan_and_mission(w):
    a = make(w, Claude(("tool_use", [use("r1", "read", path="/docs/physics")]), ("end_turn", [text("ok")])))
    a.step("old mission"); a.step("old mission"); a.step("old mission")  # update, think, read: cut short here
    w.github.files["GAME_PLAN.md"] = "HOLD: no launches"
    again = make(w, Claude(("end_turn", [text("ok")])))
    again.j.updated_at -= 3600
    cycle(again, "new mission")
    late = [m["content"] for m in again.j.messages[3:]]
    assert any("HOLD: no launches" in str(c) for c in late) and any("new mission" in str(c) for c in late)


def test_a_changed_plan_holds_an_order_once(w):
    a = make(w, Claude(("tool_use", [act("t1")]), ("tool_use", [act("t2")]), ("end_turn", [text("ok")])))
    a.step("win"); a.step("win")
    w.github.files["GAME_PLAN.md"] = "HOLD: no launches"
    cycle(a)
    held = next(b for m in a.j.messages for b in (m["content"] if isinstance(m["content"], list) else []) if b.get("tool_use_id") == "t1")
    assert "ORDER HELD" in held["content"] and "HOLD: no launches" in held["content"] and w.keys == ["banjo-agent-t2"]


def test_long_rows_are_cut_unless_they_address_the_cfo(w):
    a = make(w, Claude())
    a.repo.ledgers = lambda: {"ceo": ["| ORDER for banjo-cfo " + "x" * 2000 + " END |", "| other " + "y" * 2000 + " END |"]}
    text = a._news()[0][0]
    assert text.count("END |") == 1 and "x" * 2000 in text and "[cut]" in text
