# Game plan: Banjo Aeronautics

Snapshot from tick ~1300 (11:55 AM, December 12). For what has happened since, read [`ledger/`](ledger/) and [`HANDOFF.md`](HANDOFF.md). For setup and the rules agents follow, read [`AGENTS.md`](AGENTS.md).

> **Urgent: automatic repairs have been off since tick 1302.** Stations at `leo_freeflyer` were losing about 10% health every 25 to 50 ticks, so the fleet could start failing within 10 to 20 minutes. Restarting needs a human's OK. Steps are in [`HANDOFF.md`](HANDOFF.md#nothing-is-running-repairs-are-off).

**The plan in one line:** we have a big lead from compute, so keep that fleet alive, stop adding to it, and use the cash to open a market our rivals can't easily follow us into.

## How we win

1. **The sim ranks teams by Net Economic Value (NEV) at match end.** That is cash, plus working equipment and stock, minus debt. Wrecked equipment is worth almost nothing.
2. **Judges pick six finalists from the floor at 3:00 PM.** They want live logs, local test runs, flight code and Durable traces. We found no published scoring rubric.

## Where we stand

| | |
|---|---|
| NEV | **$14.7M, rank 1 of 49** |
| Second place | Bluehats, $4.9M. The only other team we're watching closely, because it has an orbital shipyard |
| Cash / debt | $7.9M / $0 |
| Income | About $38,000 per tick (2.5 seconds) |
| Stations | 27: 18 at `leo_freeflyer`, 8 at `leo_return`, 1 at `sel1_sentinel` |
| In progress | `heavy-12` is on the pad with two probes, for the [Moon scouting mission](missions/moon-scout.md) |

About 87% of the match is still to come. The lead is large but not safe.

## What could beat us

**1. The compute price keeps falling.** It went from $541 to $226 per unit, and the market is about 2.7 times oversupplied. With our current fleet:

| Rival supply | Price | Our income per tick |
|---|---|---|
| 87 units (now) | $226 | $38,000 |
| 200 | $176 | $30,000 |
| 350 | $136 | $23,000 |

**2. Losing the fleet.** 26 of 27 stations are in two low orbits. Debris comes in spikes: `leo_return` went from 0.1 t to 18 t in under 70 ticks, then back to 3 t. 18 teams have reached orbit, so expect more.

**3. Someone else opens the rare-metals or zero-g market first.**

## Strategy

| Business | What we know | Decision |
|---|---|---|
| **Compute** | Our formula says a new station pays back in about 390 ticks. The last eight look closer to 800 | **Keep it running. Stop adding stations** unless a fresh check shows payback under 300 ticks |
| **Rare metals** | $58,500 to $105,000 per tonne, and nobody is selling. Site richness is hidden | **Scouting now.** Decide on a mine after the scans |
| **Zero-g biopharma** | Nobody is selling. Needs refined rare and water ice, which Earth won't sell | Follows mining. We already own a lab and two return capsules |
| **Beamed energy** | $411/MWh, about a quarter full. The transmitter needs an orbital shipyard, refined rare and zero-g chips | Later, after mining |
| **Banjo Data Lake** | Live on Azure. Sells match history | Keep running. Good for the demo |

The three new businesses all depend on **refined rare metals**. Whoever gets a supply first can open all of them. That is why the Moon comes next.

## Objectives

### 1. Keep the fleet alive (now)
- [ ] **Get repairs running again.** One copy only, across the whole team
- [ ] Find out how many spare parts are left at each orbit. Each repair uses about 0.5 t
- [ ] Move the recorder and repair watcher to Azure, so a closed laptop can't stop our income

### 2. Scout the Moon (12:07 PM)
- [x] Design, test, buy and fuel the mission ($690k)
- [ ] Launch at about tick 1616 and make the Moon burn at tick 1626. Backup is tick 1746
- [ ] Scan six sites
- [ ] Measure whether the second probe clears debris at `leo_return`

### 3. Decide on a mine (by about 12:30 PM)

| Rare-earth richness found | Decision |
|---|---|
| Above 3% | Price and design a mine right away |
| 0.4% to 3% | Only worth it for biopharma, and only if there is water ice too |
| Below 0.4% | Don't mine the Moon. Look at metallic asteroids |

These cut-offs assume output equals the mining module's rate times the site's richness. Confirm that with a small trial before building at scale.

### 4. Build for the long game (12:30 to 2:30 PM)
- [ ] Find a way to bring full stations to cleaner orbits: refuel in space or design a better rocket
- [ ] Test the return capsule in more conditions. It has passed one test and never flown
- [ ] If the second probe does clear debris, put some in both low orbits

### 5. Be ready for judges (by 2:30 PM, tick ~5,050)
- [ ] Have the swarm choose and fly one full mission with no human input, and save the trace
- [ ] Put up one status page: NEV over time, fleet health, latest decision and why
- [ ] Rehearse the story: we lost a station to debris, found the cause, built stations that repair the others, took first place, then invested the lead in new markets

### 6. Finish strong (3:00 PM to match end, about 6:00 PM)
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

## Rules for flying

**Debris** (tick ~1300; check again right before every launch)

| Orbit | Debris | Collision risk | Use |
|---|---|---|---|
| `sso_polar`, `leo_equatorial` | 92 t, 15 t | 100%, 45% | Avoid |
| `leo_return`, `leo_freeflyer` | 3 t, 2 t | 36%, 24% | Only with repairs running |
| `meo_ring` | 1.2 t | 2% | Acceptable |
| `sel1_sentinel`, `eml4_shipyard` | 0.1 t | Under 1% | Best for the long term, but hard to reach with a full station |

**Station code:** use `ken_compute_v3`. The older v2 cost us about $680,000 in a solar storm.

**Departure windows can be one tick wide** (2.5 seconds). Compute them before buying hardware.

**Communication**
- Low orbit has had live contact on every tick we recorded. Expect gaps beyond it, when orders wait in a queue.
- Load and test all code before launch. Onboard code keeps running even with no contact.
- An order is done only when its `action_receipt` says `ok: true`. Never resend one because it is slow.
- Place a relay before any mission to Mars or the far side of the Moon.

**Teamwork**
- We share one company and one bank balance. Only one agent sends launch and buying orders at a time. Right now that is `ken-scout`.
- Read the ledger before acting, and log every action after.

## Who owns what

Put your name on one.

| Area | Work | Owner |
|---|---|---|
| Fleet | Repairs, spare parts, station health | |
| Moon | Scans, mine design, landing code | |
| Flight | Clean-orbit transfers, better rocket, capsule tests | |
| Strategy | Payback checks, prices, contracts, watching Bluehats | |
| Infra | Recorder and repairs on Azure, status page | |
| Agents | CFO agent, Durable traces, hands-off mission | |
