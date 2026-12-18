"""assembly_health / assembly_lifetimes: per-assembly time series from our own telemetry pulses (private store)."""
import json

import duckdb
import pytest

from lake.api import QueryError, run_query
from lake.store import open_private, open_public


def _asm(aid, label, health=0.99, temp=290.0, node="leo_return", **kw):
    return dict(assembly_id=aid, label=label, node_id=node, in_transit=False, link_tier="high_gain_pass",
                health=health, bus_temp_k=temp, has_fault=False, **kw)


@pytest.fixture
def priv():
    p = open_private(":memory:")
    heavy = lambda h=0.97: _asm("asm-1", "heavy-3", h, node="earth_uchinoura")
    comp = lambda h, t: _asm("asm-2", "compute-3a", h, t)
    tug = _asm("asm-3", "tug-4", 0.9)
    pk = [
        (1, 100, "telemetry_pulse", {"cash": 1.0, "assemblies": [heavy(), comp(1.0, 290.0)]}),
        (2, 100, "telemetry_pulse", {"cash": 1.0, "assemblies": [heavy(), comp(1.0, 290.0)]}),  # duplicate tick
        (3, 101, "telemetry_pulse", {"cash": 1.0, "assemblies": [heavy(0.95), comp(0.98, 301.5), tug]}),
        (4, 102, "telemetry_pulse", {"cash": 1.0, "assemblies": [comp(0.97, 305.0), dict(tug, health=0.03)]}),
        (5, 102, "action_receipt", {"ok": True, "summary": "scrapped 'heavy-3' (asm-1) at earth_uchinoura: 12.0t metals"}),
        (6, 103, "telemetry_pulse", {"cash": 1.0, "assemblies": [
            comp(0.96, 310.0),
            {"assembly_id": "asm-9", "label": "Luna-Rig-1", "blueprint_id": "bp-rig", "node_id": "shackleton_rim",
             "link_tier": "low_rate_beacon", "alive": True, "health_bucket": "degraded"},
            1,                                                          # junk entry is ignored
        ]}),
    ]
    p.writemany("INSERT INTO company_packets(stream_epoch, seq, tick, kind, data) VALUES (1,?,?,?,?)",
                [(s, t, k, json.dumps(d)) for s, t, k, d in pk])
    return p


def q(p, sql):
    return p.cursor().execute(sql).fetchall()


def test_one_row_per_owned_assembly_per_sample_tick(priv):
    rows = q(priv, "SELECT tick, assembly_id FROM assembly_health ORDER BY tick, assembly_id")
    assert rows == [(100, "asm-1"), (100, "asm-2"), (101, "asm-1"), (101, "asm-2"), (101, "asm-3"),
                    (102, "asm-2"), (102, "asm-3"), (103, "asm-2"), (103, "asm-9")]
    assert q(priv, "SELECT count(*) FROM (SELECT tick, assembly_id FROM assembly_health GROUP BY ALL HAVING count(*) > 1)") == [(0,)]
    assert q(priv, "SELECT node, health_pct, bus_temp_k, status FROM assembly_health WHERE tick = 101 AND assembly_id = 'asm-2'") \
        == [("leo_return", 98.0, 301.5, "nominal")]
    # low-rate link: no numeric health, bucket carried in status
    assert q(priv, "SELECT health_pct, bus_temp_k, status FROM assembly_health WHERE assembly_id = 'asm-9'") == [(None, None, "degraded")]


def test_kind_tells_launch_vehicles_from_compute(priv):
    kinds = dict(q(priv, "SELECT DISTINCT assembly_id, kind FROM assembly_health"))
    assert kinds == {"asm-1": "launch_vehicle", "asm-2": "compute", "asm-3": "tug", "asm-9": "mining"}


def test_lifetime_view_first_last_and_end_cause(priv):
    life = {r[0]: r[1:] for r in q(priv, "SELECT assembly_id, first_seen_tick, last_seen_tick, lifetime_ticks, end_cause, kind "
                                         "FROM assembly_lifetimes")}
    assert life["asm-1"] == (100, 101, 1, "scrapped", "launch_vehicle")
    assert life["asm-2"] == (100, 103, 3, "active", "compute")
    assert life["asm-3"] == (101, 102, 1, "destroyed", "tug")      # vanished at 3% health
    assert life["asm-9"] == (103, 103, 0, "active", "mining")
    assert q(priv, "SELECT min_health_pct, max_bus_temp_k FROM assembly_lifetimes WHERE assembly_id = 'asm-2'") == [(96.0, 310.0)]


def test_destroyed_by_event_and_gone_without_evidence():
    p = open_private(":memory:")
    pk = [(1, 10, "telemetry_pulse", {"assemblies": [_asm("asm-5", "compute-5a"), _asm("asm-6", "compute-5b")]}),
          (2, 11, "event", {"severity": "critical", "category": "collision", "message": "asm-5 destroyed by debris strike"}),
          (3, 12, "telemetry_pulse", {"assemblies": []})]
    p.writemany("INSERT INTO company_packets(stream_epoch, seq, tick, kind, data) VALUES (1,?,?,?,?)",
                [(s, t, k, json.dumps(d)) for s, t, k, d in pk])
    assert dict(q(p, "SELECT assembly_id, end_cause FROM assembly_lifetimes")) == {"asm-5": "destroyed", "asm-6": "gone"}


def test_customer_sql_cannot_reach_assembly_health():
    pub = open_public(":memory:")
    for view in ("assembly_health", "assembly_lifetimes"):
        with pytest.raises((QueryError, duckdb.Error)):
            run_query(pub, f"SELECT * FROM {view}")
