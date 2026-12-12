"""Send one action batch with an idempotency key and wait for its receipts in the recorder DB.
Usage: python tools/act.py KEY batch.json"""
import fcntl, json, os, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import httpx
from ground_segment.config import API, HEADERS
from ground_segment import store

def act(key, actions, wait_s=25):
    """Serialised across processes, because receipts do not say which batch they belong to."""
    if os.environ.get("BANJO_LIVE") != "1":
        raise SystemExit(f"Refusing to send {key!r}: this spends real match cash. Get a human's OK, then set BANJO_LIVE=1.")
    with open(Path(__file__).resolve().parent.parent / "data" / "act.lock", "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        return _act(key, actions, wait_s)

def _act(key, actions, wait_s):
    db = store.connect(); epoch, seq = store.get_cursor(db)
    with httpx.Client(base_url=API, headers=HEADERS, timeout=20) as c:
        r = c.post("/v1/company/actions", json={"idempotency_key": key, "actions": actions})
    print(r.status_code, r.text[:600])
    if r.status_code != 200 or r.json().get("deduplicated"): return []
    end, got = time.time() + wait_s, []
    while time.time() < end and len(got) < len(actions):
        time.sleep(1)
        got = [(t, d) for s, t, k, d in store.since(db, epoch, seq) if k in ("action_receipt", "command_queued")]
    for t, d in got: print(t, "OK  " if d.get("ok", True) else "FAIL", d.get("summary", d), d.get("created_id") or "")
    if len(got) < len(actions): print(f"only {len(got)}/{len(actions)} receipts so far")
    return got

if __name__ == "__main__":
    act(sys.argv[1], json.loads(Path(sys.argv[2]).read_text()))
