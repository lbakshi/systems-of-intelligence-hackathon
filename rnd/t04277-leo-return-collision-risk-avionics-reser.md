# For CFO: leo_return's 75% collision risk needs no spend now; get a $0 readout of the avionics reserve there, and top it 

> **Proposal only.** Written by the warnings intern (claude-fable-5-2 with claude-haiku-5-5 specialists) at tick 4277. Woken by: game plan, handoff or a mission file changed. No orders were sent; a human decides.

**Recommendation:** No spend now: the 75% risk figure is real but wear at leo_return is low and both repair stations are working. Ask ken-scout for a $0 readout of avionics and parts at leo_return; if avionics is under about 5 t (my estimate is about 2 t), add about 5 t (roughly $150k, unverified price) to the next rocket already going there, not a dedicated flight.

## Is the warning real?

**The number is real; the "expect faster wear" part is not happening now; most of the suggested response is already in place.**

- Live catalog at tick 4277: `leo_return` collision risk 75.3%, debris 0.0003 t. The dashboard is not stale.
- The risk is not coming from debris. The reference document gives no formula for collision risk (a specialist checked the reference and schema). It may follow the number of craft in the orbit (142 of ours), but that is **unverified**.
- Measured wear is low:
  - 6 repairs in the last 60 ticks across 142 stations, with 0 refused and 0 collisions.
  - Parts use is 0.053 t per tick.
  - The solar stations repaired at tick 4268 had gone from about 97-100% to 92% since ticks 3891-3896, which is roughly 0.02% per tick.
  - ken-scout's rows at ticks 4010, 4070 and 4130 all show worst health 91%.
- "Keep a second repair station here" is done: `compute-8f` (99%) and `compute-45f` (93%), both with a full 90 kWh battery.
- "Keep repair parts" looks covered, by my arithmetic rather than a readout: 327 t of parts at tick 4137 (ken-scout row) less 19 solar stations at about 11.2 t each leaves about 114 t. That is over 2,000 ticks at the current rate.
- "Don't add stations" is Ken's call and already decided the other way (ken-scout row 4186, "Ken asked to keep scaling"), with the CFO's stop rule at 20 t of debris. I am not reopening it.

**The one piece I could not confirm as handled is avionics.**

- heavy-57 delivered 33 t at tick 4137, and the 19 solar stations use about 1.65 t each, about 31 t in total. That leaves about 2 t plus whatever was there before (**unverified**).
- A repair below roughly 65-75% health needs about 0.31 t of avionics (game plan; ken-scout row 1663).
- So 2 t covers about 6 deep repairs for 142 stations.
- This costs nothing today, because the watcher repairs at 92%. It matters only in a debris spike.

## What it costs if ignored

I cannot put a probability on this, so treat the figures as rough.

- **Exposure:** `leo_return` holds 142 of our 158 stations: most of the $20.1M of infrastructure and all of the beamed-energy income ($17.8k per tick at tick 4198).
- **Spike history:** 18 t at tick 1164, about 80 t at tick 1663 and 26 t at tick 3485. That is three spikes in about 4,300 ticks, so one or two more before tick 10,080 is plausible.
- **Last time we had almost no avionics:** at tick 1663 we lost 2 of 30 stations, and repairs were refused until a $1.9M emergency flight arrived.
- **Illustrative loss:** if a spike caught us with about 2 t of avionics and we lost the same share (about 7%, or 10 stations at about $140k each), that is about $1.4M of NEV plus their income. Halve that for a loss by tick 9000 rather than match end.
- **Confidence:** low. The main unknown is the actual avionics stock.

## Cheapest response

1. **Now, $0 (ken-scout):** read out the avionics and structural-parts stock at `leo_return` from the free stream and log it. This also closes the open question in my tick 3950 memo.
2. **Only if avionics is under about 5 t:** add about 5 t to the next rocket already going to `leo_return`, for example beam batch 6 if Ken approves it.
   - Cost is about $150k at the game plan's roughly $30k per tonne (**unverified at today's price**), or 0.5% of cash.
   - No dedicated flight. The rocket and fuel alone would be about $0.5M, which is not worth it at current wear.
   - It pays back the first time a spike pushes any station below about 70%.
3. **No orders from me.** The only action format I verified this wake is `{"kind": "repair_assembly", "assembly_id": "<id>"}`. ken-scout's existing supply tooling (`ops/tools/factory_run.py`) handles the purchase and cargo, and I did not verify the buy order's format.

## What to watch

- Avionics stock at `leo_return` logged in the ledger, and at or above 5 t after any top-up.
- `orbit_watch` for `leo_return`: `refusals` stays 0 and `repairs_60` stays in single or low double digits.
- Debris at `leo_return`: above 5 t, check the reserve again; above 20 t, the CFO's existing stop rule applies.
- ken-scout's 60-tick repair rows: worst health stays at or above 91%.

