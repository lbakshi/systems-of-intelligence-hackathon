"""Keeps stations alive: orders repairs from local parts, rebinds lost programs, logs to the team ledger."""
import logging, os, subprocess, sys, time
from .config import REPO, ROOT
from . import store
sys.path.insert(0, str(ROOT))
from tools.act import act
log = logging.getLogger("watcher")
REPAIR_BELOW, COOLDOWN = 0.90, 12

def ledger(tick, action, result, why, cost=0):
    r = subprocess.run([sys.executable, str(REPO / "scripts/ledger.py"), "--agent", os.environ["LEDGER_AGENT"], "--tick", str(tick),
        "--action", action, "--cost", str(cost), "--result", result, "--why", why], capture_output=True, text=True)
    log.info("ledger: %s", (r.stdout or r.stderr).strip()[:200])

def main():
    db, last, seen, seen_alive = store.connect(), {}, 0, {}
    while True:
        rows = store.latest(db, "telemetry_pulse")
        if rows and rows[0][0] != seen:
            seen, p = rows[0]
            st = [a for a in p["assemblies"] if a["label"].startswith("compute-")]
            if seen % 10 == 0:
                log.info("t=%s cash=%.0f rev=%.0f %s", seen, p["cash"], p["orbital_compute_revenue_usd"],
                         [(a["label"], a.get("health", a.get("health_bucket")), a.get("power_ratio"), a.get("bus_temp_k")) for a in st])
            # Orbital repair needs a fabricator or shipyard at the same node; compute-6 and compute-8f carry one.
            robots = {a["node_id"] for a in p["assemblies"] if a["label"] in ("compute-6", "compute-8f") and (a.get("health") or 0) > 0.05}
            for a in st:
                if a["node_id"] not in robots: continue
                h = a.get("health")
                if h is None or h <= 0.05 or a["link_tier"] != "high_gain_pass": continue
                if h < REPAIR_BELOW and seen - last.get(a["label"], -99) >= COOLDOWN:
                    last[a["label"]] = seen
                    got = act(f"ken-repair-{a['label']}-{seen}", [{"kind": "repair_assembly", "assembly_id": a["label"]}], 12)
                    good = bool(got) and got[0][1].get("ok", False)
                    res = got[0][1].get("summary", "no receipt") if got else "no receipt"
                    ledger(seen, f"{'Repaired' if good else 'Repair FAILED on'} `{a['label']}` at {h:.0%} health", res, "Debris wear")
                    if not good: last[a["label"]] = seen + 60
        time.sleep(1)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    while True:
        try: main()
        except Exception: log.exception("watcher error, restarting"); time.sleep(3)
