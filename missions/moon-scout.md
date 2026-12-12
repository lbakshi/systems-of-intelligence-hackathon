# Mission design: Moon scouting probe and debris tug

Designed at tick ~1200 (11:50 AM), with $4.8M cash and no one currently flying missions (see [`HANDOFF.md`](../HANDOFF.md)). **Approved by Ken. Bought at tick 1267 for $689,867; launches about tick 1616.** Live status is in [`ledger/ken-scout.md`](../ledger/ken-scout.md).

## Why

Compute income falls as rivals add supply. Rare metals and zero-g goods are empty markets, but the sim hides how rich each mining site is. This probe finds out before we pay for a mine.

One rocket carries two identical probes. One stays at `leo_return` to test whether it clears debris, which jumped to 18 t there. The other goes to the Moon.

## The probes

| | |
|---|---|
| Parts | `frame_orbital` with `sensor_suite`, `comms_relay`, `solar_array`, `radiator` |
| Mass | 6.55 t each |
| Power | Makes about 72 kW on average, uses about 22 kW |
| Heat | Estimated 271 to 280 K (safe range 238 to 345 K). Without the radiator it would overheat at about 430 K |
| Onboard code | [`site_probe_v1.py`](../ops/flight_sw/site_probe_v1.py) |
| Rocket | Banjo-Heavy-A with its proven launch code |
| Destination | `llo_depot`, 100 km above the Moon |
| Cost | About $681,000: rocket $290k, fuel $226k, two probes $166k. That is about 18 ticks of income |

The same parts may also clean up debris. The sim's catalog says craft with a sensor and a relay "clear 0.08t/tick LEO debris". We have not tested that.

## Departure windows

Carrying both probes to low orbit leaves the rocket 4.27 km/s for the Moon trip. These windows keep 0.15 km/s spare and use the worse of two estimates. For our `sel1_sentinel` trip, the same solver came out 4% above what the server charged.

| Depart at tick | Pacific time, about | Flight time | Needs |
|---|---|---|---|
| **1626** | **12:07 PM** | **21 ticks** | **4.02 km/s** |
| 1746 | 12:12 PM | 16 ticks | 4.02 km/s |

Run `scout.py plan` again before launch. Each window is one tick wide. If the Moon burn is missed, the probe stays in low orbit and can try again only while the rocket still has fuel.

## Pre-mission checklist

| Question | Answer |
|---|---|
| Will the server sell us everything? | Fuel: yes, bought many times. Probe parts: should be, not yet tried |
| Can it be built on Earth? | Probably. A refused build costs nothing, so test this first |
| Is there an affordable window? | Yes |
| Has each step worked once? | Launch: yes. **Moon transfer, probe and scanning: no** |
| Does it pay back? | Not by itself. It decides whether a mine is worth building |

**One answer is still "no".** A separate trial would cost about $380k and some of the time advantage, so this flight is the trial. If the Moon half fails, we lose about $600k and still have the debris test.

## Plan

1. **Build.** The script buys the two probes first and stops if the server refuses them, before any rocket is bought.
2. **Launch** about 7 ticks before the window, only in clear weather.
3. **Moon burn first**, then start the low-orbit probe.
4. **Scan six sites**: north and south Procellarum, Mare Imbrium, Mare Tranquillitatis, Shackleton and South Pole-Aitken.
5. **Watch `leo_return` debris** for 100 ticks and compare with the rate before the probe arrived.
6. **Decide** using the table below.

## What the scans need to show

Estimated value per mining module per tick. It assumes output is the module's 2.4 t rate times the site's richness, which is **not confirmed**. It uses full list prices and leaves out landers, power and transport. For comparison, the last eight compute stations added only about $440 per tick each.

| Rare-earth richness | Sold as refined rare | Made into biopharma |
|---|---|---|
| 0.4% (the docs' example) | $170 | $1,250 |
| 1% | $420 | $3,130 |
| 3% | $1,260 | $9,400 |
| 5% | $2,110 | $15,700 |

- **Below 0.4%:** don't mine the Moon.
- **0.4% to 3%:** only worth it as biopharma, which also needs lunar water ice. We already own the lab and two capsules.
- **Above 3%:** worth pricing a mine right away.

## Commands

```bash
uv run python ops/tools/scout.py plan 1600 2200      # free
BANJO_LIVE=1 uv run python ops/tools/scout.py build N
BANJO_LIVE=1 uv run python ops/tools/scout.py fly N 1626 176
BANJO_LIVE=1 uv run python ops/tools/scout.py scan N
```

The last three spend match cash and need a human's OK. On Ken's Mac, set `DB_PATH` and `ACT_LOCK` to the files in `../data/`, so this shares the live recorder and the order lock with the repair watcher.
