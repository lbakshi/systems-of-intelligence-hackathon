"""Replays the tick ~4982 leo_return incident: repairs refused for parts, assemblies lost, NEV falling."""
import duckdb

from lake.sentinel import Sentinel, norm
from lake.store import open_private, open_public


def incident(tmp_path):
    pub, priv = open_public(tmp_path / "l.duckdb"), open_private(tmp_path / "p.duckdb")
    sim = duckdb.connect()
    sim.execute("CREATE TABLE receipts(tick BIGINT, ok BOOLEAN, summary VARCHAR)")
    sim.execute("CREATE TABLE finance(tick BIGINT, cash DOUBLE, beamed_revenue_usd DOUBLE, compute_revenue_usd DOUBLE, assemblies BIGINT)")
    sim.execute("CREATE TABLE events(tick BIGINT, severity VARCHAR, category VARCHAR, message VARCHAR)")
    sim.execute("CREATE TABLE leaderboard(tick BIGINT, company_id VARCHAR, net_economic_value DOUBLE)")
    beam = 0.0
    for t in range(4600, 5031):
        healthy = t < 4990
        sim.execute("INSERT INTO receipts VALUES (?, true, 'robotic repair restored asm-1 to 100% (+9%, 5.2 kWh, 0.43t parts)')", [t])
        if not healthy:
            for i in range(30):
                sim.execute("INSERT INTO receipts VALUES (?, false, ?)", [t, f"off-Earth robotic repair at 'leo_return' requires "
                                                                          f"0.{70 + i % 9}t structural_parts (have 0.0{i % 9}t)"])
            sim.execute("INSERT INTO events VALUES (?, 'warning', 'maintenance', 'beam-1 degraded below 40% health')", [t])
        beam += 30_000 if healthy else 12_000
        n = 229 if t < 5000 else 229 - (t - 5000)
        sim.execute("INSERT INTO finance VALUES (?, ?, ?, 0, ?)", [t, 40e6 + (t - 4600) * 100, beam, n])
        nev = 60e6 + (t - 4600) * 10_000 + (t % 7) * 20_000 if t < 5005 else 64e6 - (t - 5005) * 300_000
        sim.execute("INSERT INTO leaderboard VALUES (?, 'co-36927', ?)", [t, nev])
    pub.write("INSERT INTO ticks(tick) VALUES (5030)")
    rows = []
    s = Sentinel(pub, priv, ledger=lambda *a: rows.append(a))
    s.q = lambda store, sql, params=None: (store.cursor() if "anomalies" in sql else sim).execute(sql, params or []).fetchall()
    return s, rows


def test_sentinel_catches_the_leo_return_incident_and_wakes_the_ceo(tmp_path):
    s, rows = incident(tmp_path)
    found = s.scan(5030)
    signals = {(f[0], f[2]) for f in found}
    assert ("runway", "critical") in signals                 # structural parts ran out at leo_return
    assert any(f[0] == "failures" and f[2] == "critical" for f in found)
    assert ("assets", "critical") in signals                 # 30 assemblies lost
    assert any(f[0] == "nev" for f in found)
    assert any(f[0] == "revenue" and f[1] == "beamed" for f in found)
    assert any(f[0] == "wear" for f in found)
    assert any("structural_parts" in f[1] for f in found if f[0] == "runway")
    woke = s.wake()
    assert woke and all(w["severity"] in ("high", "critical") for w in woke)
    assert s.wake() == []                                    # each anomaly wakes the CEO once
    assert rows and rows[0][1].startswith("ANOMALY")         # and is in the ledger
    n = len(s.list())
    s.scan(5031)                                             # still going: updated, not duplicated
    assert len(s.list()) == n
    assert s.ack(woke[0]["id"], "ceo", "supply rocket ordered")
    assert s.list("acked")[0]["note"] == "supply rocket ordered"


def test_quiet_fleet_raises_nothing(tmp_path):
    s, _ = incident(tmp_path)
    assert s.scan(4980) == []


def test_refusals_group_without_numbers():
    assert norm("requires 0.78t structural_parts (have 0.03t) asm-41910") == norm("requires 1.40t structural_parts (have 140.93t) asm-1")
