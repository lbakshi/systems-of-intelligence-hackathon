"""Spending: what the server says we paid vs what agents' ledgers say they spent.

Why: the game server's receipts don't say which agent sent an order (the team shares one token), and
the leadership panel only knew each agent's own "Cost" column. During the CFO live-order trial
(ticks 2899-2995) the CFO wrote no ledger rows at all, so its spending was invisible.

  * ReceiptLog records every action_receipt that cost money, straight from the free company stream,
    to data/receipts.jsonl. It only sees ticks while the dashboard runs.
  * reconcile() groups receipts into bursts and checks each burst against ledger rows (any agent)
    within +/- SLACK ticks. A burst with no matching logged cost is "unrecorded": someone spent
    without writing it down. Matching is approximate (ledger rows often total several receipts).
"""
from __future__ import annotations

import json
import re
import threading
from pathlib import Path

from ground.config import ROOT

RECEIPTS_FILE = ROOT / "data" / "receipts.jsonl"
USD_IN_RECEIPT = re.compile(r"for \$([\d,]+(?:\.\d+)?)")
GAP_TICKS = 10      # receipts closer than this belong to one burst
SLACK_TICKS = 40    # ledger rows are often written late or early
AGENT_NAMES = {"ken-cfo": "CFO", "ceo-operator": "CEO operator"}


def parse_usd(text: str | None) -> float:
    """Dollar cost from a receipt summary, e.g. 'bought 415.00t lox ... for $72090 ($174/t)'."""
    m = USD_IN_RECEIPT.search(text or "")
    return float(m.group(1).replace(",", "")) if m else 0.0


def parse_cost(cost: str | None) -> float:
    """Ledger Cost column: '$2,068,546' -> 2068546; '$0', '-$40' (earned) or blank -> 0."""
    c = (cost or "").strip()
    if c.startswith("-"):
        return 0.0
    m = re.search(r"\$\s*([\d,]+(?:\.\d+)?)", c)
    return float(m.group(1).replace(",", "")) if m else 0.0


def agent_name(ledger_path: str) -> str:
    stem = Path(ledger_path).stem
    return AGENT_NAMES.get(stem, stem)


class ReceiptLog:
    def __init__(self, path: Path = RECEIPTS_FILE):
        self.path = path
        self.lock = threading.Lock()
        self.rows: list[dict] = []
        self._seen: set = set()
        if path.exists():
            for line in path.read_text().splitlines()[-20000:]:
                try:
                    r = json.loads(line)
                    self.rows.append(r)
                    self._seen.add((r["tick"], r["text"]))
                except (json.JSONDecodeError, KeyError):
                    pass

    def record(self, tick: int | None, text: str | None, ok) -> None:
        usd = parse_usd(text)
        if not tick or usd <= 0 or ok is False:
            return
        key = (tick, text)
        with self.lock:
            if key in self._seen:
                return
            self._seen.add(key)
            row = {"tick": tick, "usd": usd, "text": (text or "")[:200]}
            self.rows.append(row)
            self.rows = self.rows[-20000:]
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a") as f:
                f.write(json.dumps(row) + "\n")

    def snapshot(self) -> list[dict]:
        with self.lock:
            return list(self.rows)


def reconcile(receipts: list[dict], ledger_rows: list[dict], tick: int | None, window: int = 1000) -> dict:
    tick = tick or max([r["tick"] for r in receipts] or [0])
    lo = tick - window
    rs = sorted((r for r in receipts if r["tick"] >= lo), key=lambda r: r["tick"])
    logged = [r for r in ledger_rows if (r.get("usd") or 0) > 0 and (r.get("tick") or 0) >= lo - SLACK_TICKS]

    bursts: list[dict] = []
    for r in rs:
        if bursts and r["tick"] - bursts[-1]["end"] <= GAP_TICKS:
            b = bursts[-1]
            b["end"], b["total"], b["n"] = r["tick"], b["total"] + r["usd"], b["n"] + 1
            b["items"].append(r["text"])
        else:
            bursts.append({"start": r["tick"], "end": r["tick"], "total": r["usd"], "n": 1, "items": [r["text"]]})
    unrecorded = 0.0
    for b in bursts:
        near = [row for row in logged if b["start"] - SLACK_TICKS <= row["tick"] <= b["end"] + SLACK_TICKS]
        got = sum(row["usd"] for row in near)
        b["logged"] = got
        b["agents"] = sorted({row["agent"] for row in near})
        if got >= 0.8 * b["total"]:
            b["status"] = "recorded"
        elif tick - b["end"] < SLACK_TICKS:
            b["status"] = "pending"       # ledgers are often written a little later; don't accuse yet
        else:
            b["status"] = "partly recorded" if got > 0 else "unrecorded"
        if b["status"] in ("partly recorded", "unrecorded"):
            unrecorded += b["total"] - min(got, b["total"])
        b["items"] = b["items"][:6]

    by_agent: dict[str, float] = {}
    for row in logged:
        if row["tick"] >= lo:
            by_agent[row["agent"]] = by_agent.get(row["agent"], 0.0) + row["usd"]
    return {
        "window_ticks": window, "from_tick": lo, "to_tick": tick,
        "receipts_since_tick": receipts[0]["tick"] if receipts else None,
        "receipts_total": sum(r["usd"] for r in rs), "receipts_count": len(rs),
        "logged_total": sum(by_agent.values()), "logged_by_agent": dict(sorted(by_agent.items(), key=lambda kv: -kv[1])),
        "unrecorded_total": unrecorded,
        "pending_total": sum(b["total"] for b in bursts if b["status"] == "pending"),
        "bursts": bursts[-15:][::-1],
    }
