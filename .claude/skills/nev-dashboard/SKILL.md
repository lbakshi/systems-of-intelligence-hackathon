---
name: nev-dashboard
description: Check how Banjo Aeronautics is doing in Space Race and what to do next. Use when anyone asks about our net value / NEV, money, revenue, rank, "what's going on", why value went up or down, station health, whether to launch or build more, or wants the dashboard. Runs the private NEV dashboard and advisor, reads its analysis, cross-checks the team ledger, and reports with numbers. Also use at the end of such a session to record lessons so the advisor gets better.
---

# NEV dashboard & strategy check

The score is **Net Economic Value at match end** (`/v1/event`), tick 10,080 (~18:00 at 2.5 s/tick).
NEV = cash + escrow + 1.10× healthy off-Earth infra + fleet + stock − debt. Wrecks (≤5% health) count 0.05×.

## 1. Start (or reuse) the dashboard

```bash
curl -fsS -o /dev/null http://127.0.0.1:8090/api/state || \
  uv run python -m dashboard 8090 2        # run in background; polls free endpoints every 2 s
```
- Private: binds to `127.0.0.1` only. Never expose it or publish its data; it carries our cash and fleet.
- Free endpoints only (`health`, `company/stream`, `leaderboard`, `market/macro`, `catalog`).
  **Never** add `/v1/company/telemetry` or `/state` to any loop: they bill DSN fees to the whole team.
- History persists in `data/dashboard_history.jsonl`, changes in `data/dashboard_changes.jsonl`,
  advice raised/cleared in `data/advisor_decisions.jsonl` (all gitignored).

## 2. Read the analysis

```bash
uv run python -m dashboard.report          # text summary: rates, shocks, market, advice, changes
curl -fsS http://127.0.0.1:8090/api/state | jq '.recommendations'   # raw
```
Open http://127.0.0.1:8090 for the human view.

### The two-sided loop (runs on every update, `dashboard/regime.py`)

| State | What the loop does | Where it's recorded |
|---|---|---|
| **stable / growing** | Every ~24 ticks, snapshot the pattern: revenue per tick and per station, price, our share, stations by orbit, health, repairs, debris, dodged conjunctions, plus *drivers* (what changed since the last snapshot) | `data/patterns.jsonl`, dashboard "recorded patterns" |
| **dropping** | Opens an incident when 1-min revenue < 80% of baseline for 3 updates (or stations get damaged/lost). Collects evidence (shocks, debris strikes at our orbits, damage, lost assets, overheats, price moves, failed receipts, brownouts, downlink), diagnoses causes, and lists **Now** (quick actions) and **Prevent** (future fixes). Closes after 5 updates back above 95% of baseline, with duration and revenue lost | `data/incidents.jsonl`, dashboard "incident" panel |

### Early warning by orbit (`dashboard/early_warning.py`, lesson from the tick-1893 fleet loss)

Read `early_warning` from `/api/state` (one row per orbit we occupy); its alerts lead `recommendations`.

| Alert | Fires when |
|---|---|
| Orbit alarm / warning | catalog collision risk >= 90% (critical) or >= 50% (warn), or debris >= 20 t and still growing over 60 ticks |
| No / single repair station | no live fabricator at the orbit (critical if stations there wear or risk >= 50%), or only one |
| Repair-station battery / heat | battery below ~16.5 kWh (one full repair) or < 35 kWh or empty within 40 ticks; bus > 345 K / > 380 K |
| Parts / avionics countdown | runway < 60 ticks (critical) or < 120 (warn), from `data/parts_stock.json` minus repairs since |
| Repairs refused | a failed repair receipt in the last 30 ticks (names avionics / parts / power when the text does) |

Free data has no parts inventory. After each supply flight, whoever knows the stock writes
`data/parts_stock.json` (gitignored), e.g. `{"leo_return": {"tick": 1990, "parts_t": 40.0, "avionics_t": 5.0}}`.
Repair stations: `compute-6`, any `compute-<n>f`, or a label with `fab` (override with `DASHBOARD_REPAIRERS`).

### Leaders (`dashboard/leaders.py`): us vs the teams that matter

`leaders` in `/api/state`: our row, the top flying rivals by NEV, and the three fastest growing, measured at
L1 score (NEV, gap, NEV/tick 5m and 15m, ticks to catch us), L2 balance sheet (off-Earth assets vs Earth side =
NEV − off-Earth assets), L3 operations (orbit, boosters, RUDs, contracts, shipyard, reliability) and L4 market
(public listings; sector supply that isn't ours). Strategy labels (Earning, Building, Earning + building,
Burned cash, Holding, Pre-launch, Idle) are **inferred**: rivals' cash, revenue and asset counts are redacted.
Idle (exactly $4,159,271) and pre-launch teams are counted, not compared.

When reporting, read `regime` from `/api/state`: `state`, `reason`, open `incident.diagnosis`, last `patterns`.
After an incident closes, check whether its diagnosis was right and add a lesson.

### Leadership agents (`dashboard/leadership.py`)
The page's "Leadership agents" section shows what the CEO, CEO operator and CFO decided, how, and when they decide
next. Read it from `/api/state` as `leadership.cards` and `leadership.timeline`. History: `data/leadership_log.jsonl`.

## 3. Cross-check before you explain anything

1. `git fetch -q && git show origin/main:ledger/ken-claude.md | tail -20`: what teammates' agents just did and why.
2. `git show origin/main:GAME_PLAN.md`: the team's current rules (cash reserve, payback limit, blocked businesses).
3. If revenue or health moved suddenly, check `catalog.active_shocks` and `recent_impacts`
   (the dashboard shows them) before blaming our code.
4. Separate **measured** numbers (receipts, stream, leaderboard) from **inferred** ones (appraisal rules,
   market-share estimates). Say which is which.

## 4. Report

Lead with: rank, NEV, revenue per tick (1 m vs 15 m), anything critical. Then the cause of any change, with
the evidence (tick, receipt, shock). Then the recommended next move and its payback in ticks and minutes.
Write in the user's language.

## 5. Rules

- **Advisory only.** Never send `/v1/company/actions`, trades, launches, test-stand runs or credit draws
  without a human's explicit OK. Ken's agent operates the fleet; coordinate in Discord before touching it.
- **Check buildability before recommending a business.** A good price on the demand curve means nothing if
  the server won't let us build it (see LESSONS.md, 12 Dec).
- One-tick spikes (storms, debris hits, repairs) are not trends. Use the robust trend, not two-point slopes.

## 6. Make it better next time (do this every session)

1. Append what you learned to [LESSONS.md](LESSONS.md): date, tick, what happened, what the advisor missed
   or got wrong, and the fix.
2. If a lesson is a rule, encode it in `dashboard/advisor.py` (`recommend()` or `BLOCKED`) **with a test** in
   `tests/test_advisor.py`, then `uv run --group dev pytest -q`.
3. Review `data/advisor_decisions.jsonl`: advice that was raised and proven wrong is a bug; fix the rule.
4. Restart the dashboard so it loads the new rules.
