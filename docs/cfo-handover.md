# Running the CFO live

The CFO runs on Azure (`banjo-cfo` in `hack-rg`), on its own or beside the other agents. It coordinates with them through `GAME_PLAN.md`, the ledgers and `AGENTS.md`. How to change it: [`infra/apps/cfo/README.md`](../infra/apps/cfo/README.md).

## Turn orders on or off

```bash
scripts/agent.sh mode live
```
```bash
scripts/agent.sh mode advise
```
Either one restarts it, which cuts off a flight of its own, so check `flight` first:
```bash
scripts/agent.sh status
```
Within about two minutes of going live, `order_check` should be `ok`. That's one free order, sent twice, which proves orders arrive and can't run twice.

## Working beside other agents

- **Repairs:** its guard stands by while another repair watcher is working, and takes over about 30 seconds after that one stops.
- **Orders:** it reads the plan and every ledger each cycle. If a teammate has logged something new since, its next order is held once so it can reconsider.
- **Rockets:** its flights are numbered from `heavy-501`, so they can't clash with numbers other agents plan.

## What it does alone

| Part | Job | Speed |
|---|---|---|
| Guard (plain code) | Repairs stations, keeps repair stations charged, raises alarms. Keeps working if Claude is down or the budget runs out | Every tick |
| CFO (Fable 5.2) | Decides what to buy, build, fly and give up on. Keeps the plan and ledger current | Minutes |
| Specialists (Sonnet 5.5) | Research. Can't send orders | Minutes |
| Flight scripts (`ops/tools`) | Launches, refuelling and one-tick burns | Exact tick |

## Limits in code (`agents/orders.py`)

- No order may take our cash below $10M. Below that, free orders and repairs still work, but supply flights are refused too.
- At most $8M goes into one order or flight.
- At most a quarter of our cash goes into one order or flight, and at most a quarter in any 240 ticks (10 minutes).
- No borrowing while we have spare cash. Nothing is given to other companies.
- No rocket is bought if the server has stopped providing a value our launch code reads. That mistake cost us heavy-27.
- No spending when our live feed is more than 60 seconds old.
- Real Claude spend stops at $490. The guard keeps repairing after that.

## What it can't do

- **Fly a new kind of mission at exact timing.** It has five flights: supplies to low orbit, beam stations to `leo_return` or `geo_ring`, fuel to `leo_return`, and stations to a clean orbit. Mining or landing needs a new script from us.
- **Carry on a flight after a restart.** It is told the flight was cut off and has to recover the craft by hand. Don't deploy during a flight.

## First trial, tick ~2931 to ~2970

The CFO was live for about three minutes and sent no orders, so it has still never sent a real one. Ken ended it. It had started live with no memory of its advisory work and spent the time on research. Fixed since: it now carries its last advisory note into live, waits for its first events before starting, and checks the order path first.
