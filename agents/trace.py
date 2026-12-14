"""One page showing a live CFO run from decision to proof. `python -m agents.trace DATA_DIR OUT.md`

Everything comes from saved records: the CFO's journal (what it read, decided and ordered) and the
workflow file (the game server's own packets). Nothing is written by hand.
"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

ORDERS = ("act", "fly")
READS = ("read", "events", "query", "plan_transfer")


def lines(path: Path) -> list[dict]:
    out = []
    for line in path.read_text().splitlines() if path.exists() else []:
        try:
            out.append(json.loads(line))
        except ValueError:
            continue
    return out


def text_of(content) -> str:
    return content if isinstance(content, str) else "\n".join(b.get("text", "") for b in content if b.get("type") == "text")


def build(data: Path) -> str:
    steps, results, rockets, reads, cost = [], {}, set(), 0, 0.0
    journal = lines(data / "journal-live.jsonl")
    for r in journal:
        for m in r.get("messages", []):
            if m["role"] == "user" and isinstance(m["content"], list):
                results.update({b["tool_use_id"]: str(b["content"]) for b in m["content"] if b.get("type") == "tool_result"})
    for r in journal:
        at = time.strftime("%H:%M:%S UTC", time.gmtime(r["at"]))
        cost += r.get("cost_usd", 0.0)
        for m in r.get("messages", []):
            if m["role"] == "user" and isinstance(m["content"], str):
                for f in re.finditer(r"^Flight \d+ \(\w+\) (finished|stopped early|interrupted)\.", m["content"], re.M):
                    steps.append((at, "Heard back", f[0]))
            if m["role"] != "assistant":
                continue
            calls = [b for b in m["content"] if b["type"] == "tool_use"]
            reads += sum(b["name"] in READS for b in calls)
            for b in calls:
                a, got = b["input"], results.get(b["id"], "(no result saved)")
                if b["name"] in ORDERS:
                    rockets |= set(re.findall(r"heavy-\d+", got))
                    what = a.get("mission") or ", ".join(x.get("kind", "?") for x in a.get("actions", []))
                    steps.append((at, "Ordered", f"`{b['name']}` {what}. Why: {a.get('why') or a.get('reason') or 'not given'}"))
                    steps.append((at, "Result", got[:400]))
                elif b["name"] == "delegate":
                    steps.append((at, "Delegated", a.get("title") or "research to a specialist"))
                elif b["name"] == "edit_plan":
                    steps.append((at, "Edited the game plan", a.get("why", "")))
                elif b["name"] == "log":
                    steps.append((at, "Logged", a.get("action", "")[:300]))
            if not calls and (note := text_of(m["content"])):
                steps.append((at, "Decided", note[:900]))
    cell = lambda s: re.sub(r"\s*\n\s*", " ", str(s)).replace("|", "\\|")
    out = ["# Mission trace", "", "Built by `scripts/agent.sh trace` from saved records. Nothing here is written by hand.", "",
           f"The CFO made {sum(s[1] == 'Ordered' for s in steps)} order(s) after {reads} reads and queries. Claude cost ${cost:.2f}.", "",
           "## What the CFO decided and did", "", "| Time | Step | Detail |", "|---|---|---|"]
    out += [f"| {a} | {b} | {cell(c)} |" for a, b, c in steps] or ["| | | No live steps yet |"]
    out += ["", "## What the game server confirmed", ""]
    proof = [r for r in lines(data / "workflows.jsonl") if r["label"] in rockets]
    if proof:
        out += ["Packet numbers are `stream_epoch:seq`.", "", "| Tick | Rocket | State | Proof | Packet |", "|---|---|---|---|---|"]
        out += [f"| {r['tick']} | {r['label']} | {r['state']} | {cell(r['proof'])[:160]} | {r['packet']} {r['epoch']}:{r['seq']} |" for r in proof]
    else:
        out.append("No rockets ordered by the CFO yet.")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    page = build(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(page)
    print(f"wrote {sys.argv[2]} ({len(page.splitlines())} lines)")
