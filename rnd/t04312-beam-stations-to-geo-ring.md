# Point the next beam stations at geo_ring, not leo_return: about 2.9x the MWh per station, collision risk 4.8% instead of

> **Proposal only.** Written by the R&D agent (claude-opus-5-5 with claude-haiku-5-5 specialists) at tick 4312. Woken by: game plan, handoff or a mission file changed. No orders were sent; a human decides.

**Recommendation:** Hold the next six-station rocket to leo_return. Instead fly one ~$0.7M pilot: one heavy rocket carrying one or two Beam-O1 straight to geo_ring, and measure 20 ticks of output. If each station sells at least 3.5 MWh/tick (leo_return stations sell 1.84), send every later batch to geo_ring. A six-station batch there should add about +$3.7k/tick. The same batch at leo_return adds about +$1.3k/tick.

## Recommendation
Each new beam batch at `leo_return` now adds less: about **+$1,300/tick for $1.22M**, a payback of about 900 ticks. The spec says a transmitter at **`geo_ring` couples at 1.00**. At LEO it couples at **0.62 × eclipse flux**. Fly a cheap pilot to geo_ring before buying the next leo_return rocket.

| | leo_return batch (6 Beam-O1) | geo_ring batch (6 Beam-O1), estimate |
|---|---|---|
| MWh/tick per station | 1.84 measured (143 MWh ÷ 78 stations) | ~5.3 (est.) |
| Batch adds | ~11 MWh → **+$1.3k/tick** | ~32 MWh → **+$3.7k/tick** |
| Cost | $1.22M measured | ~$2.2–2.7M (est.: same kits plus 2–3 tankers for the extra Δv) |
| Payback | ~900 ticks | ~600–720 ticks |
| Debris / collision risk | 75% risk, 135+ of our assets in one orbit | 1.0 t, 4.8% |

The gains are from the demand_curve tool at tick 4312: our supply 143 MWh, world supply 393–419 MWh. **World supply went up 26 MWh within this one wake.** Rivals are adding fast, so each tick of delay lowers what any batch earns.

**Why ~5.3 MWh (estimate):** the transmitter is rated 420 kW and a tick is 8.64 h, so 3.63 MWh × 150% duty × coupling. At LEO that is 0.62 × ~0.6 flux, about 2.0 MWh, which matches our measured 1.84. At GEO it is 1.00 × ~0.97 sunlight, about 5.3 MWh. The spec does not state this formula. I built it from its parts, and it fits our LEO data.

**Worst case:** the station's own solar bus caps output and not the coupling. Then a GEO station sells perhaps 1.3x LEO, a GEO batch costs about twice as much, and per dollar it is worse than LEO. The pilot loses ~$0.7M less the 1.10x asset credit on the stations, about $0.4M net. The pilot exists to find out which case we are in.

**Growth and rivals:** beamed energy is a shared market. Every MWh we add lowers rivals' price too: +32 MWh cuts it from about $159 to $151 (−5%). Getting the same MWh from 6 stations instead of ~17 also leaves fewer of our assets in leo_return's debris.

## The pilot (orders: ken-scout to translate, needs Ken's OK)
1. $2,000 flight-stand run: heavy rocket (`ken_ascent_heavy_v2`) with 2× Beam-O1 (15.6 t), launch to `geo_ring`. If the burn fails, try 1× Beam-O1 (7.8 t). Our scout rocket kept 4.27 km/s after LEO with 13.1 t aboard. A Hohmann transfer from LEO to GEO needs about 3.9 km/s, but our Lambert solver says 5.41 km/s from leo_return (tick 4390, 9 h). **Unverified.** The stand run settles it.
2. If the stand passes, fly it the way `ops/tools/beam.py` does, with the destination set to `geo_ring`. Bind `ken_beam_v1` (150% duty) on deploy. GEO's ambient temperature is 195 K versus LEO's, so check temperature over the first 5 ticks.
3. Measure our beamed MWh before and after over 20 ticks. **Gate:** ≥3.5 MWh/tick per station → later batches go to geo_ring with tankers, sized from the measured Δv. Under 2.5 → go back to leo_return batches under the existing stop rule.

## Not changed / not worth spend
- **Starbound "passes us at tick 4797" is not income.** From tick 4238 to 4316 its NEV was flat ($22.80M to $22.66M). All of its growth is the $4M jumps that come with contract settlements, already flagged at tick 4255. No spending counters that. The action is the organizer question already in the plan.
- `sso_polar` (0.88 coupling) is unusable: 302 t debris, 100% collision risk. `meo_ring` is too far (8+ km/s).

## Unknowns (cheapest test)
- The exact MWh formula, and whether the solar bus caps output → the pilot itself (no stand test measures beamed power).
- Real Δv from Earth or leo_return to geo_ring → $2,000 flight stand.
- Whether Beam-O1 runs cold or hot at GEO → 5 ticks of telemetry after deploy.
- Repairs at GEO: none there. At 4.8% risk, run without repairs for the pilot. Add a fabricator kit only if we scale.

