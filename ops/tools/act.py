"""Send one action batch with an idempotency key and wait for its receipts in the recorder DB.
Usage: python tools/act.py KEY batch.json"""
import fcntl, json, os, re, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import httpx
from ground_segment.config import API, HEADERS
from ground_segment import store

def act(key, actions, wait_s=25):
    """Serialised across processes, because receipts do not say which batch they belong to."""
    if os.environ.get("BANJO_LIVE") != "1":
        raise SystemExit(f"Refusing to send {key!r}: this spends real match cash. Get a human's OK, then set BANJO_LIVE=1.")
    # Every process sending orders on one machine must share this file. Set ACT_LOCK if they run from different folders.
    with open(os.environ.get("ACT_LOCK") or Path(__file__).resolve().parent.parent / "data" / "act.lock", "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        return _act(key, actions, wait_s)

def send_now(key, actions):
    """For orders with a one-tick window: no lock, no waiting. The caller confirms the result from telemetry."""
    if os.environ.get("BANJO_LIVE") != "1": raise SystemExit(f"Refusing to send {key!r}: set BANJO_LIVE=1.")
    with httpx.Client(base_url=API, headers=HEADERS, timeout=5) as c:
        r = c.post("/v1/company/actions", json={"idempotency_key": key, "actions": actions})
    print(r.status_code, r.text[:300]); return r.status_code == 200

# Receipts don't say which order they belong to. Orders sent from another machine land on the same stream, so
# there set ACT_STRICT=1: each order is then paired with a receipt that names its own craft, label or cargo.
STRICT = os.environ.get("ACT_STRICT") == "1"

def wanted(a, names):
    """What a success receipt for this action says. names maps craft labels to their asm- ids."""
    k, label = a["kind"], a.get("assembly_id"); ship = names.get(label, label)
    if k == "build_assembly": return [("packed payload kit " if a.get("packed") else "built ") + f"'{a.get('label')}'"]
    if k == "spot_trade": return [("bought " if a["delta_tonnes"] > 0 else "sold ") + f"{abs(a['delta_tonnes']):.2f}t {a['commodity']} "]
    if k == "refuel_assembly": return [f"refueled {ship} "]
    if k in ("bind_flight_software", "bind_site_autonomy"): return [f"'{a['program_id']}'", f"to {ship}"]
    if k == "set_policy": return [f"policy on {ship}"]
    if k == "deploy_kit": return [f"as '{a.get('label')}'"]
    if k == "scrap_assembly": return ["scrapped ", f"{ship}" if ship != label else f"'{label}'"]
    if k == "launch_transit": return [f"departure {ship}:"] if a.get("transfer_mode") else ["ORBIT ACHIEVED"]   # names no craft; the scripts then wait for theirs to arrive
    return []

def pair(got, actions, names):
    """Returns (success receipts paired with our actions, failures that could be ours)."""
    left, paired, failed = list(actions), [], []
    mine = {x for a in actions for x in (a.get("assembly_id"), a.get("label"), a.get("kit_id"), names.get(a.get("assembly_id"))) if x}
    for t, d in got:
        text = str(d.get("summary", d))
        if d.get("ok", True):
            hit = next((a for a in left if all(re.search(re.escape(w) + r"(?!\d)", text) for w in wanted(a, names))), None)
            if hit is not None: left.remove(hit); paired.append((t, d))
        else:
            named = set(re.findall(r"asm-\d+", text)) | set(re.findall(r"(?:assembly|kit) '([^']+)'", text))
            if not named or named & mine: failed.append((t, d))
    return paired, failed

def labels(db):
    p = store.latest(db, "telemetry_pulse")
    return {a["label"]: a["assembly_id"] for a in p[0][1]["assemblies"]} if p else {}

REPAIRS = ("robotic repair", "transferred ", "battery is already full", "field-repaired")     # another agent's repair bot may be sending these at the same time

def ours(summary, actions):
    """Receipts don't name their batch, so ignore repair receipts unless this batch asked for repairs."""
    return any(a["kind"] in ("repair_assembly", "transfer_power") for a in actions) or not any(w in str(summary) for w in REPAIRS)

def _act(key, actions, wait_s):
    db = store.connect(); t0 = time.time()
    # Match on arrival time, not (epoch, seq): the server restarts and rolls back, which begins a new epoch
    # and replays old receipts. Identical receipts seen before this order are replays.
    Q = "SELECT tick, data FROM packets WHERE kind IN ('action_receipt','command_queued') AND recv {} ? ORDER BY recv, seq"
    old = {d for _, d in db.execute(Q.format("<="), (t0,))}
    names = labels(db)                                # kept from before sending, because a scrapped craft disappears
    with httpx.Client(base_url=API, headers=HEADERS, timeout=20) as c:
        r = c.post("/v1/company/actions", json={"idempotency_key": key, "actions": actions})
    print(r.status_code, r.text[:600])
    if r.status_code != 200 or r.json().get("deduplicated"): return []
    end, got, failed = time.time() + wait_s, [], []
    while time.time() < end and len(got) < len(actions):
        time.sleep(1)
        got = [(t, json.loads(d)) for t, d in db.execute(Q.format(">"), (t0,)) if d not in old and ours(json.loads(d).get("summary"), actions)]
        if STRICT:
            names.update(labels(db)); got, failed = pair(got, actions, names)
    if len(got) < len(actions): got += failed        # why it fell short; if all our orders went through, someone else's failures don't matter
    for t, d in got: print(t, "OK  " if d.get("ok", True) else "FAIL", d.get("summary", d), d.get("created_id") or "")
    if len(got) < len(actions): print(f"only {len(got)}/{len(actions)} receipts so far")
    return got

if __name__ == "__main__":
    act(sys.argv[1], json.loads(Path(sys.argv[2]).read_text()))
