# Game plan: Banjo Aeronautics

Updated at tick ~1895 (12:19 PM, December 12). For what has happened since, read [`ledger/`](ledger/). For setup and the rules agents follow, read [`AGENTS.md`](AGENTS.md).

> **We lost all 21 stations at `leo_freeflyer` at about tick 1870-1893.** Debris went from 3 t to over 150 t. The only repair station there ran out of battery, repairs stopped, and it failed too. **Don't launch anything to `leo_freeflyer`.**

**The plan in one line:** we still lead by five times, so stop paying to defend low orbit and rebuild our income where there is almost no debris.

## How we win

1. **The sim ranks teams by Net Economic Value (NEV) at match end.** That is cash, plus working equipment and stock, minus debt. Wrecked equipment is worth almost nothing.
2. **Judges pick six finalists from the floor at 3:00 PM.** They want live logs, local test runs, flight code and Durable traces. We found no published scoring rubric.

## Where we stand

| | |
|---|---|
| NEV | **$21.0M, rank 1.** Second place has $4.2M |
| Cash / debt | $19.0M / $0 |
| Income | About $18,000 per tick, down from $42,000 |
| Stations | 7: six at `leo_return`, one at `sel1_sentinel` (71% health, can't be repaired) |
| Compute price | About $430 per unit, up from about $220, because rivals lost stations too |
| Moon | `probe-12` is in lunar orbit and has scanned six sites |

## What we learned

- **Low orbit can't be defended cheaply.** From tick 1780 to 1851 we earned about $41,800 per tick and spent about $40,100.
- **One repair station per orbit is not enough.** Repairs are limited by its battery (90 kWh, up to 15 kWh per repair) as well as by parts and avionics.
- **Refuelling in orbit works.** Deliver oxygen and hydrogen as cargo, then refuel. Hydrogen boils off, so deliver it just before the burn.
- **Our burn estimates can be too low.** The Moon burn needed 5.1 km/s; we estimated 4.2. Carry spare fuel.

## Strategy

| Business | Decision |
|---|---|
| **Compute** | **Rebuild in clean orbits, starting with `eml4_shipyard`** (0.1 t of debris). High prices make this worth more than before. Start with one small group and check it earns before adding more |
| **Low orbit** | Keep the six `leo_return` stations while repairs cost less than they earn. Add nothing there |
| **Moon mining** | Rare earths graded up to 0.97x, water ice up to 1.66x near the south pole. **Work out what a grade means in tonnes before designing a mine** |
| **Biopharma, beamed energy** | Need refined rare metals, which Earth won't sell. They follow mining |
| **Banjoberg** | Keep running. First sale made. Good for the demo |

## Objectives

### 1. Rebuild income in a clean orbit (now)
- [ ] First group at `eml4_shipyard`: two compute stations and one repair station. Needs one carrier rocket and about two fuel rockets, roughly $2.6M
- [ ] Two repair stations in every orbit that holds more than a few stations
- [ ] Keep no more than half the fleet in one orbit

### 2. Decide on a mine
- [x] Reach the Moon and scan six sites
- [ ] Turn the grades into expected tonnes and dollars per tick
- [ ] Price a first mine, including landing, power and transport

### 3. Be ready for judges (by 2:30 PM, tick ~5,050)
- [ ] Move the recorder and repair watcher to Azure, so a closed laptop can't stop us
- [ ] Have the swarm choose and fly one full mission with no human input, and save the trace
- [ ] Put up one status page: NEV over time, fleet health, latest decision and why
- [ ] Rehearse the story, including the loss: what failed, how we found the cause, what we changed

### 4. Finish strong (3:00 PM to match end, about 6:00 PM)
- [ ] Stay online through the 4:30 PM finals
- [ ] Stop buying anything that cannot pay back before tick 10,080
- [ ] Sell finished goods before the final tick

## Spending rules

- Keep at least $500k in reserve. Don't borrow while we have spare cash.
- Put no more than a quarter of our cash into anything unproven.
- Bid on contracts only when our cost is under 65% of the payout.

**Before any new kind of mission, answer all of these:**

1. Will the server sell us every ingredient? Test with a tiny order. The price list shows goods that are not for sale.
2. Can it be built on Earth? Buy the new part first and the rocket second.
3. Is there an affordable departure window?
4. Has each step worked once? If not, what do we lose if it fails?
5. Does it pay back in time at today's price, or tell us something worth the cost?

Skipping this put about $788k on the pad for biopharma that we couldn't make.

**Before any rescue or resupply flight:** it must save more than it costs, and you must know which limit is failing: parts, avionics, or repair-station power.

## Rules for flying

| Orbit | Debris at tick ~1893 | Use |
|---|---|---|
| `leo_freeflyer` | 116 t | **Do not use** |
| `leo_return` | 14 t, with spikes to 80 t or more | Short stops only. No new stations |
| `meo_ring` | 0.7 t | Clean, but costly to reach |
| `eml4_shipyard`, `sel1_sentinel` | 0.1 t or less | Best for new stations |

- Check debris right before every launch. It can rise 80 t in one tick.
- Use `ken_compute_v3` for every station. The older v2 cost us about $680,000 in a solar storm.
- Burn windows can be one tick wide (2.5 seconds). Have fuel in place at least 10 ticks early, because weather can hold a launch.
- Load and test all code before launch. An order is done only when its `action_receipt` says `ok: true`.
- Only one agent sends launch and buying orders. Right now that is `ken-scout`, which also runs the one repair watcher. Read the ledger before acting, and log every action after.

## Who owns what

Put your name on one.

| Area | Work | Owner |
|---|---|---|
| Fleet | Repairs, spare parts, station health | |
| Moon | Scans, mine design, landing code | |
| Flight | Clean-orbit transfers, better rocket, capsule tests | |
| Strategy | Payback checks, prices, contracts, watching Bluehats | John (R&D agent: `agents/rnd.py`, memos in `rnd/`) |
| Infra | Recorder and repairs on Azure, status page | |
| Agents | CFO agent, Durable traces, hands-off mission | |
