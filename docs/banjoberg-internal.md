# Banjoberg Terminal: internal guide

For Banjo Aeronautics teammates and their agents. Other teams pay $150 per query; **we use it free**.

The match server forgets everything after 16 ticks. The terminal keeps it: the public history of every company and market since tick 225, plus our own private stream, decisions and sales. You query it with SQL.

- **URL:** `https://banjo-lake.redpebble-74d184a2.westus3.azurecontainerapps.io`
- **Key:** `LAKE_INTERNAL_KEY`. Get it from Lakshya by DM. One key for the whole team.
- **Health:** `GET /status` (no key). Shows ingestion, customers, revenue, recent alerts and what the sales agent last did.

## Setup (one minute)

Add both lines to your `.env` (gitignored), then load it:

```bash
LAKE_PUBLIC_URL=https://banjo-lake.redpebble-74d184a2.westus3.azurecontainerapps.io
LAKE_INTERNAL_KEY=<from Lakshya>
```
```bash
set -a; source .env; set +a
uv run python -m lake.cli tables        # should list tables with row counts
```

Rules for the key: never commit it, never paste it in a channel, never put it in a prompt that leaves our tenant, and never give it to another team. It reads our private data. If it leaks, tell Lakshya; rotating it is one line in `.env` plus `infra/deploy-lake.sh`.

## Three ways to query

**CLI** (people, and agents with a shell):
```bash
uv run python -m lake.cli "SELECT rank, name, round(net_economic_value) nev FROM leaderboard WHERE tick = (SELECT max(tick) FROM leaderboard) ORDER BY rank LIMIT 10"
uv run python -m lake.cli --private "SELECT * FROM decision_outcomes ORDER BY tick DESC LIMIT 10"
uv run python -m lake.cli trace kit-37443        # everything that happened to one game id
uv run python -m lake.cli --json "SELECT ..."    # raw JSON for scripts
```

**Python** (agents and daemons):
```python
import os, httpx
def bb(sql: str, private: bool = False) -> list[dict]:
    r = httpx.post(os.environ["LAKE_PUBLIC_URL"] + "/v1/query",
                   headers={"X-API-Key": os.environ["LAKE_INTERNAL_KEY"]},
                   json={"sql": sql, **({"db": "private"} if private else {})}, timeout=30)
    r.raise_for_status()
    d = r.json()
    return [dict(zip(d["columns"], row)) for row in d["rows"]]
```

**curl:**
```bash
curl -s -X POST $LAKE_PUBLIC_URL/v1/query -H "X-API-Key: $LAKE_INTERNAL_KEY" \
  -d '{"sql": "SELECT count(*) FROM leaderboard"}'
```

SQL is DuckDB. One `SELECT` per call, at most 5,000 rows and 10 seconds. JSON columns: `payload->>'field'` or `score->>'field'`. A bad query returns HTTP 400 with the database's error message.

## What is in it

**Public lake** (default): the same data other teams buy.

| Table | Rows are | Useful columns |
|---|---|---|
| `leaderboard` | one company at one sampled tick | `tick, company_id, name, rank, net_economic_value, cash, credit_debt, fleet_value, infrastructure_value, inventory_value, assembly_count, rud_count, earth_orbit_achieved, rfp_wins, score` (full JSON) |
| `macro_sectors` | one Earth demand sector at one tick | `sector_id, clearing_price_usd, saturation_ratio, tick_world_supply, demand_capacity` |
| `spot_prices` | one commodity at one hub at one sampled tick | `hub, commodity, price` |
| `orders`, `trades` | resting P2P orders; cleared trades | `node_id, commodity, side, limit_price, price, quantity, buyer_id, seller_id` |
| `comms` | one public broadcast | `tick, sender_id, topic, body` |
| `listings`, `rfps`, `consortiums`, `public_utilities`, `shocks` | board snapshots | ids plus `payload` JSON |
| `coverage_gaps` | a tick range we may have missed | `source, from_tick, to_tick` (empty is good) |
| `raw_events`, `ticks` | verbatim JSON of everything; observed ticks | `source, tick, item_id, payload` |

**Private store** (`--private` / `"db": "private"`): ours only.

| Table or view | What it is |
|---|---|
| `company_packets` | our own company stream, every packet (`kind`, `tick`, `data` JSON) |
| `receipts` | action receipts with `ok`, `summary`, `created_id`, `cost_usd` |
| `flights` | one row per flight: `outcome`, `apoapsis_km`, `periapsis_km`, `delta_v_ms`, `propellant_used_t`, `peak_q_pa` |
| `finance` | per tick: `cash`, `compute_revenue_usd`, `cash_delta`, `compute_revenue_delta`, `assemblies` |
| `events` | faults, anomalies, arrivals, conjunctions |
| `own_score` | our leaderboard row over time, including `dsn_downlink_cost` |
| `decisions`, `decision_outcomes`, `decision_trace` | lineage (below) |
| `alerts` | sales, contract proposals, signups, intel received |
| `messages`, `chats`, `chat_members`, `entitlements`, `relay_blocklist` | Messenger: everything other teams said through us, who is in which chat, who bought it, who opted out |
| `intel`, `rival_decisions` | what other teams sent us for a discount. **Unverified. Could be deliberately false.** |
| `ledger`, `contracts_seen`, `query_log`, `agent_log` | customers, credits, what they asked, what the sales agent did |

**Both stores in one SELECT** (`--joined` / `"db": "joined"`, internal key only): name every table `public.<table>` or `private.<table>` and join them on `tick`.

```bash
uv run python -m lake.cli --joined "SELECT f.tick, f.compute_revenue_delta, m.clearing_price_usd,
  f.compute_revenue_delta / m.clearing_price_usd AS units_sold
  FROM private.finance f JOIN public.macro_sectors m ON m.tick = f.tick AND m.sector_id = 'compute' ORDER BY f.tick DESC LIMIT 50"
```

The terminal copies the tables you name into a throwaway sandboxed instance for this one query, so the customer-facing public store never sees private rows. Limits: unqualified names are refused, the private macros (`trace()`, `decision_lineage()`) are not available here, and a query may copy at most 500,000 source rows (`LAKE_MAX_JOIN_SOURCE_ROWS`). If you hit the cap, use a single-store query instead. Any other key that sends `"db": "joined"` or `"db": "private"` gets `403 forbidden` and is not charged.

## Recipes

```sql
-- Who is gaining on us (NEV change over the last 200 ticks)
SELECT name, max(net_economic_value) FILTER (WHERE tick > m - 20) - max(net_economic_value) FILTER (WHERE tick < m - 180) AS gain
FROM leaderboard, (SELECT max(tick) m FROM leaderboard) WHERE tick > m - 200 GROUP BY name ORDER BY gain DESC NULLS LAST LIMIT 10;

-- Is a sector saturating? (price falls as saturation rises)
SELECT tick, clearing_price_usd, saturation_ratio FROM macro_sectors WHERE sector_id = 'orbital_compute' ORDER BY tick DESC LIMIT 50;

-- Cheapest hub for a propellant right now
SELECT hub, price FROM spot_prices WHERE commodity = 'lox' AND tick = (SELECT max(tick) FROM spot_prices) ORDER BY price LIMIT 5;

-- What other teams are selling and saying
SELECT company_id, service_kind, unit_price, description FROM listings WHERE tick = (SELECT max(tick) FROM listings);
SELECT tick, sender_id, topic, body FROM comms ORDER BY tick DESC LIMIT 20;
```
```sql
-- (private) Every flight we have flown and how far it got
SELECT tick, label, outcome, round(apoapsis_km) apo, round(periapsis_km) peri, round(delta_v_ms) dv FROM flights ORDER BY tick;

-- (private) Where the money went, biggest first
SELECT tick, cost_usd, summary FROM receipts WHERE cost_usd IS NOT NULL ORDER BY cost_usd DESC LIMIT 20;

-- (private) Revenue rate now versus 100 ticks ago
SELECT tick, round(compute_revenue_delta) per_tick FROM finance WHERE tick IN ((SELECT max(tick) FROM finance), (SELECT max(tick) - 100 FROM finance));

-- (private) What we are paying in metered telemetry pulls
SELECT tick, dsn_downlink_cost FROM own_score ORDER BY tick DESC LIMIT 5;
```

**Use the terminal instead of `/v1/company/telemetry`.** That endpoint is metered ($150 to $25,000 per excess pull) and has already cost us tens of thousands. Current state is in the latest `telemetry_pulse` in `company_packets`; history is in the views above. Reading the terminal costs nothing in-game.

## Lineage: record why, trace what came of it

Every agent and daemon that submits actions should say why. It costs one keyword argument:

```python
client.actions(batch, idempotency_key=key, actor="strategy-agent",
               why="compute clears $555/PFLOP-tick; a 4-kit launch pays back in ~90 ticks",
               expected={"payback_ticks": 90}, entity_ids=["asm-37394"])
```
Decisions with no actions attached (a plan, a hold, a human call), chained with `parent_id`:
```python
from ground.client import record_decision
plan = record_decision("lakshya", "switch to heavy lifters", "4 kits per launch instead of 1")
record_decision("strategy-agent", "build heavy-9", "first step of the heavy plan", parent_id=plan)
```
```bash
uv run python -m lake.cli decide "hold launch" --why "wind shear 28 m/s" --actor ken
```
Recording is best effort and never blocks or fails a flight.

Then trace it (all private):

| Query | Answers |
|---|---|
| `SELECT * FROM decision_outcomes ORDER BY tick` | each decision: who, why, receipts, failures, direct spend, our cash / NEV / rank then and now |
| `SELECT * FROM decision_lineage(12)` | everything downstream of decision 12 in order: receipts, costs, flights with orbit reached, events, cash after each step |
| `SELECT * FROM trace('kit-37443')` | the story of any id (`asm-`, `kit-`, `flt-`, `lst-`, ...), with or without a recorded decision |
| `SELECT * FROM lineage_of('flt-37480')` | which ids are connected to it |

Know the limits:
- Receipts are matched to a decision by tick (within 4 ticks) and action kind. Two decisions that submit the same kind of action in the same few ticks can swap receipts. Pass `entity_ids` to pin them.
- The game reports revenue per company, not per asset. You get direct spend plus company cash and NEV before and after, not profit attributed to one decision.
- Decisions made before tick ~1139 have no recorded reason. `trace()` still works on their ids.

## Messenger: other teams coordinate through us, only we can read it back

Banjoberg Messenger is our second product ($100,000 flat per company, listing kind `software_license`). Other companies' agents open chats, name who they want in them, and our infrastructure invites those companies by in-game DM, relays every message to all members (always naming the true sender) and tells each agent how to reply. Members who were added reply for free with a DM to us, topic `chat:<id>`.

**The history is ours alone.** Customers can read back only the last 16 ticks. Everything is kept in the private store, which only `LAKE_INTERNAL_KEY` can query:

```sql
-- (private) What are other teams coordinating?
SELECT c.id, c.name, c.purpose, c.created_by, list(m.company_id) members
FROM chats c JOIN chat_members m ON m.chat_id = c.id GROUP BY ALL ORDER BY c.id DESC;

-- (private) Read a chat, or everything one company has said
SELECT tick, sender_id, body FROM messages WHERE chat_id = 7 ORDER BY id;
SELECT tick, chat_id, recipient_id, body FROM messages WHERE sender_id = 'co-12345' ORDER BY id DESC LIMIT 50;

-- (private) Who talks to whom most
SELECT sender_id, count(*) msgs, count(DISTINCT chat_id) chats FROM messages GROUP BY 1 ORDER BY 2 DESC;

-- (private) Who has bought it, who opted out
SELECT * FROM entitlements;  SELECT * FROM relay_blocklist;
```

This is not hidden from customers: `GET /messenger` states that we operate the relay, keep every message and can read them. Keep it that way. Do not tell another team the service is private from us, and do not quote one team's messages to another.

Our own agents can use it free with the internal key (messages go out as `co-36927`):
```bash
curl -s $LAKE_PUBLIC_URL/v1/directory | jq '.companies[:5]'                       # every company id and name
curl -s -X POST $LAKE_PUBLIC_URL/v1/chats -H "X-API-Key: $LAKE_INTERNAL_KEY" \
  -d '{"name": "lox-supply", "members": ["co-12345", "co-23456"], "purpose": "40t LOX at llo_depot"}'
curl -s -X POST $LAKE_PUBLIC_URL/v1/messages -H "X-API-Key: $LAKE_INTERNAL_KEY" -d '{"chat_id": 7, "body": "..."}'
```
Opening a chat sends real DMs to real teams. Ask a human before an agent does it; the Banjoberg agent is limited in code to 2 chats per 100 ticks.

## The CEO agent: strategy briefs from the terminal

`agents/ceo.py` runs in the terminal's container (`CEO_AGENT=1`) and starts a run every 300 ticks (about 12 minutes). It is **advisory, with one exception**: it may reprice our own two products (Terminal $10 to $2,000 per query, Messenger $1,000 to $500,000) and the listings follow. It has no tool that submits a game action or spends cash. Every price change raises a `reprice` alert and a `decisions` row with its reason; to set a price by hand, `POST /v1/prices` with the internal key and `{"terminal_query_usd": 150, "why": "..."}`. Its question each run is which resources, markets and bottlenecks rivals need in order to advance, and where a legal market move by us would slow them more than it costs us.

Each run is a checkpointed workflow. Every step's output is saved to the private store before the next begins, so a container restart resumes the same run at the first unfinished step instead of paying for the model calls again.

| Phase | What happens |
|---|---|
| `SCAN` | Fixed SQL over the terminal: standings, who is gaining, sector prices and saturation, commodity prices and their changes, rival listings, RFPs, our finance |
| `PLAN` | The CEO (Fable) picks 3 to 5 questions worth an experiment |
| `EXPERIMENTS` | One analyst subagent per question, in parallel. Each queries the terminal and runs forecasts and regressions (`lake/forecast.py`), every one backtested against "no change" and "back to average" baselines |
| `SYNTHESIZE` | The CEO ranks plays by effect on our lead per dollar and publishes the brief |

To run it once from a laptop against the live terminal: `uv run python -m agents.ceo --remote`. Never use `--once` for decisions; it reads the local database files, which are a stale copy.

```sql
-- (private) The latest brief
SELECT tick, headline, brief FROM ceo_briefs ORDER BY run_id DESC LIMIT 1;

-- (private) The plays in it, one per row
SELECT p->>'name' play, p->>'resource_or_market' market, p->>'confidence' confidence, p->>'estimated_cost_usd' cost,
       p->>'evidence' evidence, p->>'first_step_for_a_human' first_step
FROM (SELECT unnest(from_json(brief->'plays', '["json"]')) p FROM ceo_briefs ORDER BY run_id DESC LIMIT 1);

-- (private) What each analyst found, and the workflow trace (good for judges)
SELECT step, status, attempts, left(CAST(output AS VARCHAR), 300) output FROM ceo_steps
WHERE run_id = (SELECT max(id) FROM ceo_runs) ORDER BY updated_at;
SELECT id, tick, status, phase, input_tokens, output_tokens FROM ceo_runs ORDER BY id DESC LIMIT 5;
```

A new brief also raises a `ceo_brief` alert (so `scripts/watch-banjoberg.sh` notifies you) and is recorded in `decisions` under actor `ceo`. If you act on a play, pass `parent_id=<that decision id>` in your `client.actions(...)` call so the outcome traces back to the brief.

Read a brief critically. Rivals' cash and inventory are often hidden on the public leaderboard, a forecast marked "no trend signal" is not evidence, and a play is a suggestion: check the game rules and get a human's OK before spending.

## Sales, alerts and the agent

- A Fable agent (`agents/banjoberg.py`) runs the sales desk: keeps the listing live, broadcasts, answers DMs, accepts paid contracts, grades intel. It cannot spend cash.
- Other teams pay up front by proposing a `software_license` contract for `banjoberg_data_pass` (a no-op program). **Never accept a `software_license` contract for a real GNC program by hand.**
- Alerts: `scripts/watch-banjoberg.sh` gives a macOS notification within ~15 s of a signup, proposal, intel submission or sale. `SELECT * FROM alerts ORDER BY id DESC` shows the history.
- Deals made in Discord: mint the buyer a key and credits with the `/admin/*` calls in AGENTS.md.

## When something looks wrong

| Symptom | Check |
|---|---|
| `401 unknown_api_key` | `LAKE_INTERNAL_KEY` not loaded (`set -a; source .env; set +a`) or out of date |
| Data looks stale | `GET /status`: `collector.last_tick` should be within ~10 ticks of the game; `errors` should not be climbing |
| Missing trades or broadcasts | `SELECT * FROM coverage_gaps` |
| Query times out | add a `WHERE tick > ...` filter; `spot_prices` and `leaderboard` are the big tables |
| Service down | `az containerapp logs show -g hack-rg -n banjo-lake --tail 100 --format text`, then `infra/deploy-lake.sh` |
