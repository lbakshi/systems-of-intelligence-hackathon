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


def test_pipeline_only_builds_when_it_pays():
    from tools.pipeline import decide, gain
    g = gain(22_000, 279, 188, 100)
    assert 1_500 < g < 5_000 and g < gain(22_000, 279, 188, 100, rivals_x=1.0)
    assert decide(g, 7_000, 25e6, .95, 5) is None
    assert "earnings" in decide(g, 1_500, 25e6, .95, 5)
    assert "cash" in decide(g, 7_000, 11e6, .95, 5)
    assert "station" in decide(g, 7_000, 25e6, .5, 5)
    assert "debris" in decide(g, 7_000, 25e6, .95, 40)


def test_mining_pilot_never_costs_us_the_landing(monkeypatch):
    from tools.probe import aboard, extras
    monkeypatch.setenv("PILOT", "1")
    more, cargo = extras("41")
    assert len(aboard(0, "p", more, cargo)[0]) == 4 and aboard(1, "p", more, cargo)[1]
    assert aboard(2, "p", more, cargo)[0] == ["p", "mine-kit-41"] and aboard(3, "p", more, cargo)[0] == ["p"]
    monkeypatch.delenv("PILOT"); assert extras("41") == ([], {})
