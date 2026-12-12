"""Deep-space probe: one fuel rocket to leo_return, then a carrier with one Scout-Probe-1 refuels there and burns onward.
Usage: python ops/tools/probe.py fly N dest START_TICK DEPART:TOF_H[,DEPART:TOF_H...] [descent_program]
Waits for START_TICK, flies the fuel rocket and the carrier, then tries each window in order. A refused burn prints the
server's reason (including how much fuel it wanted) and the next window is tried. The carrier is kept as a craft at the target."""
import sqlite3, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
from tools.act import act, send_now
from tools.mission import ok, pulse
from tools.clean_orbit import craft, up, supply, check
from ground_segment.config import DB_PATH
LOX, LH2 = 41.5, 10.5      # one fuel rocket; the carrier's own leftover is short of hydrogen, so send extra

def last_receipts(tick):
    with sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True) as d:
        return d.execute("select tick, json_extract(data,'$.ok'), json_extract(data,'$.summary') from packets where kind='action_receipt' and tick>=? order by recv desc limit 6", (tick,)).fetchall()

def there(label, node, secs):
    end = time.time() + secs
    while time.time() < end:
        a = craft(label)
        if a and a["node_id"] == node and not a["in_transit"]: return a
        time.sleep(1)
    raise SystemExit(f"timed out waiting for {label} at {node}")

def fly(n, dest, start, wins, descent=None):
    while pulse()[0] < start: time.sleep(1)
    check(2_000_000)
    ship, kit, probe, tank = f"heavy-{n}", f"deep-kit-{n}", f"deep-{n}", f"{n}t"
    supply(tank, LOX, LH2)
    ok(act(f"deep-{n}-kit", [{"kind": "build_assembly", "blueprint_id": "Scout-Probe-1", "node_id": "earth_uchinoura", "packed": True, "label": kit}], 30), 1, "probe")
    up(n, [kit], {})
    if descent: ok(act(f"deep-{n}-descent", [{"kind": "bind_flight_software", "assembly_id": ship, "phase": "powered_descent", "program_id": descent}], 20), 1, "descent")
    while pulse()[0] < wins[0][0] - 20: time.sleep(1)
    for i, k in enumerate((.88, .8, .72, .62)):      # stored hydrogen boils away, so ask for a little less each time
        r = act(f"deep-{n}-fuel-{i}", [{"kind": "refuel_assembly", "assembly_id": ship, "lox_tonnes": round(LOX * .96, 2), "lh2_tonnes": round(LH2 * k, 2)}], 15)
        if r and all(d.get("ok", True) for _, d in r): break
    print("fuel on board", (craft(ship) or {}).get("fuel_t"), flush=True)
    for depart, tof in wins:
        if pulse()[0] > depart - 1: print("missed", depart); continue
        while pulse()[0] < depart - 1: time.sleep(.1)
        send_now(f"deep-{n}-depart-{depart}", [{"kind": "launch_transit", "assembly_id": ship, "destination_node": dest, "tof_hours": float(tof), "transfer_mode": "lambert", "kits": [kit]}])
        end = time.time() + 9
        while time.time() < end and not (craft(ship) or {}).get("in_transit"): time.sleep(.3)
        print(*last_receipts(depart - 1), sep="\n", flush=True)
        if (craft(ship) or {}).get("in_transit"): break
    else: raise SystemExit("did not depart; carrier is waiting at leo_return")
    print("DEPARTED for", dest, "at tick", pulse()[0], flush=True)
    there(ship, dest, 2.6 * (wins[-1][1] / 8.64 + 60) + 600)
    print("ARRIVED at", dest, "tick", pulse()[0], flush=True)
    ok(act(f"deep-{n}-deploy", [{"kind": "deploy_kit", "kit_id": kit, "label": probe}], 180), 1, "deploy")
    there(probe, dest, 120)
    ok(act(f"deep-{n}-start", [{"kind": "bind_site_autonomy", "assembly_id": probe, "program_id": "ken_probe_v1"},
        {"kind": "set_policy", "assembly_id": probe, "enabled": True, "duty_cycle": 1.0, "priority": 1}], 180), 2, "start")
    print("PROBE RUNNING at", dest, "tick", pulse()[0], flush=True)

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] != "fly": raise SystemExit(__doc__)
    fly(a[1], a[2], int(a[3]), [(int(x), float(y)) for x, y in (w.split(":") for w in a[4].split(","))], a[5] if len(a) > 5 else None)
