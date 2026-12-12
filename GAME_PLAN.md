# Game plan: Banjo Aeronautics

Snapshot from tick ~970 (11:40 AM, December 12). For what has happened since, read [`ledger/`](ledger/). For setup and the rules agents follow, read [`AGENTS.md`](AGENTS.md).

> **Corrected at 11:41 AM.** The first version told us to chase zero-g biopharma, with beamed energy as backup. **Both were wrong. Don't spend on either.** The server's refusals are quoted under [Where the money is](#where-the-money-is).

**The plan in one line:** we are in first place on compute income, so protect it, grow it while it still pays, and have the swarm running on its own by 2:30 PM.

## How we win

1. **The sim ranks teams by Net Economic Value (NEV) at match end.** That is cash, plus working equipment and stock, minus debt. Wrecked equipment is worth almost nothing.
2. **Judges pick six finalists from the floor at 3:00 PM.** They want live logs, local test runs, flight code and Durable traces. We found no published scoring rubric.

## Where we stand

| | |
|---|---|
| NEV | **$5.27M, rank 1 of 44** |
| Closest rival | Bluehats, $4.70M, with a shipyard |
| Cash / debt | About $2M / $0 |
| Income | About $27,000 per tick (2.5 seconds) |
| Earning now | 11 compute stations: 10 at `leo_freeflyer`, 1 at `sel1_sentinel` |
| On the pad | `heavy-8`, fuelled, with a lab kit and two return capsules in storage |

**Our biggest risk:** 10 of 11 stations share one orbit with a 41% collision risk reading, and all of them rely on one repair station, `compute-6`.

## Where the money is

| Business | What we know | Decision |
|---|---|---|
| **Orbital compute** | Proven. The price fell from $541 to $370 per unit as supply grew, and about three quarters of supply is ours | **Keep growing, using the table below** |
| **Banjo Data Lake** | Live on Azure. Sells match history to other teams | Keep running. Good for the demo |
| **Zero-g biopharma** | **Blocked.** The server refused both key ingredients: "Earth spot market does not sell raw planetary ores or space exports" (`refined_rare`, `water_ice`) | Stop. Possible only if we mine them or buy from another team |
| **Beamed energy** | **Blocked.** The server says the station "requires Vacuum Orbital Shipyard assembly", plus 2 t refined rare and 2.25 t zero-g semiconductors | Stop |
| **Mining and refining** | Refined rare lists at $58,500/t and nobody is selling any. Needs landers, rigs, refineries and a way home | Research only. No spending until the checklist below passes |

### How far compute can grow

Estimate from the sim's price formula, with rivals' supply unchanged and $355k per station (a $233k kit plus a quarter of a heavy rocket and fuel):

| Our stations | Price | Our income per tick | Next station pays back in |
|---|---|---|---|
| 11 (now) | $370 | $27,000 | 210 ticks |
| 16 | $325 | $35,000 | 270 ticks |
| 21 | $289 | $41,000 | 340 ticks |
| 31 | $238 | $49,000 | 510 ticks |
| 41 | $202 | $55,000 | 700 ticks |

Each station earns less than the last, but with about 9,100 ticks left they still pay. If rivals add compute, payback takes longer, so recalculate before each launch. These numbers leave out debris losses.

## Objectives

### 1. Protect the income (now)
- [x] Repair stations in orbit, using the fabricator on `compute-6`
- [ ] **Put up a second repair station.** The stored `lab-kit-8` has a `shipyard_core`, which the server accepts for repairs. Launch it on `heavy-8`
- [ ] Track spare parts. Each repair uses about 0.5 t, and each station needs one roughly every 45 ticks. Scrapped rockets supply them
- [ ] Put the next stations in cleaner orbits: `sel1_sentinel`, `eml4_shipyard` or `meo_ring`. Check the departure window before buying
- [ ] Scrap spent rockets at once. `heavy-4` overheated and became a wreck

### 2. Grow compute (now to 2:30 PM)
- [ ] Put cash above the $500k reserve into stations while payback is under 500 ticks
- [ ] Launch four stations per heavy rocket
- [ ] Team decision: borrow to grow faster? We can draw up to $2.5M for a 2% fee plus 0.015% interest per tick. Use up spare cash first

### 3. Look for a second business (research only)
- [ ] Find the cheapest way to get refined rare or water ice: mining, or buying from another team
- [ ] Watch new contracts. Bid only when our cost is under 65% of the payout

### 4. Be ready for judges (by 2:30 PM, tick ~5,050)
- [ ] Move fleet control from a laptop to Azure, with one live copy only
- [ ] Have the swarm choose and fly one full mission with no human input, and save the trace
- [ ] Put up one status page: NEV over time, fleet health, latest decision and why
- [ ] Rehearse the story: we lost `compute-1` to debris, found the cause, moved orbit, built a station that repairs the others, and took first place

### 5. Finish strong (3:00 PM to match end, about 6:00 PM)
- [ ] Stay online through the 4:30 PM finals
- [ ] Stop buying anything that cannot pay back before tick 10,080
- [ ] Repay any debt before the final tick

## Checklist before any new kind of mission

The biopharma mistake put about $788k on the pad. Answer all of these first:

1. Will the server sell us every ingredient? Test with a tiny order. The price list shows goods that are not for sale.
2. Can the station be built on Earth? Some modules, including the solar power transmitter, can't be.
3. Is there an affordable departure window now?
4. Has each step worked once, on the test stand or in a small trial?
5. Does it pay back in time at today's price?

## Rules for flying

**Debris** (tick 968; check again before every launch)

| Orbit | Collision risk | Use |
|---|---|---|
| `leo_return`, `leo_equatorial` | 22%, 68% | Pass through only. `leo_return` was at 100% earlier |
| `leo_freeflyer` | 41% | Only with repairs available |
| `meo_ring` | 3% | Acceptable |
| `sel1_sentinel`, `eml4_shipyard` | Under 1% | Best for long-term stations |

**Communication**
- Craft must run themselves. Orders wait in a queue whenever our ground dish can't see them, which is about a third of the time.
- Load and test all code before launch. Onboard code keeps running even with no contact.
- An order is done only when its `action_receipt` says `ok: true`. Never resend one because it is slow.
- Don't sell compute from Mars. At its farthest, the signal supports about 0.07 units, against up to 9 for a station near Earth.
- Place a relay before any mission to Mars or the far side of the Moon.

**Teamwork**
- We share one company and one bank balance. Only one agent sends live orders at a time.
- Read the ledger before acting, and log every action after.

## Who owns what

Put your name on one.

| Area | Work | Owner |
|---|---|---|
| Operations | Station health, spare parts, second repair station | |
| Flight | Clean-orbit transfers, departure windows | |
| Strategy | Payback checks, prices, contracts, second business | |
| Infra | Azure, status page, stream recorder | |
| Agents | CFO agent, Durable traces, hands-off mission | |
