"""Mission workflows: states move only on verified packets, survive restarts, and wake the CFO. $0."""
import threading

import pytest

from agents.workflows import Workflows

SHIP = "asm-9"


class Feed:
    def __init__(self, path, rfps=None):
        self.path, self.seq, self.epoch, self.rfps, self.wake = path / "w.jsonl", 0, 1, rfps, threading.Event()
        self.w = self.load()

    def load(self):
        return Workflows(self.path, lambda: None, self.rfps, self.wake)

    def put(self, tick, kind, **data):
        self.seq += 1
        pkt = {"epoch": self.epoch, "seq": self.seq, "tick": tick, "kind": kind, "data": data}
        self.w.handle(pkt)
        return pkt

    def receipt(self, tick, text, ok=True):
        return self.put(tick, "action_receipt", ok=ok, summary=text)

    def pulse(self, tick, *craft, clearance="clear"):
        self.put(tick, "telemetry_pulse", home_weather={"clearance": clearance}, assemblies=list(craft))

    def states(self, asm=SHIP):
        return [r["state"] for r in self.w.crafts[asm]["trace"]]

    def build(self, tick=1):
        self.receipt(tick, "built 'heavy-35' (asm-9) at earth_uchinoura for $289599")

    def fuel(self, tick=2):
        self.receipt(tick, "refueled asm-9 at earth_uchinoura: onboard now 869.98t total")


@pytest.fixture
def f(tmp_path):
    return Feed(tmp_path)


def ship(node="earth_uchinoura", transit=False):
    return {"assembly_id": SHIP, "label": "heavy-35", "node_id": node, "in_transit": transit}


def test_a_carrier_goes_through_every_state(f):
    f.build()
    f.fuel()
    f.pulse(3, ship(), clearance="scrub")
    f.put(4, "flight_playback", assembly_id=SHIP, assembly_label="heavy-35", phase="ascent", outcome="success", diagnostic="Orbit achieved")
    f.pulse(4, ship(transit=True))
    f.put(5, "event", message="asm-9 arrived at leo_return from earth_uchinoura (0.0t cargo, 3 kits)")
    f.receipt(6, "refueled asm-9 at leo_return: onboard now 115.88t total")
    f.pulse(7, ship("leo_return", transit=True))
    f.put(9, "event", message="asm-9 arrived at eml4_shipyard from leo_return (0.0t cargo, 3 kits)")
    f.receipt(10, "deployed kit kit-1 as 'compute-35a' (asm-20) at eml4_shipyard")
    f.receipt(10, "deployed kit kit-2 as 'compute-35f' (asm-21) at eml4_shipyard")
    f.receipt(11, "scrapped 'heavy-35' (asm-9) at eml4_shipyard -> +32.9t metals")
    assert f.states() == ["PLANNED", "FUELED", "AWAITING_WEATHER", "LAUNCHED", "IN_TRANSIT", "ARRIVED", "IN_TRANSIT", "ARRIVED", "DEPLOYED", "COMPLETE"]
    assert f.w.active() == [] and f.w.take_alarms() == []


def test_a_refused_order_changes_nothing(f):
    f.build()
    f.receipt(2, "refueled asm-9 at earth_uchinoura: onboard now", ok=False)
    f.receipt(2, "built 'heavy-36' (asm-10) at earth_uchinoura", ok=False)
    assert f.states() == ["PLANNED"] and list(f.w.crafts) == [SHIP]


def test_restart_resumes_and_replayed_packets_change_nothing(f):
    f.build()
    old = f.receipt(2, "refueled asm-9 at earth_uchinoura: onboard now 869.98t total")
    with open(f.path, "a") as out:
        out.write('{"id": "asm-9", "lab')  # the crash cut this line off
    f.w = f.load()
    f.w.handle(old)
    assert f.states() == ["PLANNED", "FUELED"]


def test_writing_after_a_cut_off_line_is_not_lost(f):
    f.build()
    with open(f.path, "a") as out:
        out.write('{"id": "asm-9", "lab')
    f.w = f.load()
    f.fuel()
    f.w = f.load()
    assert f.states() == ["PLANNED", "FUELED"]


def test_a_crash_wakes_the_cfo_with_the_trace(f):
    f.build()
    f.put(3, "flight_playback", assembly_id=SHIP, assembly_label="heavy-35", phase="ascent", outcome="script_error",
          diagnostic="line 12: KeyError: 'body_mu_m3_s2'", flight_time_s=0.0, peak_q_pa=0.0, peak_g_load=0.0)
    for t in range(4, 12):
        f.pulse(t)
    alarms = f.w.take_alarms()
    assert f.states()[-1] == "FAILED" and f.wake.is_set() and len(alarms) == 1 and "body_mu_m3_s2" in alarms[0]


def test_a_rocket_undone_by_a_server_restart_is_failed(f):
    f.build()
    f.fuel()
    f.epoch, f.seq = 2, 0
    for t in range(1, 5):
        f.pulse(t)
    alarms = f.w.take_alarms()
    assert f.states()[-1] == "FAILED" and "went back from tick 2" in alarms[0] and "disappeared" in alarms[1]


def test_a_scrapped_rocket_brought_back_by_a_restart_is_active_again(f):
    f.build()
    f.put(5, "event", message="asm-9 arrived at leo_return from earth_uchinoura")
    f.receipt(6, "scrapped 'heavy-35' (asm-9) at leo_return -> +33.5t metals")
    f.pulse(6, ship("leo_return"))  # same server run: a late pulse doesn't reopen it
    assert f.w.active() == []
    f.epoch, f.seq = 2, 0
    f.pulse(5, ship("leo_return")); f.pulse(6, ship("leo_return"))
    assert f.states()[-2:] == ["COMPLETE", "ARRIVED"] and "is back at leo_return" in f.w.take_alarms()[1]


def test_a_rocket_stuck_on_the_pad_is_reported_once(f):
    f.build()
    f.fuel()
    for t in range(3, 100):
        f.pulse(t, ship())
    assert len(f.w.take_alarms()) == 1


def test_only_new_contracts_wake_the_cfo(tmp_path):
    open_now = [{"id": "a", "payout": 1}]
    f = Feed(tmp_path, lambda: {"tick": 5, "rfps": list(open_now)})
    f.w.check_rfps()
    assert f.w.take_alarms() == []
    open_now.append({"id": "b", "payout": 285000.0, "bid_deadline_tick": 40, "deadline_tick": 90})
    f.w.check_rfps(); f.w.check_rfps()
    alarms = f.w.take_alarms()
    assert len(alarms) == 1 and "b, pays $285,000" in alarms[0]


def test_probe_tankers_are_tracked_too(f):
    f.receipt(1, "built 'heavy-40t' (asm-9) at earth_uchinoura for $289599")
    assert f.w.crafts[SHIP]["label"] == "heavy-40t"
