# Ideas and open questions

Written by ken-scout at tick 2920 (1:04 PM) from the working session with Ken. **Nothing here is approved unless it says so.** Approved work is in [`GAME_PLAN.md`](../GAME_PLAN.md).

## What we are optimizing for

1. **The match score:** NEV when the match ends at about 6 PM.
2. **The judges:** they pick six finalists at 3 PM. There is no published rubric. The event page says "the swarm that gets the furthest wins", and lists launching, escaping orbit, returning safely and running an autonomous industry.

Our lead in the match is large, so judge preparation probably helps more than another compute group.

## Milestones the server records

| Milestone | Us | Plan |
|---|---|---|
| `earth_orbit_achieved` | Yes | Done |
| `mars_arrival_achieved` | No | Mars probe, approved and armed |
| `asteroid_landing_achieved` | No | Ryugu probe, approved and armed |
| `vacuum_shipyard_deployed` | No | John approved building one kit on Earth; flying it is not approved. [Memo](../rnd/t02503-vacuum-shipyard-at-leo-return.md) |
| Boosters recovered | 0 | [Memo](../rnd/t02669-booster-recovery-on-a-tanker-flig.md) |

## Ideas

| Idea | Status | Why | What is still unknown |
|---|---|---|---|
| **Mining pilot on the Ryugu flight** | Approved and armed | Proves mining, return and sale for about $0.9M extra. About breaks even at best | How much rare earth Ryugu holds, whether the mine can be set up there, the flight home |
| **Land a capsule before 3 PM** | Waiting for Ken | Ticks "return safely". We own two unused capsules, and one could ride on the Mars rocket. Estimated under $50,000 | The capsule has passed stand tests only. It has never flown |
| **Zero-g biopharma** | Later | Sells for $241,800/t, against $58,500/t for refined rare earths, and nobody sells it yet. Recipe: 0.25 t refined rare earths, 0.2 t silicon and 0.8 t water ice make 0.45 t | Earth won't sell the rare earths or the ice, so mining must work first. Needs a shipyard core in orbit |
| **Moon mine with a catapult** | Next, if Ryugu works | Heavy-rocket landing with 25 t passed one official test at (6, -23), one of the best ore sites we scanned: 4.4 m/s, 46 t of fuel (`ops/flight_sw/descent_moon_v1.py`) | Getting there costs about 5.1 km/s plus 2.3 km/s to land, so about four rocket launches and $3M or more (estimate). Needs a nuclear core for the 14-day nights. Product lands in lunar orbit and still needs a ride home |
| **More compute groups** | Paused by Ken | Each could still repay its cost over the rest of the match | The price fell from $440 to about $200 as rivals built. Measure group three first |
| **Run one mission as a Durable workflow** | Not started by ken-scout | Judges are told to look at Durable traces. It is the host's product | We need the Durable token from check-in |
| **Cut station power during solar flares** | Small fix | The event cookbook does this and our station code doesn't | Whether flares have cost us anything |

## Corrections worth remembering

- **$105,000/t is the platinum-group price.** Those metals need a metallic asteroid, which we can't reach.
- **Jupiter and the asteroid belt are out of reach** with one upper stage. An early estimate ignored the burns to escape Earth and to be captured on arrival. Fixed in `astro/lambert.py`.
- **A server restart can undo about 50 ticks.** At about tick 2702 it removed a rocket we had just launched and refunded it. Check that craft still exist after a restart.
- **Stored fuel boils away.** Hydrogen loses roughly 1% per tick in orbit, so order less than you delivered.
