# After GEO 505 failed: put the next $11M into compute groups, not GEO beams

> **Proposal only.** Written by the R&D agent (claude-opus-5-5 with claude-haiku-5-5 specialists) at tick 6098. Woken by: 4 new ledger finding(s) or decision(s). No orders were sent; a human decides.

**Recommendation:** Fly four-station Compute-High-1 groups (about $2.7M each, about +$3.9k/tick for the first, payback about 700 ticks) one after another: next to lunar_gateway (window depart 6258, 4.0 km/s), then eml4. Allow up to four groups (about $10.8M) while each measures at least +$2.5k/tick. Fly only ONE more GEO beam batch, using the 8 paid kits already on the pad. Beam supply rose from 207 to 355 MWh in 300 ticks, so a beam batch now adds only about +$2.6k/tick for about $3.2M.

## Recommendation
Compute groups now earn more per dollar than GEO beam batches. Fly compute groups back to back. Use one fuel stop at leo_return at a time.

| Option (estimates from the sim's price formula, tick 6098) | Cost | Added per tick | Payback | Rough value by 9,000 |
|---|---|---|---|---|
| **Compute group: 4 Compute-High-1, +35.6 units** | ~$2.7M (flight 507 total, receipts) | **~+$3.9k** (price $164 → $155) | ~700 ticks | ~$11M gross, 4x |
| GEO batch: 6 Beam-O1 from pad kits (kits already paid) | ~$3.2M (4 tankers + carrier, from 505/502) | ~+$2.6k (price $184 → $179) | ~1,230 ticks | ~$7M, 2.3x, before more rival growth |
| Four compute groups together (+142 units) | ~$10.8M | ~+$13.7k (price falls to about $135) | ~790 on average | still more than 3x |

- **Why the change:** world beam supply rose from 207 MWh (tick 5778) to 355 MWh (tick 6097). The price fell from $246 to $183. Compute supply also rose (412 → 482), but by less compared with its market.
- **Effect on rivals:** each compute group lowers the compute price about 5%. That cuts what every compute seller earns, very likely including Orbital Foundry (gaining $25k/tick over the last 100 ticks, against our $41k).
- **Cash:** $51.6M, so $41M sits above the $10M floor and earns nothing. Four groups leave about $40M.
- **Concentration:** eml4 already has 18 compute stations. Send the next group to `lunar_gateway`: our solver puts it at 4.00 km/s, against 4.08 to eml4, both departing 6258 with a 160 h flight. Include one repair station or 2 t of avionics there. Then alternate between the two sites.

## Orders (for banjo-cfo, same profile as flight 507)
1. Two fuel flights to leo_return storage (fly mission=fuel, each about 32 t LOX + 20 t LH2).
2. fly mission=carry: dest `lunar_gateway`, blueprints 4× `Compute-High-1` (or 3 plus one repair design), windows depart 6258 / tof 160 h. Re-solve with the server before committing; our solver has run about 20% low before.
3. Only one flight may refuel at leo_return at a time. Flight 505 failed while 507 drew on the same storage. Set each refuel quantity to what is in storage minus boil-off (about 0.8%/tick of LH2) minus a margin.
4. One later GEO batch with `GEO_REUSE=1` (geo.py now flies the 8 idle pad kits, kit-47389..47394, kit-43413/43414).

## Unknown / unverified
- **Our compute supply (190 units) is an estimate.** The gain per group scales with it. Test: our compute revenue divided by price, from Banjoberg. Cost $0.
- **Why the 505 refuel failed** is not stated in the ledger. Fuel contention with 507 is my guess. Test: the refuel receipt for asm-49660, ticks 5920 to 5980.
- **The 6 Beam-O1 kits left in leo_return storage (~$606k):** the spec says nothing on whether stored kits wear, and gives no order to load them onto a carrier (the delegate read `reference`/`schema`). `deploy_kit` would set them up at leo_return, where debris killed everything, so **don't deploy them there**. Leave them until a pickup is shown to work. A refused load order costs nothing.
- The lunar_gateway window is from our local solver only.

