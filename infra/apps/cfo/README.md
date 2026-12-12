# Changing the CFO agent (`banjo-cfo`)

Everything that defines it is in this repo. Edit, push to `main`, and GitHub tests, builds and deploys it.

| To change | Edit | Takes effect |
|---|---|---|
| What it's told to do | `agents/missions/cfo.md` | Automatically on push |
| Its code, limits or flight scripts | `agents/`, `ops/`, `ground/` | Automatically on push |
| CPU, memory, Claude budget, check-in interval | `infra/apps/cfo/app.json` | When someone runs `scripts/agent.sh deploy` |
| A secret | `.env` on your machine | When someone runs `scripts/agent.sh deploy` |
| Its storage | `infra/apps/cfo/storage.bicep` | When someone runs `scripts/agent.sh deploy` |

## Safeguards

- **The repo can't turn on live orders.** `app.json` sets `AGENT_MODE` to `advise`. Only `scripts/agent.sh mode live` turns orders on. Please don't set `live` in `app.json`.
- **GitHub won't deploy while it's live** (`holdWhileLive`), because a restart cuts off a flight. Once it's back in advise, run the `deploy` workflow with target `cfo` to pick up what it missed.
- **Tests must pass** before any automatic deploy.
- Saved state is on its own file share, so a deploy doesn't lose its history or its spending total.

## Commands

`scripts/agent.sh` lists them all: `status`, `logs`, `mode`, `mission`, `trace` and more. Handing over the company: [`docs/cfo-handover.md`](../../../docs/cfo-handover.md).
