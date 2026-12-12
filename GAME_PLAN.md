# Game plan: Banjo Aeronautics

Snapshot from tick 824 (11:34 AM, December 12). For what has happened since, read [`ledger/`](ledger/). For setup and the rules agents follow, read [`AGENTS.md`](AGENTS.md).

**The plan in one line:** use compute income to prove a second business, zero-g biopharma, then scale whichever pays better, with the swarm running on its own by 2:30 PM.

## How we win

1. **The sim ranks teams by Net Economic Value (NEV) at match end.** That is cash, plus working equipment and stock, minus debt. Wrecked equipment is worth almost nothing.
2. **Judges pick six finalists from the floor at 3:00 PM.** They want live logs, local test runs, flight code and Durable traces. We found no published scoring rubric.

We need a high NEV by 3:00 PM, and a swarm that is visibly earning it without us.

## Where we stand

| | |
|---|---|
| NEV | $3.43M, rank 37 of 44 |
| Teams tied at the top | $4.16M. They have not flown or spent anything |
| Cash / debt | $1.75M / $0 |
| Income | About $14,000 per tick (2.5 seconds) |
| Earning now | Six compute stations at `leo_freeflyer`, all above 95% health at tick 820 |
| Next to arrive | `heavy-4`, carrying a station to `sel1_sentinel`, due at tick 824 |

At this income we pass every idle team at about tick 880, as long as we don't spend heavily first.

## Where the money is

| Business | What we know | Decision |
|---|---|---|
| **Orbital compute** | Proven. The price fell from $541 to $451 per unit in 70 ticks as supply grew. The market is 58% full, and more than half of that is ours | Keep growing, but each new station now earns less and lowers the price for our others |
| **Zero-g biopharma** | **Unproven.** About $16k of inputs makes 0.45 t, worth about $109k at the base price. No team had sold any zero-g goods at tick 819 | Test now. Largest upside |
| **Beamed energy** | $458/MWh, and the market is 7% full | Backup if biopharma fails |
| **Banjo Data Lake** | Already live on Azure. Sells match history to other teams | Keep running. Good for the demo |
| **Mining** | High prices, but needs landers and refineries | Not now |

## Objectives

### 1. Keep the income safe (ongoing)
- [x] Repair stations in orbit, using the fabricator on `compute-6`
- [ ] Keep enough spare parts at `leo_freeflyer`. Every repair uses some
- [ ] Deploy the `heavy-4` station and compare its income and wear with low orbit
- [ ] Put later long-term stations in clean orbits

### 2. Prove biopharma (first sale by 12:30 PM, tick ~2,170)
- [ ] Design a station with a `shipyard_core`. The recipe needs one; a fabricator will not do
- [ ] Write reentry code and test it locally
- [ ] Design a heat-shielded return capsule, 14 t or less at landing if it uses only parachutes
- [ ] Fly a small batch: 2.5 t refined rare, 2 t silicon, 8 t water ice. Expected output is 4.5 t, worth about $1M, from about $160k of inputs. Station, capsule and launch cost extra
- [ ] Sell it on Earth and record the real price

Still unknown: how fast a station produces, whether dodging debris interrupts it, and whether our reentry works.

**Decision at tick 2,000 (about 12:23 PM):** if there is no product yet, move to compute in clean orbits plus beamed energy.

### 3. Scale what works (12:30 to 2:30 PM)
- [ ] Put most spare cash into the business with the fastest payback at live prices
- [ ] Send several payloads on each launch
- [ ] Keep $500k in reserve. Borrow only to grow something already proven
- [ ] Bid on contracts only when our cost is under 65% of the payout

### 4. Be ready for judges (by 2:30 PM, tick ~5,050)
- [ ] Move fleet control from a laptop to Azure, with one live copy only
- [ ] Have the swarm choose and fly one full mission with no human input, and save the trace
- [ ] Put up one status page: NEV over time, fleet health, latest decision and why
- [ ] Rehearse the story: we lost `compute-1` to debris, found the cause, changed orbit, and built a station that repairs the others

### 5. Finish strong (3:00 PM to match end, about 6:00 PM)
- [ ] Stay online through the 4:30 PM finals
- [ ] Stop buying anything that cannot pay back before tick 10,080
- [ ] Sell finished goods and repay any debt before the final tick

## Rules for flying

**Debris** (tick 749; check again before every launch)

| Orbit | Collision risk | Use |
|---|---|---|
| `leo_return`, `sso_polar` | 100% | Pass through only |
| `leo_freeflyer` | 24% | Only with repairs available |
| `meo_ring` | 4% | Acceptable |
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
| Flight | Reentry code, capsule, high-orbit transfers | |
| Operations | Station health, parts, launches | |
| Strategy | Biopharma station, prices, contracts | |
| Infra | Azure, status page, stream recorder | |
| Agents | CFO agent, Durable traces, hands-off mission | |
