"""Banjo NEV dashboard: `uv run python -m dashboard [port]` -> http://127.0.0.1:8090

Read-only and advisory. Polls free endpoints every 3 s; never sends actions.
"""
from __future__ import annotations

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from dashboard.advisor import analyze
from dashboard.collector import Collector

INDEX = Path(__file__).with_name("index.html")


def make_handler(col: Collector):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):  # keep the terminal quiet
            pass

        def _send(self, code: int, body: bytes, ctype: str):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path in ("/", "/index.html"):
                return self._send(200, INDEX.read_bytes(), "text/html; charset=utf-8")
            if self.path.startswith("/api/state"):
                s = col.snapshot()
                out = analyze(s)
                hist = s.get("history") or []
                out.update({
                    "updated_at": s.get("updated_at"), "errors": s.get("errors"),
                    "events": (s.get("events") or [])[-25:][::-1],
                    "board": (s.get("board") or [])[:10],
                    "series": [{"tick": h["tick"], "nev": h.get("nev"), "cash": h.get("cash"),
                                "rev": (h.get("rev_compute") or 0) + (h.get("rev_beamed") or 0)} for h in hist[-600:]],
                })
                return self._send(200, json.dumps(out, default=str).encode(), "application/json")
            self._send(404, b"not found", "text/plain")

    return H


def main() -> None:
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8090
    col = Collector()
    col.poll_once()
    col.start()
    srv = ThreadingHTTPServer(("127.0.0.1", port), make_handler(col))
    print(f"Banjo NEV dashboard: http://127.0.0.1:{port}  (free endpoints only, refresh 3 s)")
    srv.serve_forever()


if __name__ == "__main__":
    main()
