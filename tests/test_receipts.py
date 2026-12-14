"""Receipts carry no order id, so a flight must recognise its own among other machines' orders. $0."""
import os

# The mission scripts read these as they are imported. GitHub has no .env, so give them harmless values.
os.environ.setdefault("SPACERACE_API_URL", "http://127.0.0.1:1")
os.environ.setdefault("SPACERACE_API_TOKEN", "sr-test")

from ops.tools.act import pair

NAMES = {"heavy-501": "asm-7", "heavy-50": "asm-70"}
OK = lambda text: (1, {"ok": True, "summary": text})
BAD = lambda text: (1, {"ok": False, "summary": text})
REFUEL = {"kind": "refuel_assembly", "assembly_id": "heavy-501", "lox_tonnes": 1, "lh2_tonnes": 1}


def test_someone_elses_success_is_not_pair():
    assert pair([OK("refueled asm-70 at x"), OK("robotic repair restored asm-7 to 100%")], [REFUEL], NAMES) == ([], [])
    assert len(pair([OK("refueled asm-7 at x")], [REFUEL], NAMES)[0]) == 1


def test_failures_are_kept_unless_they_name_another_craft():
    got = [BAD("target assembly 'asm-99' battery is already full"), BAD("unknown assembly 'solar-58'"),
           BAD("insufficient lox at 'leo_return': need 168.00t, have 164.66t")]
    assert [d["summary"][:12] for _, d in pair(got, [REFUEL], NAMES)[1]] == ["insufficient"]


def test_amounts_and_repeats_are_matched_one_to_one():
    buy = lambda q: {"kind": "spot_trade", "commodity": "lox", "delta_tonnes": q}
    got = [OK("bought 195.60t lox at x for $1"), OK("bought 500.00t lox at x for $1")]
    assert len(pair(got, [buy(500.0), buy(195.6)], {})[0]) == 2
    assert len(pair(got, [buy(500.0), buy(500.0)], {})[0]) == 1
    assert pair(got, [buy(5.6)], {})[0] == []
