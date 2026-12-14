# How we used the event cookbooks

For judges: what we took from each of the six [cookbooks](https://mntnview-hack.durableintel.com/cookbooks), where it is, how to check it, and what we changed after running it in the match.

**See it live**

- CFO status: https://banjo-cfo.redpebble-74d184a2.westus3.azurecontainerapps.io/status
- Every rocket's workflow, with the server packet that proved each step: `scripts/agent.sh workflows`
- Live logs: `scripts/agent.sh logs`

## The two-speed design (Hybrid Swarm cookbook)

```text
 SLOW: minutes        CFO (Claude Fable 5.2) decides, Sonnet 5.5 specialists research
                      writes to GAME_PLAN.md and the ledger on GitHub
                          ^ woken by alarms          | orders, within limits set in code
                          |                          v
 FAST: every tick     guard.py      repairs stations, keeps repair stations charged
 (2.5 s)              workflows.py  tracks every rocket, spots crashes and restarts
                      ops/tools     flight scripts that hit one-tick burn windows
                          ^
 SHARED STATE         ground/ingestor.py saves every stream packet to SQLite
```

The CFO can think for minutes while a station loses health every tick, so nothing urgent waits for a model. If Claude is down or over budget, the fast layer keeps going.

## Cookbook by cookbook

| Cookbook | What we built | Where | Check it |
|---|---|---|---|
| **Hybrid Swarm** | The two layers above. Rockets move through the cookbook's states, and only a server packet can move them. The CFO is woken by failed flights, surveys and new contracts | `agents/workflows.py`, `agents/guard.py`, `agents/agent.py` | `uv run --group dev pytest -q tests/test_workflows.py tests/test_handsoff.py` |
| **Stream Ingestor** | Packets keyed by `(stream_epoch, seq)`, new ticket per connection, gap backfill | `ground/ingestor.py`, `ground/db.py` | `uv run --group dev pytest -q tests/test_core.py` |
| **Azure Container Apps** | One pinned replica, secrets in Container Apps, public `/status` with the runbook's fields. Infrastructure is in Bicep | `infra/apps/cfo/`, `infra/app.bicep`, `scripts/agent.sh` | Open the status link |
| **Local RK4 and flight checks** | VM linter, 0.5 s simulator, wind and thrust sweep: 100 of 100 Starter Lifter runs reach orbit | `gnc/` | `uv run python -m gnc.sweep gnc/flight_sw/ascent_v1.py --seeds 100 --shear 0:30` |
| **Astrodynamics** | Launch azimuth and a Lambert search for departure windows. The CFO calls it as a tool | `astro/`, `agents/flights.py` | `uv run python -m astro.launch earth_uchinoura leo_return` |
| **Site FDIR** | The cookbook's priority order: latch-up, debris, heat, power. Runs on our compute stations | `ops/flight_sw/site_compute_v3.py` | `uv run python -m gnc.lint_vm ops/flight_sw/site_compute_v3.py step_site` |

## What the match taught us to add

- **Server restarts.** The game server has gone back in time four times. Two rockets in orbit vanished, and one we had scrapped came back. The workflows detect both from telemetry and tell the CFO. We replayed the whole recorded match to check this.
- **Launch code can break without changing.** The cookbook's ascent example reads `body_mu_m3_s2`. A server update stopped providing it, and `heavy-27` blew up on the pad. Before buying a rocket, the CFO's flight tool now checks every value our launch code reads against the live server.
- **The load follows the power.** The cookbook's station controller changes load in steps. Ours matches load to incoming power, because the station battery covers only about 4% of one tick.
- **Repairs need battery power.** We lost 21 stations after the only repair station in their orbit ran flat. The guard tops it up first.

## How it stays durable

- Every model turn, tool call, order and workflow change is saved to Azure Files before the next step.
- After a restart the CFO carries on at the same step. We redeployed it mid-task and it resumed with its history and spending intact.
- Each order keeps the same idempotency key on a retry, so a retry can't buy twice.
- A flight cut off by a restart is reported to the CFO and never repeated automatically.

## What isn't done

- **The hosted Durable Intelligence API isn't connected.** We have no token for it. The durable workflows here are our own code, following the cookbook's pattern. `/status` shows `"durable": false`.
- **The CFO doesn't send orders yet.** It advises: it edits the game plan and ledger. One agent on Ken's Mac sends all live orders until we [hand over](cfo-handover.md).
- **The flights in the workflow history up to the handover were flown by that agent.** The CFO tracked them and did not order them. History before the tracker went live comes from replaying our recorded packets through the same code.
