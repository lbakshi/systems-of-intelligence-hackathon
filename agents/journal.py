"""Append-only JSONL journal: one agent's whole durable state.

A plain file, not SQLite, because on Azure it lives on an SMB file share where
SQLite WAL is unsafe. Each record is fsynced before the agent moves on, so after
a crash the loop rebuilds its state and resumes at the exact step it was on.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

EMPTY = "(no visible output)"


class Journal:
    def __init__(self, path: Path, fingerprint: str):
        self.path = path
        self.messages: list[dict] = []
        self.cursor: list[int] | None = None  # [stream_epoch, last_seq]
        self.mission: str | None = None  # mission still in context; None = must be (re)sent
        self.task: str | None = None  # a specialist's short title
        self.plan: str | None = None  # game plan text still in context
        self.rows_seen: dict[str, int] | None = None  # ledger rows still in context, per agent
        self.orders: dict[str, str] = {}  # orders sent but not yet in our ledger: id -> reason
        self.attempted: set[str] = set()  # order ids we may already have sent
        self.delivered: set[str] = set()  # specialist reports the CFO has seen
        self.updated_at = 0.0  # when the CFO last got the news, plan and mission
        self.cost_usd = 0.0
        self.turns = 0
        self._fingerprint: str | None = None
        path.parent.mkdir(parents=True, exist_ok=True)
        self._replay()
        if self._fingerprint != fingerprint:
            self.append(fingerprint=fingerprint)

    def _replay(self) -> None:
        if not self.path.exists():
            return
        raw = self.path.read_bytes()
        good = raw.rfind(b"\n") + 1
        if good != len(raw):  # crash mid-write left half a record
            with open(self.path, "r+b") as f:
                f.truncate(good)
        for line in raw[:good].splitlines():
            self._apply(json.loads(line))

    def _apply(self, rec: dict) -> None:
        if "fingerprint" in rec:
            # Claude's thinking blocks are only valid under the system prompt and
            # tools that produced them. After a code change, drop the old ones.
            self._fingerprint = rec["fingerprint"]
            for m in self.messages:
                if m["role"] == "assistant":
                    m["content"] = [b for b in m["content"] if b["type"] not in ("thinking", "redacted_thinking")] \
                        or [{"type": "text", "text": EMPTY}]
        for m in rec.get("messages", []):
            self.messages.append(m)
            if m["role"] == "assistant":
                self.turns += 1
                if any(b["type"] == "compaction" for b in m["content"]):
                    self.mission = self.plan = self.rows_seen = None  # summarised away: send again
        if "cursor" in rec:
            self.updated_at = rec.get("at", 0.0)
        self.cursor = rec.get("cursor", self.cursor)
        self.mission = rec.get("mission", self.mission)
        self.task = rec.get("task", self.task)
        self.plan = rec.get("plan", self.plan)
        self.rows_seen = rec.get("rows_seen", self.rows_seen)
        if "order" in rec:
            self.attempted.add(rec["order"]["id"])
            self.orders[rec["order"]["id"]] = rec["order"]["reason"]
        for i in rec.get("logged", []):
            self.orders.pop(i, None)
        self.delivered |= set(rec.get("delivered", []))
        self.cost_usd += rec.get("cost_usd", 0.0)

    def append(self, **rec) -> None:
        rec = {"at": round(time.time(), 3), **rec}
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
            f.flush()
            os.fsync(f.fileno())
        # Apply a copy, exactly as a replay after restart would.
        self._apply(json.loads(json.dumps(rec)))
