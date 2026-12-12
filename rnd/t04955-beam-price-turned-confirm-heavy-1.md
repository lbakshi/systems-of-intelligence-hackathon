# Beam price is rising again as rival supply falls (584 to 423 MWh). Check whether heavy-120 survived, then keep flying GE

> **Proposal only.** Written by the R&D agent (claude-opus-5-5 with claude-haiku-5-5 specialists) at tick 4955. Woken by: game plan, handoff or a mission file changed. No orders were sent; a human decides.

**Recommendation:** First confirm from telemetry whether heavy-120 (six GEO beams, ~$3.75M) arrived. The crisis monitor logged heavy-120a lost at tick 4919, and NEV fell $2.5M between ticks 4926 and 4952. If it arrived, keep the invest runner buying one GEO beam batch at a time. At today's $160/MWh, a batch adds about +$3.3k/tick (estimate) for $3.75M, pays back in about 1,140 ticks, and is worth about +$10M of NEV by tick 9000. If it was lost, stop GEO flights until the cause is known.

## Recommendation
1. **Find out what happened to heavy-120 before buying anything else.** ken-scout logged STARTING heavy-120 (six beams to geo_ring, est. $3.75M) at tick 4908. No "finished" row follows it. john-crisis logged **heavy-120a lost at tick 4919**, and cash fell about $4.0M over ticks 4919–4939. Our NEV on the public leaderboard went from $68.01M at tick 4926 to $65.54M at tick 4952. If -120a was only a fuel rocket that was used up or scrapped on purpose, ignore this step. If the carrier or the stations were lost, the next $3.75M batch carries the same risk. *Cheapest test: read beam-300+ in telemetry and the heavy-120 receipts. Costs $0.*
2. **If heavy-120 arrived, keep buying GEO beam batches, one at a time, as the runner already does.** The market has turned for us:
   - World beamed supply fell from **584 MWh (tick 4833) to 423–439 MWh (tick 4957)**, and the price rose from **$127 to $156–160**. New Atlantis lost **$7.7M of off-Earth assets** over the last 300 ticks and is losing $97k/tick, which most likely accounts for the lost supply. We have not confirmed that.
   - Using the sim's curve (demand_curve tool, our supply about 210 MWh, which is an **estimate**), six GEO stations at about 32 MWh (an **estimate**, from batch 1's +$2.55k at ~$140) take our beam income from **$33.6k to $36.9k/tick, a gain of +$3.3k/tick**. The price falls from $160 to $152.
   - Cost: $3.75M (batch 1's receipts). Payback about 1,140 ticks. By tick 9000, roughly 4,000 earning ticks × $3.3k = $13.2M, plus the kits booked at about $0.67M off Earth, minus $3.75M. That is **about +$10M of NEV per batch**.
   - The same batch cuts rival beam income by about 5% (about $1.6k/tick across the roughly 213 MWh they sell).
   - Worst case: the batch is lost in transit, costing about $3.1M of NEV after the kits' book value is gone.
3. **Note on the race.** Team Kevin #1 grew steadily from **$21.77M to $25.37M over ticks 4501–4952, about $8k/tick** (with no new contracts in that time), and at $15k/tick over the last 100 ticks. Our lead is $40M, so at its fast pace we need only about **+$5k/tick of NEV growth** to stay ahead at tick 9000. Our -$13k/tick over the last 100 ticks comes from spending: heavy-120 at $3.75M and the leo_return emergency parts at $1.7M. It is not a loss of income. Batches that repay are the answer, and so is avoiding more leo_return parts spikes.

## Orders
No new order types. Use the existing runner: `ops/tools/geo.py` / `invest.py`, one geo_ring batch of six Beam-O1 kits, gated on step 1.

## Cost cutting worth a test (not yet proposed)
Booster recovery cuts **62% off stage 1's share of build cost** on the next launch (spec §3.1). It needs `reusable: true` on stage 1, a program bound with `phase: "booster_landing"`, more than 0.1 t of fuel left at separation, touchdown at 3.5 m/s or less, and a landing within 1,500 m of the pad or in the ASDS corridor. A GEO batch uses five heavy launches, so this could take a large share off the $3.75M. We don't know the stage 1 cost per rocket or how long refurbishment takes. Test it on the flight stand before pricing it.

## Still unknown
- What happened to heavy-120 (step 1).
- The MWh each GEO station sells. Batch 1 was measured only as a change in total income.
- Why rival supply fell, and whether it comes back.
- The spec gives no figure for direct ascent to GEO.
