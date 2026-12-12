# Fix the Moon mine decision rule before the scout flies: biopharma needs an orbital shipyard, and refining keeps only 30%

> **Proposal only.** Written by the R&D agent (claude-opus-5-5 with claude-haiku-5-5 specialists) at tick 1355. Woken by: manual run. No orders were sent; a human decides.

**Recommendation:** Fly the Moon scout as planned (already paid, $690k). Before tick ~1650, replace the mine decision table in moon-scout.md with the corrected numbers below, and drop "biopharma using our lab" as the fallback for 0.4–3% richness: the live recipe says biopharma runs only on a shipyard_core in vacuum, not in a surface or pharma lab. Two free or near-free checks come before any mine spending.

## Recommendation
- **Keep the scout launch at about tick 1616.** It's already paid for and nothing below argues against it.
- **Replace the decision table in `missions/moon-scout.md`.** It overstates refined-rare value by about 1.8× because it ignores the refining loss, though richness × rate is still unconfirmed. It also assumes our `Pharma-Lab-1` can make biopharma, and the live recipes say it can't.
- **Spend nothing on a mine until checks A and B below are done.**

Separately, repairs have been off since tick 1302 (more than 50 ticks). Up to then, every station reached 89% every 70 to 80 ticks and was repaired. Restarting the watcher is still the most urgent ops item. It is already in HANDOFF.md and I'm not repeating it here.

## What the live catalog says (read at tick 1355)
| Fact | Source | Effect |
|---|---|---|
| `refine_rare_earths`: 1.6 t rare_earths → 0.48 t refined_rare + 0.3 t metals, on a `processor` | recipes | Only 30% of mined rare earths becomes refined_rare |
| `zero_g_biopharma`: 0.25 refined_rare + 0.2 silicon + 0.8 water_ice → 0.45 t, **"Orbital Shipyard Only"**, needs a `shipyard_core`, vibration-sensitive | recipes | Can't be made on the Moon. Needs a shipyard core in orbit plus water ice brought up |
| `shipyard_core`: $52k, 4.2 t, 24 kW. `frame_shipyard`: $95k, 14 t, vacuum only | modules | Cheap on paper. Whether Earth will build it is **unverified** (the beaming station was refused for "needs an orbital shipyard") |
| Excavator (`extractor`): $20k, 2.5 t, 2.4 t/tick, 28 kW. Refinery (`processor`): $27k, 3.2 t, 64 kW. Rover chassis $24k. Static pad frame $18k | modules | Mine hardware is cheap. **The cost is in landing and getting the product back** |
| Rare metals: $105,000/t, 175 t/tick of demand, 0 supply | macro | Even small output is worth a lot |

## Corrected value per excavator per tick (estimate)
Inputs: output = 2.4 t × richness (**unverified**, same assumption as before), 30% refining yield, today's list prices, with landing, power and transport left out.

| Richness | Refined rare (t) | Sold as refined rare at $105k | As biopharma at $175k (needs a shipyard and ice) |
|---|---|---|---|
| 0.4% | 0.0029 | $300 | $910 |
| 1% | 0.0072 | $760 | $2,270 |
| 3% | 0.0216 | $2,270 | $6,800 |
| 5% | 0.036 | $3,780 | $11,300 |

For scale, each of the last eight compute stations added about $440/tick for roughly $360k. A $20k excavator beats that even at 0.4%, *if* landing and return are affordable. So **the decision should depend on the delivered cost per tonne (landing plus return), not only on richness.** The old cut-off of "below 0.4%, don't mine" may throw away a good business.

## Checks to run before any mine spending
- **A. What does the `rare_metals` export accept: refined_rare or raw rare_earths, and at which hub?** This is free: an ops agent reads the economy docs or `catalog:economy`. If raw ore sells, we skip the 70% refining loss.
- **B. Will Earth build a `shipyard_core` kit, and what is in `Pharma-Lab-1`?** First read the registered design (free). Then try one `shipyard_core` build. If it's refused, it costs nothing. If it's accepted, it costs about $52k and we need a shipyard anyway.
- **C. Can we land at all?** No lander frame is listed. Rovers deploy only on a surface (the kit-5r refusal). We need the descent Δv from `llo_depot` and a rocket that can deliver about 10 t to the surface. This is free to check: run the solver plus the physics docs.

## Checklist before any new kind of mission (a mine)
1. **Will the server sell every ingredient?** Mine hardware: unknown. Water ice and refined rare: Earth refuses (tick 885). The shipyard core is untested (check B).
2. **Can it be built on Earth?** Excavator, refinery and pad are listed with import costs, but none has been built yet. Build one kit first.
3. **Is there an affordable window?** For the scout, yes (ticks 1626 and 1746). For landing a 10 t payload, unknown (check C).
4. **Has each step worked once?** None of these has: Moon transfer, scan, landing, extraction, refining, return.
5. **Does it pay back?** On paper, yes, by a wide margin, if delivery cost per tonne is reasonable. We can't judge that until A and C are done.

## Still unknown
- Whether output really equals rate × richness. The physics catalog has `prospect_ticks_per_level: 6`, which suggests richness is revealed gradually. The spec doesn't say what a scan cell contains.
- The descent Δv and the cost of a lander.
- Spare-parts stock at each orbit (last counted at tick 871).

