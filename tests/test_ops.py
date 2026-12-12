"""The mission code must load, lint, and refuse to spend match cash by default. No network."""
import importlib
from pathlib import Path

import pytest

from gnc.lint_vm import lint

OPS = Path(__file__).resolve().parent.parent / "ops"


@pytest.fixture
def ops(monkeypatch):
    monkeypatch.setenv("SPACERACE_API_URL", "http://127.0.0.1:9")
    monkeypatch.setenv("SPACERACE_API_TOKEN", "test")
    monkeypatch.delenv("BANJO_LIVE", raising=False)
    monkeypatch.syspath_prepend(str(OPS))


@pytest.mark.parametrize("f", sorted((OPS / "flight_sw").glob("*.py")), ids=lambda f: f.name)
def test_flight_code_lints(f):
    assert lint(f.read_text(), "step_site" if f.name.startswith("site_") else "step") == []


@pytest.mark.parametrize("m", ["mission", "heavy_leo", "high_orbit", "pharma", "haul", "supply", "rescue", "relief", "send", "moon_retry", "clean_orbit", "qualify_ascent", "tune_ascent"])
def test_tools_import(ops, m):
    importlib.import_module(f"tools.{m}")


def test_watcher_imports(ops):
    importlib.import_module("ground_segment.watcher")


def test_orders_blocked_without_live_switch(ops, monkeypatch):
    act = importlib.import_module("tools.act")
    monkeypatch.setattr(act, "_act", lambda *a: pytest.fail("order was sent"))
    with pytest.raises(SystemExit, match="BANJO_LIVE"):
        act.act("test", [{"kind": "noop"}])
