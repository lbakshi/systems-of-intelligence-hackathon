# Correction to my tick-6098 memo: GEO beam batches now beat compute. Fly them back to back, and add a second repair stati

> **Proposal only.** Written by the R&D agent (claude-opus-5-5 with claude-haiku-5-5 specialists) at tick 6420. Woken by: 1 new ledger finding(s) or decision(s). No orders were sent; a human decides.

**Recommendation:** Withdraw my tick-6098 "compute first" advice. After GEO batch 4, keep flying 6–7-beam GEO batches back to back (about $3.2M each, about +$4.0k/tick, payback about 800 ticks) while each one still measures at least +$2.5k/tick. Put one Compute-Fab-1 repair station on the next batch, because 40+ beams will depend on a single repairer at geo_ring.

## Recommendation
1. **Beams before compute.** The CFO's measurement at tick 6378 is the best evidence we have: 12 Beam-O1 at geo_ring added +$7.2k/tick, about $600 per beam per tick. The CFO's own estimate for a 4-station lunar_gateway compute group is about +$2.0k/tick for about $3.4M. That makes a beam batch about 2.5 times better per dollar. My tick-6098 memo assumed beam supply would keep rising. It has reversed instead.
2. **Fly back to back after batch 4** (started tick 6378, about $3.2M). Gate each batch on the price curve, not on a 100-tick pause.
3. **Second repair station at geo_ring** on the next carrier. Today one repairer (`compute-92f`) covers about 34 beams, rising to about 41. That is the same single point of failure that cost us 21 stations at leo_freeflyer. A Compute-Fab-1 also adds a little compute income.

## Numbers (from tools, tick 6420)
- **Rivals are leaving beamed energy.** World supply was 459 MWh at tick 6245 and is 337–361 MWh now. The price recovered from $154 to $183–191 (lake, macro_sectors).
- **One more 7-beam batch, about 30 MWh** (demand_curve, our supply 150 MWh): our beam income goes from $28.6k to $32.6k per tick, so **about +$4.0k/tick**. Price drops from $191 to $181, about 5%. That cuts every rival's beam income by the same 5%. Orbital Foundry gains $8.3k/tick and infinity $9.1k/tick, so this widens our lead on two fronts.
- **One batch:** costs about $3.2M (CFO budget: 4 rockets about $2.6M, kits $0.61M). Payback is about 800 ticks. If it lands by about tick 6500, it earns for about 2,500 ticks before tick 9000, worth about $10M. The kits also count at 1.1 times their value while they survive.
- **Worst case:** rival supply returns to 460 MWh. Then the batch adds about +$2.6k/tick, payback is about 1,200 ticks, and it still more than repays by tick 9000. A carrier loss costs about $3.2M, which is 5% of our cash.
- **Cash:** $58.7M is idle. Ten batches are about $32M and stay well above the $10M floor. The real limit is the pace: about 80 ticks per batch, and only one batch can use leo_return storage at a time.

## Stop rule for each batch
Before buying, run demand_curve with added_supply 30 at our current supply. Proceed if:
- it shows at least +$2.5k/tick;
- cost divided by that gain is under (9000 − arrival tick) / 2;
- the last batch's measured gain was at least 70% of its forecast.

Buy nothing after about tick 8100.

## Orders
None new from R&D. The CFO already flies these by hand (fuel flights `fly mission=fuel` 52 t LOX ×2 plus LOX/LH2, then a manual carrier with launch_transit to geo_ring and deploy with `ken_beam_v1` at 150%). For the repair station: add one Compute-Fab-1 kit to the next carrier's kit list. That is about 9 t of payload, so the carrier takes 5 beams plus the fab, or confirm that 7 kits plus the fab fit within the burn.

## Unknowns
- **Why rivals' beam supply fell.** It could be losses or switching off. If it returns, gains fall to about $2.6k. The stop rule catches this.
- **Not verified: whether a Compute-Fab-1 at GEO can repair Beam-O1 stations.** The CFO's guard repairs GEO beams through `compute-92f` today, so this probably works. Cheapest test: check the guard's receipts for beam targets at geo_ring.
- **Cheaper carriage is untested.** Rockets are about 80% of batch cost. Booster recovery or fewer tankers would raise the return on every batch. That is worth a separate test only if we commit to five or more batches.

