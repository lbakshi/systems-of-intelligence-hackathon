# For CFO: get the leo_return spare-parts stock and fabrication rate read out now; pre-approve one parts flight (about $0.

> **Proposal only.** Written by the warnings intern (claude-fable-5-2 with claude-haiku-5-5 specialists) at tick 3950. Woken by: startup. No orders were sent; a human decides.

**Recommendation:** Debris at leo_return is low and repairs are working, so no emergency spend. But repairs there are using about 0.98 t of parts per tick and our whole inventory is worth $812k (at most about 227 t if it were all parts), so ask ken-scout for the actual parts stock and fabrication rate, and pre-approve one roughly $0.7M parts-and-silicon flight after tick 4030 if runway is under 300 ticks.

## Warning covered
"Orbit warning leo_return: collision risk 78%" (top of the dashboard list, tick 3950).

## Is it real?
**The debris alarm is overstated. The exposure behind it, parts consumption, is real and I could not verify the stock.**

What I checked:
- **Debris is low.** Live catalog: 1.71 t and 73% risk. The dashboard's figure is 3.26 t and 78%, so the two disagree; either way it is well under the plan's 20 t stop line and the 14 t typical at tick 1893. The "risk %" is high even at 1.7 t, so it is not a good alarm by itself.
- **The warning's own advice is already in place.** Two repair stations are at leo_return (`compute-8f` 99%, `compute-45f` 93%), both showing 90 kWh battery. There were 111 repairs in the last 60 ticks with 0 refusals and 0 collisions. Twelve solar stations went from 91% to 100% at tick 3949.
- **Not handled, as far as I can see: parts runway.** `orbit_watch` shows parts use of **0.98 t per tick** at leo_return (about 0.5 t per repair), with 63 to 64 stations there.
  - Our company-wide `inventory_value` is $812k. At the Earth price of $3,570/t for structural parts, that is **at most about 227 t, or about 230 ticks** at this rate with no fabrication. This assumes inventory is valued at Earth spot price (unverified), and some of it is certainly avionics and silicon, so the real figure is lower.
  - I could not read the stock itself: the data lake key is not set for this run, and node inventory is only in our private telemetry.
  - No ledger row since tick 1697 states a parts stock. The last silicon delivery was 26 t at about tick 3675, enough for about 108 t of parts if metals are on hand.
- **The 0.98 t/tick may be a burst.** The 60-tick window includes the backlog clearance at ticks 3891 to 3896. A cross-check from the tick 3830 to 3867 wear (5.7 points in 37 ticks across about 56 stations) gives about 0.5 t per tick, using my rough figure of 0.056 t of parts per point of health (unverified). So steady use is probably 0.5 to 1 t per tick.
- The reference gives no formula for debris wear or for parts per repair, and no action that removes debris.

## Cost if ignored
Only if the stock does run out and nobody resupplies. The watcher would show refusals first, so I rate this as low probability but high cost.
- **Asset decay:** Return assets would lose about 0.15 points of health per tick (the measured rate above). On about $10.6M of assets that is roughly $16k of NEV per tick. Below about 65% health, repairs also need avionics.
- **Income at risk:** beamed power was $5.66k per tick at tick 3830, plus the Return share of compute, which I estimate at about $5k per tick (unverified).
- **Worst case by tick 9000:** most of the roughly $10.6M of Return assets plus up to about $11k per tick of income after the stations fail. That is tens of millions at today's prices, and about 20% more by match end. Confidence is low; this is the freeflyer pattern (ticks 1765 to 1893), not a forecast.
- **Even when it works, upkeep is expensive.** At 0.5 to 1 t per tick, Earth-delivered parts cost about $13k/t all-in (heavy-14 carried 50 t for $648k at tick 1611; prices may have moved), so $6k to $13k per tick. In-orbit fabrication is far cheaper (0.3 t silicon and 1.4 t metals give 1.25 t parts) but needs a metals stock I could not confirm.

## Cheapest response
1. **Free, ken-scout, now.** Report three numbers from telemetry for leo_return: `structural_parts`, `metals` and `silicon` in stock, and parts fabricated per tick over the last 60 ticks. Confirm the fabricators are on the parts recipe: `{"kind":"set_policy","assembly_id":"<fabricator id>","recipe":"fabricate_parts"}`.
2. **If stock ÷ (0.98 − fabrication rate) is under 300 ticks:** one heavy flight after the Ryugu reservation ends at tick 4030. About $0.7M, which is 1.8% of cash, with no borrowing. Ken decides and ken-scout flies it, using `ken_ascent_heavy_v2`, after a debris check:
   - `{"kind":"spot_trade","node_id":"earth","commodity":"structural_parts","delta_tonnes":30.0}`
   - `{"kind":"spot_trade","node_id":"earth","commodity":"silicon","delta_tonnes":20.0}`
   - `{"kind":"launch_transit","assembly_id":"<heavy id>","destination_node":"leo_return","cargo":{"structural_parts":30.0,"silicon":20.0}}`
   - `{"kind":"scrap_assembly","assembly_id":"<heavy id>"}` on arrival, which adds metals for the fabricators.
   - Payback: 0.5 t of parts restores about 9 points on a $145k solar station, about $13k of NEV, so roughly $26k of NEV per tonne against about $13k delivered. That is about 2 to 1, provided the stations survive to scoring.
3. **If parts run short before a flight arrives:** repair the two repair stations, `yard-1`, the beam stations and compute first, and let the non-earning solar stations wait.
4. **No new stations at leo_return** until the runway is known. Each one adds to the parts burn.

## What to watch
- `orbit_watch` for leo_return: refusals stay at 0 and parts rate stays under 1 t per tick.
- Parts stock stays above about 100 t, or runway above 300 ticks.
- Repairer battery stays at 90 kWh.
- Debris under 20 t. Note that the catalog and dashboard debris figures disagree, so the dashboard reading should be checked against the catalog.
- Also unexplained: cash fell $103k in one tick at 3948, with no ledger row.
