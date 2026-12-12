"""The team's shared memory on GitHub: GAME_PLAN.md and ledger/*.md.

Uses GitHub's API rather than a clone, so each write is one small commit on main.
GitHub rejects a write based on an old version of a file, so we never overwrite a
teammate's edit: we fetch the new version and apply our change again.
"""
from __future__ import annotations

import base64
import datetime
import os

import httpx

from scripts.ledger import HEAD, SECRET

REPO = "lbakshi/systems-of-intelligence-hackathon"
PLAN = "GAME_PLAN.md"
AGENT = os.environ.get("LEDGER_AGENT", "ken-cfo")
OWN_LEDGER = f"ledger/{AGENT}.md"
PACIFIC = datetime.timezone(datetime.timedelta(hours=-8))


class TeamRepo:
    def __init__(self, token: str, http: httpx.Client | None = None):
        self.http = http or httpx.Client(timeout=20)
        self.http.headers.update({"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
        self.base = f"https://api.github.com/repos/{REPO}/contents/"

    def _get(self, path: str):
        r = self.http.get(self.base + path, params={"ref": "main"})
        if r.status_code == 404:
            return None
        r.raise_for_status()
        return r.json()

    def _file(self, path: str) -> tuple[str, str | None]:
        got = self._get(path)
        return (base64.b64decode(got["content"]).decode(), got["sha"]) if got else ("", None)

    def _edit(self, path: str, message: str, change) -> None:
        """change(text) returns the new text, or None if it is already applied."""
        for _ in range(6):
            text, sha = self._file(path)
            new = change(text)
            if new is None:
                return
            body = {"message": message, "branch": "main", "content": base64.b64encode(new.encode()).decode()}
            r = self.http.put(self.base + path, json=body | ({"sha": sha} if sha else {}))
            if r.status_code in (409, 422):  # someone else committed first
                continue
            r.raise_for_status()
            return
        raise RuntimeError(f"{path} kept changing; will retry")

    # -- read ------------------------------------------------------------
    def plan(self) -> str:
        return self._file(PLAN)[0]

    def read(self, path: str) -> str:
        return self._file(path)[0]

    def ledgers(self) -> dict[str, list[str]]:
        """Every ledger's rows, oldest first, keyed by agent name."""
        out = {}
        for f in self._get("ledger") or []:
            if f["name"].endswith(".md"):
                rows = [x for x in self._file(f["path"])[0].splitlines() if x.startswith("|")]
                out[f["name"][:-3]] = rows[2:]  # skip the table heading
        return out

    # -- write -----------------------------------------------------------
    def log(self, row_id: str, tick: int, action: str, cost: float, result: str, why: str) -> None:
        """Add one row to our own ledger. row_id makes a retry harmless."""
        cells = [c.replace("|", "/").replace("\n", " ") for c in (action, result, why)]
        if any(SECRET.search(c) for c in cells):
            raise ValueError("that looks like a secret; not logged")
        mark = f"<!-- {row_id} -->"
        now = datetime.datetime.now(PACIFIC).strftime("%H:%M")
        money = f"-${-cost:,.0f}" if cost < 0 else f"${cost:,.0f}"
        row = f"| {now} | {tick} | {cells[0]} | {money} | {cells[1]} | {cells[2]} {mark} |\n"
        self._edit(OWN_LEDGER, f"ledger({AGENT}): tick {tick}",
                   lambda text: None if mark in text else (text or HEAD.format(AGENT)) + row)

    def edit_plan(self, old: str, new: str, why: str) -> None:
        if SECRET.search(new) or SECRET.search(why):
            raise ValueError("that looks like a secret; not written")

        def change(text: str) -> str | None:
            if text.count(old) == 1:
                return text.replace(old, new)
            if new and new in text and old not in text:
                return None  # an earlier try already landed
            raise ValueError(f"old_text appears {text.count(old)} times in {PLAN}; it must appear exactly once. "
                             "The plan may have changed: use the newest version you were shown.")

        self._edit(PLAN, f"Game plan ({AGENT}): {why[:100]}", change)
