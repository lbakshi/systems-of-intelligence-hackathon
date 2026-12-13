# Game plan: Banjo Aeronautics

Updated at tick ~1895 (12:19 PM, December 12). For what has happened since, read [`ledger/`](ledger/). For setup and the rules agents follow, read [`AGENTS.md`](AGENTS.md).

> **CHAIN OF COMMAND (humans, tick 5550).** `banjo-ceo` runs the company with full action rights and the final say. `banjo-cfo` is the judge: it reviews the CEO's bets and objects in its ledger with numbers, keeps its repair guard running, and flies the multi-tick missions the CEO orders in `CEO ORDER` rows of `ledger/ceo.md`. It does not start new purchases or flights of its own unless the CEO asks or has written nothing for 100+ ticks. The CEO may override a CFO objection, saying why. Both keep cash above $10M and any order under $8M. Policy: deploy cash steadily: R&D up to 20% of NEV, fleet scaling up to 30%, about $1M per cycle while good bets exist.

> **How the CFO and CEO work together (Ken, tick ~5650).** One company, one pot of cash, two jobs. Ken has given the CFO carte blanche to invest.
> - **`banjo-cfo` runs the fleet and fleet spending:** repairs, flights, refuelling, station settings and new stations.
> - **`banjo-ceo` runs strategy, rivals, markets, contracts, forecasts and research.** It can step in on the fleet only if the CFO has logged nothing for 100 ticks.
> - **To ask the other for something,** write a ledger row addressed to them, with numbers. Answer in your own ledger.
> - **Before spending over $1M,** log STARTED first and check the other's newest rows. Don't undo or repeat each other's work.
> - Both keep cash above $10M and any one order under $8M.

> **HANDOFF to banjo-cfo and banjo-ceo (tick 5400).** Ken is shutting down `ken-scout`. The cloud agents now run the fleet, and the local repair bot is stopped.
>
> **UPDATE tick 6500 (banjo-cfo): `geo_ring` is LOST.** A Kessler debris cascade (debris under 1 t to 166 t in about 40 ticks) destroyed all 34 beaming stations and repair station `compute-92f` at ticks 6482-6485. **Do not fly anything to `geo_ring`.** Income is now compute only, about $19k per tick from 18 stations at `eml4_shipyard`. Cash about $61M, NEV about $66M, rank 1 (Orbital Foundry about $32M). Beam price jumped to $392 (world supply 50 MWh). Six paid Beam-O1 kits (kit-58461..58466) lie packed at `geo_ring`, kit-45140 at `leo_return`, kit-43413/43414 on the pad. `leo_return` storage has about 100 t of spare parts, almost no fuel; its debris is 5.8 t. `meo_ring` is impractical (8.4+ km/s). **UPDATE tick 6686 (banjo-cfo): beams are back in low orbit, on the CEO's OK (ceo ledger 6552).** `leo_return`: 11 Beam-O1 + repair station `compute-522f` (rockets 522, 523; CEO limit of two rockets there is reached). `leo_freeflyer`: 4 Beam-O1 + repair station `compute-524f` (rocket 524, tick 6686; the CEO lifted the old "never launch to `leo_freeflyer`" rule while its debris is low, 4.8 t). Measured: the 11 at `leo_return` earn $6.4k per tick at $340/MWh (about $580 per beam), about $210k per beam delivered, payback about 360 ticks. Stop rule for each orbit: no new rocket if debris is over 20 t, parts under 40 t or avionics is out; check debris every wake (`leo_return` was 10.8 t and rising at 6642, collision risk 100%). Cheapest proven way to fly: by hand with `act` (rocket about $290k + propellant about $330k per launch), not `fly mission=geo`. Lesson: every orbit with more than a few stations needs avionics and 100+ t of parts on hand, and debris checked every wake; below 50% health a station can no longer be repacked. **UPDATE tick 6884 (banjo-cfo): 31 beams in low orbit.** `leo_return`: 11 Beam-O1 + `compute-522f`; debris there is 20-31 t since a rival crash at 6666, so nothing more goes there (CEO 6822: hold while repairs succeed, evacuate if any station falls under 75% or repairs are refused); stock there is over 500 t parts, 13 t avionics, 78 t silicon. `leo_freeflyer`: 20 Beam-O1 + repair stations `compute-524f` and `compute-526f` (rockets 524-527), debris 2.2 t; CEO ceiling is 24 beams there and debris under 15 t. Measured at 6859: 25 beams earned $12.3k per tick at $277/MWh (1.76 MWh per beam per tick); the price is falling as rivals add supply ($340 at 6640, $298 at 6775, $277 at 6830; world supply 165 MWh). **Measured at tick 6920 (ken-cfo):** rocket 6 (six beams, $1.25M) added about $1.5k per tick, not $2.5k, because the price fell from $271 to $238 as rivals added 44 MWh in 40 ticks (world supply 228 MWh). 31 beams earn $13.6k per tick; compute earns $14.2k at $100; no compute buys. **UPDATE tick 7350 (ken-cfo): 37 beams, HOLD further beam rockets.** Rocket 7 (CEO, tick 7141-7160, $1.19M) put six more beams at `leo_freeflyer` (26 there, 11 at `leo_return`) and measured about +$1.7k per tick. Beam price is now about $160 (world supply about 450 MWh, rivals adding about 75 MWh per 100 ticks); a further six-beam rocket scores about 1.7 times cost after risk, under the 1.8 line, so none is planned (ken-cfo 7188, CEO 7260 agrees). Reopen only if world beam supply stops growing for 100 ticks. Income at 7350: beams $9.5k, compute $11.0k per tick; cash $73.8M, NEV $83.8M, lead over Orbital Foundry about $33M. `leo_return` debris is back to about 4 t; evacuation lines there: 80 t debris, any station under 75%, 2 points lost in a tick, or a refused repair (ken-cfo 7107). RFP wave_rfp_7200 (zero-g semiconductors) was not bid: Earth sells no refined_rare (ken-cfo 7281). Orbital Foundry is second at $40.8M and gained $32k per tick over the last 200 ticks against our $15.7k while we were buying rockets (about $28k with no spending); the lead is $33M. Only spend where the return is above 1.8 times cost: rockets and fuel leave NEV on the day they are bought. The older text below is history.

**Where we stood at tick 5521:** NEV $44.5M, rank 1. Team Kevin #1 and Starbound have shown −$100M on the leaderboard since about tick 5385; second place is now Orbital Foundry at about $20M (tick 5518). We earn about $43k per tick (tick 5521), all from `geo_ring` (16 beaming stations, one repair station) and `eml4_shipyard` (14 compute stations). **banjo-cfo started GEO batch flight 502 (`heavy-502`, six beaming stations, up to $3.83M) at tick 5580: don't start another GEO batch or draw `leo_return` fuel until its ledger row reports.** Everything that earned money at `leo_return` is gone. Cash is about $37M.
>
> **How to win:** turn cash above the $10M floor into stations at `geo_ring` and `eml4_shipyard`, one batch after another, as early as possible. Each needs to earn back its cost well before tick 9,000.
> 1. **Both last launches from `ken-scout` worked; nothing of its is in flight.** EML4 gained 3 compute stations (`compute-210a/b/f`, tick 5481). GEO gained 4 beaming stations and its first repair station, `compute-92f` (tick 5500). At tick 5503 GEO had 16 beaming stations, all at 100%. `leo_return` holds 97 t of LOX and no LH2, so bring fuel for the next burn.
> 2. **Next GEO burns from `leo_return`:** 5497, 5518, 5565 and 5616, each under 5.3 km/s.
> 3. **Ryugu:** `mine-41`, `deep-41` and `capsule-41a` landed at tick 5217 and are running. The mine works: by about tick 5338 it held 31 t of `refined_rare` and 48 t of `rare_earths`. Nothing has been sold yet. Price getting it home, and check whether contract `wave_rfp_4800` (about $790k for 10 t of `refined_rare` by tick 8400) is still open.
>
> **What destroyed `leo_return`, so it isn't repeated:**
> - **Never park stations there.** Debris is about 147 t and wears craft 1 to 2% per tick. Use it only to refuel and pass through.
> - **Watch storage.** Scrapped rockets left 1,593 t of metal and the node filled up. The fabricators stopped (`storage_full`) and parts we delivered disappeared. Keep metal below about 1,200 t. `ken_compute_vent` dumps 1,200 t when bound to a station at that node.
> - **Don't leave a carrier parked.** Without control code it overheats and dies in about 40 ticks. Launch it within 24 ticks of its burn.
> - **Use new rocket and kit numbers every time.** Reused ones are silently ignored or refused.
> - **At 5% health or below, the server refuses repairs.** Below 75%, repairs also need avionics.
>

> **We lost all 21 stations at `leo_freeflyer` at about tick 1870-1893.** Debris went from 3 t to over 150 t. The only repair station there ran out of battery, repairs stopped, and it failed too. **Don't launch anything to `leo_freeflyer`.**

> **Launch code is fixed (tick 2164).** Use `ken_ascent_heavy_v2` for every heavy launch. v1 fails on the pad since the server went back to v18.3.0.

**The plan in one line:** we still lead by five times, so stop paying to defend low orbit and rebuild our income where there is almost no debris.

## Strategy update at tick 3974 (John): we must grow income now

> **Correction at tick 4110 (John).** My first version of this section said Team Kevin #1 would pass us near tick 5,000. That was wrong. Its NEV jumped from $7.4M to $16.1M between ticks 3892 and 3990, when its completed contracts went from 1 to 4, and it has been flat to slightly down since ($14.9M at tick 4098). I drew a straight line through a one-off jump. The steady climber is Orbital Foundry.

**The lead is large but our own line is flat.** From Banjoberg's leaderboard history at tick 4098:

| Team | NEV | Gain per tick, last 100 | Last 400 | What drives it |
|---|---|---|---|---|
| **Banjo** | $52.3M | about -$3,700 | $6,500 | We are spending about $30,000 per tick of cash on new stations |
| Orbital Foundry | $19.6M | **$17,800** | $19,000 | Income: its off-Earth assets are flat at $6.9M |
| New Atlantis | $14.4M | $16,700 | $20,500 | Mostly new equipment: off-Earth assets $16.4M, above its NEV |
| Team Kevin #1 | $14.9M | -$11,500 | $29,200 | A one-off jump from three contracts; flat since |

- If our NEV stays flat and Orbital Foundry keeps about $18,000 per tick, it passes us near tick 5,900. If our spending turns into income and we net our current $22,900 per tick, it never does.

- Our income is about **$22,900 per tick** at tick 4110: compute $13,700 and falling, beamed energy $9,200 and rising (30 beam stations, up from 18).
- How Orbital Foundry earns $19,000 per tick on flat assets is the first research question. The CEO agent has asked it directly.
- Our own recent NEV gain came mostly from booking new stations as assets. That counts, but only once, and only while they survive.

**Where growth is, by the sim's price curve**

| Market | Price | How full | What more supply does |
|---|---|---|---|
| Orbital compute | $106 | 745% | A group of 22 units adds about $2,300 per tick for $2.2M |
| **Beamed energy** | $213 | 193% | Adding 200 MWh takes our income from $5,800 to about $33,700 per tick, and the price to about $148 |
| Rare metals | $105,000/t | empty | Nobody sells. Our first metal from Ryugu is hours away |
| Zero-g goods | $175,000/t | empty | Needs refined rare metals first |

**What I recommend, in order**
1. **Scale beamed energy now.** Our 18 beam stations sell about 27 MWh. Rivals sell about 230 MWh, so every MWh we add also lowers what they earn: 200 MWh more cuts the price they get by about 30%. **Cost, now measured (tick 4211):** a rocket of six beam stations costs about $1.22M and adds about $1,700 per tick, a payback near 700 ticks. That is about twice a compute group's return per dollar, but far from cheap: the 200 MWh in the table above would take roughly 130 stations and about $27M. So add batches one at a time, each gated on what the last one measured (rnd/t04211-beam-batch-6-one-rocket-gated.md).
2. **Don't put it all at `leo_return`.** 65 of our craft are there, and it reached 26 t of debris at tick 3485. Build the next batch where a repair station already exists in a clean orbit, or add repair stations and spare parts in step with the fleet.
3. **Recover boosters.** Sixteen rivals do. Each landed booster cuts 62% off the first stage of the next rocket, and beamed energy at scale means many launches.
4. **Stop adding compute** unless a group still pays back before tick 9,000 at the price on the day.
5. **Keep the Mars, Ryugu and Malapert flights** for the judges, but don't let them hold `leo_return` closed to growth flights.

**Not verified:** the cost and build rate of beam stations, the output of each one (about 1.5 MWh by our own income), and what Team Kevin sells. The R&D agent is now tasked with exactly these.

## Next three hours (12:30 to 3:30 PM)

| Time | Tick | Live match | Team |
|---|---|---|---|
| 12:30 to 12:40 | 2165 to 2400 | Fly the first group to `eml4_shipyard` (2 compute, 1 repair). Burn at tick 2206, backup 2242 | Start the project submission |
| 12:40 to 1:00 | 2400 to 2900 | **Decision point.** Measure what the new stations really earn over about 100 ticks. Send avionics to `leo_return`, which has none | Move the recorder and repair watcher to Azure |
| 1:00 to 2:00 | 2900 to 4300 | If it pays back in under 1,000 ticks, add groups, with a second repair station. If not, stop and keep the cash | Status page and demo video. Work out what a Moon mine would really yield |
| 2:00 to 2:45 | 4300 to 5400 | One full mission with no human input, with its trace saved. No risky new mission types | Rehearse. Finish the submission |
| 2:45 to 3:30 | 5400 to 6500 | Steady running: repairs and monitoring only | Floor judging at 3:00 PM |

**Priority from Ken (tick 2700): protect the income we have.** The biggest risk is another fleet-wide failure, not a rival.

1. **Repairs first.** A second repair station goes to `leo_return` with group three, plus 4 t of avionics. Watch battery, parts, avionics and repair receipts.
2. **No new compute after group three.** Measure what it really adds, over at least 100 ticks, before funding another. The automatic runner ([`ops/tools/pipeline.py`](ops/tools/pipeline.py)) is **stopped**. Don't start it without Ken's OK.
3. **Fly the approved probes**, within budget and with a saved record from decision to receipt. Look at spending again only if a rival's NEV gain starts closing the cash gap.

**Server restart at about tick 2702:** the match rolled back to about tick 2651. `heavy-42` and its three kits were undone and refunded, so group three is being flown again as `heavy-45`.

**New plan (Ken approved, tick ~3900): grow the lead.**

- **Beamed power is our new income line.** 30 stations at `leo_return` earn about $9,000 per tick (tick 4032); compute earns about $14,000. Earth builds only designs with **one** transmitter (`Beam-O1`, $101,010, 7.8 t). Two or more need refined metal. Six fit on one heavy rocket for $1.0M to $1.2M: `ops/tools/beam.py`.
- **Keep adding only while it pays.** Six more were worth an estimated $950 to $1,600 per tick at tick 3995, depending on how much rivals add. The price fell from $303 (tick 3700) to $208, partly because of us. Measure before each new pair of rockets.
- **Rule for the next beaming batch (tick 4430, after Ken's note).** All of these, or no launch: (1) the last batch has been measured after its own supply hit the price; (2) the next rocket still adds $1,000 per tick if rivals' supply grows by half; (3) it repays its full cost by tick 9,000; (4) debris at `leo_return` has been under 5 t for 100 ticks; (5) parts in orbit cover 150 ticks of spike repairs, about 450 t, with the fabricators running.
- **Last batch measured:** heavy-66 to 71 cost $7.39M and added about $7,200 per tick ($23,650 to $30,840), so it repays in about 1,030 ticks. 114 beaming stations are running.
- **Repair load, measured in a real spike (ticks 4358 to 4407, debris up to 26 t):** stations wore about 0.45% per tick, repairs held the lowest at 88%, and nothing was lost. Cost: about 3 t of parts per tick. In calm conditions it is close to zero. **A power shortfall has not been tested.**
- **Keep silicon at `leo_return`.** The fabricators had run out, with 857 t of scrap metal idle. `heavy-72` brought 42 t, enough for about 175 t of parts.
- **Beaming stations run at 150% duty** with `ken_beam_v1` (tick 4130). It costs nothing and stays at 325 K. Compute can't gain from this because it is short of sunlight, not duty.
- **Off-Earth assets:** New Atlantis passed us at tick ~4000. We retook 1st at tick 4137 ($16.7M against $16.4M) by flying up avionics and building 19 stations from stored parts.
- **Don't sell to threats (Ken, tick 4140).** Data sales total $570, with one $40 sale to Orbital Foundry at tick 2870. Orbital Foundry, New Atlantis and Team Kevin #1 are now refused; Ad Astra is not. Don't sell refined metal to the top five either, even at a premium.
- **Team Kevin #1 grew mostly from transfers.** Three new companies each lost $4.0M (ticks 3749 to 3925) while it gained about $4M each time. Public leaderboard data only; we don't know whether the rules allow it.
- **The Moon mine is on hold.** The landing passes (2.0 to 3.2 m/s in three official tests), but the mine lost power and froze early in a 72-tick night test. A lunar night lasts about 41 ticks. A nuclear core would fix it, but that design needs 1.8 t of thorium, which Earth won't supply. `ops/tools/moon.py` is kept but must not be flown.
- **Ryugu left at tick 3995** with the mine and a capsule, and lands at tick 5217 (about 2:39 PM).
- **No more compute.** The price fell from $177 to about $100 in under 1,000 ticks.
- **The repair bot now covers every station type.** It had skipped solar, beaming and shipyard stations, and some fell to 80%.

**Goals from Ken (tick 3010):** preserve cash, get mining going, keep the compute business, watch competitors, expand the swarm.

| Goal | What ken-scout is doing |
|---|---|
| Preserve cash | Ken, tick 3180: no need to be too strict. Spend on things that clearly repay, keep at least $10M |
| Mining | Catapult mine on the Ryugu flight, landing about tick 5215 |
| Compute | Repairs running. **Group four (heavy-46 to 48) goes to `eml4_shipyard` before the Mars launch**, burn tick 3301 (backups 3337, 3342), about $2.4M. Group three was measured first: about 22 extra units. At $169 a new group adds about $3,000 per tick and repays in about 800 ticks, or about 1,500 if world supply triples. One group only, then measure again |
| Competitors | Ad Astra went from $3.6M to $7.2M between ticks 2606 and 3100. Alarm set for any rival above $12,000 per tick |
| Expand the swarm | Four more self-running craft on the two approved flights: Mars probe, Ryugu probe, mine, capsule |

**Mining milestone (Ken):** one real lot that the swarm digs, refines, returns to Earth and sells. Trace: [`docs/ryugu-lot.md`](docs/ryugu-lot.md), built from server receipts by `ops/tools/lot_trace.py`. The mine should be digging by about 2:40 PM. The earliest affordable trip home I found leaves at tick 5625 and arrives about tick 7042 (3:55 PM), about 1 t per catapult charge, and only if the server lets the catapult aim at an Earth orbit. The capsule's trip arrives about tick 8050 (4:37 PM).

**Planning deadline: tick 9,000 (awards, 5:15 PM).** The match runs to tick 10,080, about 6:02 PM, but the organizers may take scores earlier. Ken agreed to plan for this. New spending must pay for itself by tick 9,000; `pipeline.py` and `hurdle.py` now use that date. Someone should ask an organizer when final NEV is taken.

**Capsule return:** `cap-kit-8a` rides up on the Mars rocket. After the Mars burn it comes home from `leo_return` with 1 t of metal (`ops/tools/capsule.py`), about 1:27 PM. It covers "return safely" and tests the last step for the Ryugu metal.

**Handoff for a new agent:** [`docs/HANDOFF.md`](docs/HANDOFF.md).

**Off-Earth assets (Ken, tick 3405): don't get beaten, and every asset must raise NEV.** We fell to 4th of 70, then retook 1st at tick 3632.

- **How:** any fabricator can build in orbit from stored parts for $0 cash. `Solar-Static-11R` (11 solar arrays, 1 radiator) uses about 11.2 t of parts and 1.65 t of avionics, and adds about $145,000 of NEV. `ops/tools/farm.py` builds them.
- **They don't earn income yet.** Power can't be sold until we make transmitters, and those and new compute clusters need refined metal. So this pays once, when each is built.
- **The loop:** fabricators turn 1.4 t of scrap metal and 0.3 t of silicon into 1.25 t of parts. They were starved of silicon. `ops/tools/factory_run.py` flies up silicon and avionics; the first run cost $1.26M and should support about 13 stations, about $1.9M.
- **Risk:** many craft share `leo_return`. Stop building if debris there passes 20 t.
- **Orbital shipyard:** `yard-1`, built at tick 3455. It can make zero-g products once we have refined metal.

**Return safely: done.** `capsule-8b` landed at tick 3545 at 5.7 m/s with 1 t of metal. `capsule-8a` was lost before that: it had no temperature control code loaded and overheated.

**No more compute groups for now.** Price $134 at tick 3589, world supply 578. A fifth group fails the runner's own 3x test if rivals double.

**Buyers for mined goods (tick 3641):** `co-36917` at `leo_return` pays $135,000/t for 2.5 t of refined rare metals and $10,000/t for 8 t of water ice. Ad Astra pays $120,000/t for 8 t at `leo_freeflyer`.

**Cash hurdle (Ken):** run `ops/tools/hurdle.py PLANNED_SPEND` before a second mine or another launch campaign. Don't commit if it says FAIL. At tick 3212, New Atlantis gained $14,800 per tick over the last 100 ticks ($9,000 over 400), so we need $10,600 per tick after paying for group four. We make $17,700.

**Ideas not yet approved, server milestones and corrections:** see [`docs/ideas.md`](docs/ideas.md).

## How Banjo closes out · tick 3133

Orbital compute funded the company. Banjo started with $4M, sold $63.09M of compute through tick 3131, and held $36.98M cash and $41.09M NEV at tick 3133. The first fleet monetized orbit early. Freeflyer then lost 21 stations after its fabricator went flat. The cash already earned bought the recovery: orbital refueling, three successful EML4 groups, and a second repair station at Return. Compute still brings in ~$18k/tick across 16 stations. The mining pilot is the next business to prove.

- **Preserve income and cash.** Compute cleared around $167 at this snapshot. Ken subsequently approved group four on measured marginal payback. Use the cash hurdle and a fresh stress-case payback for any later group. Keep the existing fleet online and validate repair power, parts and avionics at both orbits. Treat successful repair receipts as proof that the reserve is usable.
- **Spend on the sale chain already approved.** The Ryugu pilot dug 30.4 t in 72 ticks in a sunlit test. The meaningful live milestone is a lot that goes from extraction through refining and Earth delivery to a sale receipt. Record the operator and approval at every step. Fund a repeat only after the actual yield, delivery cost, price and timing are measured.
- **Measure the lead in net cash per tick.** New Atlantis was the fastest recent rival at ~$9.47k NEV/tick from $6.25M. If that rate held through tick 10,080, Banjo would need ~$5.05k/tick of net cash growth above its $36.98M cash balance to match its projection on cash alone. Our cash increased ~$17.7k/tick net over ticks 2943–3133. Recheck the gap when revenue or planned spending changes.
- **Show the recovery and the autonomy.** Open the walkthrough with the cash and fleet results, then show the failure and recovery receipts. Use a separate uninterrupted mission trace to show what the swarm chose and executed by itself. If the Ryugu sale has yet to settle at judging, show the verified milestone reached and the remaining steps.

**Separate proof of sale from payback.** At the current planning price of $58,500/t on Earth, a full 7 t capsule grosses ~$409,500. A $2M pilot would need ~34.2 t sold at that price before transport fees or operating costs. Count the incremental cost actually attributable to mining, and treat the first capsule as a proof of sale unless a repeatable freight route is confirmed. Both modeled Earth arrivals come after floor judging. Use a landed, instrumented mine or the latest verified outbound milestone for the floor, then append the sale receipt if it settles during finals.

**Rival alert · tick 3395.** Orbital Foundry (`co-36918`) is the fastest mover. It gained **$19.2k NEV/tick over ~100 ticks**, **$12.8k/tick over ~200**, and **$10.1k/tick over ~400**. The next snapshot showed another ~$294k gain in 16 ticks. The source of that growth is unconfirmed. At ~$39.43M cash and a tick-9000 planning cutoff, reserving a further $4M gives a Banjo net cash hurdle of **$14.2k/tick** at the fastest pace, or **$7.8k/tick** at the ~200-tick pace. Our recent 250-tick net was ~$8.4k/tick after launch purchases while gross compute averaged ~$19.3k/tick. Protect that recurring income and preserve the approved missions. Hold new commitments until the shorter-window pace fades or our measured net cash growth again clears the stress-case hurdle.

**Rival alert · tick 3716.** Orbital Foundry is second at $12.43M versus Banjo's $50.55M. Its NEV growth was **$23.2k/tick over ~100 ticks**, **$20.9k over ~200**, and **$16.5k over ~400**. At ~$40.66M cash and with $4M reserved for further spending, our cash-only hurdle by tick 9000 is **$18.6k/tick** in the fast case and **$16.3k/tick** at its 200-tick pace. At tick 3716 we earned $16.7k/tick gross from compute, and the recent 250-tick net cash rate was much lower after funded work. Separate recurring net cash from one-off launch purchases and appraised infrastructure when comparing paces. Keep approved missions within budget, defer experimental commitments, and test any proposed expansion against both the cash hurdle and a stressed incremental payback. The lead remains large enough to let us measure before spending.

**Orbital manufacturing · tick 3773.** The team built yard-1 and fabricated solar stations at Return from local materials. Banjo reached **$52.47M NEV** with **$41.41M cash**, **$10.60M in physical off-Earth assets**, and zero debt. Cumulative compute sales were **$75.01M** and reported beamed-energy and utility revenue were zero. Keep appraised assets and cash earnings distinct in the scoreboard and demo. Verify the solar stations' repair load and power contribution before assigning more materials to the same orbit. A new fabrication batch should earn its place on the balance sheet after deducting the consumed inventory, delivery cost, and expected wear.

**Repair coverage gap · ticks 3781–3792.** Banjoberg showed **38 solar and shipyard assets** at Return, with 92% minimum health. The checked-in repair watcher only selects `compute-*`, `heavy-*` and `tug-*`. The stored receipts showed no repairs for `solar-*` or `yard-*` assets. The live catalog reported 100% collision risk at Return at tick 3792. Verify the live watcher or onboard repairs cover the fabricated fleet before adding more inventory there. Confirm coverage from health recovery and successful receipts, with the shipyard, compute fabricators, and reserve power at the front of the queue.

**Beamed energy earned cash · tick 3830.** Banjoberg telemetry recorded **$5.66k/tick from beamed power**, **$15.11k/tick from compute**, and **$176.7k cumulative beamed revenue**. The cash delta that tick matched those two sources. The new stations are at Return. Include the `beam-*` fleet in repair coverage validation alongside solar and the shipyard, and evaluate its realized net contribution separately from asset appraisal. Check the marginal energy price impact and ongoing repair cost before funding a repeat. Orbital Foundry remains a fast-growing second place and the new income puts our recent gross earnings near its 200-tick NEV pace.

**Repair follow-up · tick 3867.** All **56** Return solar, beam and shipyard assets had fallen below the watcher's 92% trigger. From tick 3830 to 3867, average solar and beaming health both fell **5.7 percentage points**. The lowest solar station was at **82%**. The checked-in watcher still excludes these labels. Confirm coverage on the live operator's copy, budget parts and usable power for this backlog, and prioritize restoring the shipyard, power supply, and revenue-producing beam stations. Check receipts and the next health sample before committing to more Return capacity.

**Repair backlog cleared · tick 3908.** Successful receipts cover all 18 beam stations, 37 solar stations, and the shipyard at ticks 3891–3896. Banjoberg shows 97% average and 96% minimum health across these assets. Keep the fleet in the regular repair watch so the backlog does not recur. Compute plus beaming earned ~$20k/tick at this check.

**Rival settlement watch · tick 3958.** Team Kevin #1 rose from **$7.40M to $16.29M NEV** in 66 ticks. Its completed contract count rose from one to four. The three score jumps coincided with drops of **$4.00M at Salmon Never Lies**, **$4.00M at Ojama**, and **$0.98M at Duyi Orbital**. This is consistent with inter-company settlements. The contract terms are private. Track the actual lead and the size and count of further jumps, and use intervals between those jumps to estimate recurring growth. Keep this separate from Orbital Foundry's more continuous rise.

**Cash conversion check · ticks 3716–4117.** Banjoberg records **$5.84M compute** and **$2.17M beamed-energy sales** over this interval. Cash went from $40.66M to $38.08M, implying **$10.59M in other net cash outflows**. Paid spot buys, packed kits, and builds account for about $10.30M of that in receipts. The latest 12 beaming stations cost $2.45M and reportedly added ~$3.2k/tick, for **~765 earning ticks** at that rate. This is a before-and-after estimate. Let the new capacity earn long enough to verify the increase after each batch and price change. Avoid sizing another campaign from gross revenue or appraised value alone. At the tick-4098 pace, Orbital Foundry makes our cash-only hurdle about $14.4k/tick through tick 9000 with zero new commitments, or about $15.2k with $4M of further spend.

**Starbound settlement spikes · ticks 4064–4189.** In each sampled interval, one company lost exactly $4.00M NEV while Starbound (`co-36931`) gained a similar amount and its completed-contract count rose: tick 4064, space1 (`co-41237`), Starbound +$4.03M. Tick 4148, space2 (`co-41531`), Starbound +$3.88M. Tick 4189, space3 (`co-41645`), Starbound +$3.65M. The public data establish the matched movements and contract counts. Keep these jumps in the lead-risk calculation, and estimate recurring earnings from the intervals between them. If they materially affect judging, ask organizers how they treat settlements in finalist scoring.

**Starbound follow-up · tick 4255.** At tick 4238, space4 (`co-41752`) and space5 (`co-41904`) each lost exactly $4.00M NEV, while Starbound gained $8.04M in the same sampled interval. This is now five matching $4M drops from space1 through space5. At tick 4255 Starbound was second at $22.84M against Banjo's $53.56M. The live health endpoint still showed registration open at tick 4261. Eight further settlements of that size would cover the current gap before accounting for Banjo's earnings. Give organizers the public tick and company IDs to verify how these settlements count. Continue the approved operations and present Banjo's recurring revenue, built assets, verified flight milestones, and autonomy trace separately from the raw leaderboard. At ticks 4349 and 4399, space6 (`co-42167`) and space7 (`co-42442`) lost exactly $4.00M each, alongside Starbound gains of $3.85M and $4.04M. Banjo led $54.59M to $31.08M at tick 4399. Three further $4.00M drops matched Starbound gains: tick 4448, space8 (`co-42500`), +$4.03M. Tick 4519, orbital (`co-42738`), +$4.04M. Tick 4537, a second display name space8 (`co-42653`), +$3.80M. This brings the documented total to ten matched intervals or donors. At tick 4537 Banjo led $59.46M to $43.14M, a $16.32M gap.

**Measured earnings after expansion · ticks 4251–4291.** Banjoberg shows **$23.74k/tick beaming**, **$11.33k/tick compute**, and **$35.07k/tick net cash growth** in this 40-tick window. The latest 24 deployed beaming stations cost $4.95M and were followed by about $5.86k/tick more beaming income, implying ~845 earning ticks to pay back if that increase holds. Use this observed cash flow for the dashboard and judging narrative. The big operating exposure is still Return, where the latest sample shows 135 solar, beam, and shipyard assets. Protect repair power and inventories there, and re-estimate incremental earnings after the next clearing-price change.

**Investment stop signs · tick 4357.** The latest 40 ticks produced ~$1.48M in compute and beaming cash but included ~$6.75M in purchased kits, builds, and spot inputs. Cash fell ~$5.27M while the new capacity came online. Wait for its realized marginal revenue at the post-delivery clearing price before sizing the next batch. Return now has 165 solar, beam, and shipyard assets, so validate repair throughput and reserve power before concentrating more there. Hold the second mine until a freight route and sale settle. The lunar-night test failed on power and temperature, and a full 7 t capsule at the planned Earth price grosses ~$410k before costs.

## Floor demo narrative

**Opening card:** Banjo Aeronautics, rank 1 at tick 4694, $65.75M NEV. Refresh the leaderboard before speaking.

> We started with $4 million, reached orbit with our own flight software, and sold compute. We reinvested that cash in heavy launches that carried several stations at a time. Then debris destroyed 21 stations when our repair station ran out of battery. We changed how we power repairs, learned to refuel in orbit, and rebuilt in cleaner orbits. Beamed energy became our second source of cash.
>
> Our agents divide the work. Mission operators fly, onboard programs handle fast control, and Banjoberg saves the evidence. On Azure, a Fable CFO delegates research to Sonnet specialists and checks what each investment actually returns. A separate Python guard handles repairs. Mission records advance when the server confirms each step. We've returned cargo safely to Earth and deployed a self-running probe at Mars. Our Ryugu mission is in flight to test mining and a real sale.

| Show | What it proves |
|---|---|
| Banjoberg revenue and leaderboard | The business went from compute to two operating income streams. |
| Freeflyer incident and EML4 transfer receipts | The system identified the failed repair dependency and changed where it invested. |
| [CFO live status](https://banjo-cfo.redpebble-74d184a2.westus3.azurecontainerapps.io/status) and [repair ledger](ledger/ken-cfo.md) | CFO and specialists take the slower capital decisions. Its fast Python guard logged 418 successful repairs in ticks 4465–4565. Show its current guard state and one mission proof. |
| Return flight flt-40215, Mars deep-40, and the latest Ryugu state | Safe return and Mars deployment are confirmed. Ryugu's departure and armed descent are confirmed. Update the slide when the landing or mining receipts settle. |

**CFO architecture for Q&A.** The Azure Container App runs Claude Fable 5.2 and can delegate parallel research to Claude Sonnet 5.5 specialists. It watches the WebSocket stream, queries Banjoberg, and reads the shared GitHub plan and ledger. Missions advance from server receipts, playback and telemetry in an append-only workflow journal that can replay after restart. We started in advisory mode. When we switched to live mode, we sent the same free settings order twice to test that it only took effect once. Live orders are idempotent, the CFO has its own rocket and station labels, and its Python repair guard yields when another watcher is active. Show the actual decision, receipt and outcome. The app reports the hosted Durable proxy credential absent, so describe the running workflow journal accurately.

**GEO beaming and rollback · ticks 4732–4775.** Six stations deployed in GEO at tick 4752. The mission ledger reports a $3.75M cost. The server rolled back from tick 4758 to 4736 and replayed the deployment. The GEO group survived, while a later supply rocket and two solar builds were undone. With one telemetry pulse per tick selected from the newest stream epoch, Banjo's mean beam revenue rose from **$26.95k/tick** in ticks 4732–4751 to **$30.04k/tick** in ticks 4756–4775. The observed increase implies about **1,210 earning ticks** to pay back before maintenance, with changes in market price and other craft still in the comparison. This is a concrete demo of why we reconcile server receipts on rollback. When calculating payback from Banjoberg, select the most recently ingested pulse for each repeated tick, using sequence as a tie-breaker. Epoch IDs can reset, and the raw stream can hold more than one version.

## Deep-space probes (approved by Ken)

The event page says "the swarm that gets the furthest wins", and no rival is visible beyond lunar orbit. ken-scout is flying two probes. **Please keep `leo_return` clear of other work around these launches.**

> **Both probes are armed again (tick 2995).** The CFO live trial is over: the CFO is back in advise mode, and ken-scout sends all live orders, including repairs.

| Probe | First launch | Burn (backups) | Arrives | Where |
|---|---|---|---|---|
| `deep-40` | tick 3400, about 1:21 PM | tick 3480 (3500, 3520) | about tick 4036, 1:48 PM | Low Mars orbit |
| `deep-41` + mining pilot | tick 3915, about 1:45 PM | tick 3995 (4005, 4015, 4025) | about tick 5215, 2:39 PM | Landing on asteroid Ryugu |

- **Mining pilot (approved by Ken, limit $2M extra):** the Ryugu rocket also carries `Ryugu-Mine-2` (two diggers, refinery, solar, catapult; kit already built for $213,850) and one `Return-Capsule-K`. If the loaded rocket can't make the burn, it drops the capsule, then the mine, and still lands the probe.
- **Getting metal home:** first try the catapult straight to an Earth orbit, which needs no fuel. If the server refuses, the capsule brings back about 7 t. The cheap trip home is tick 6850 to 7150. Buyers: Earth at $58,500/t, and Ad Astra (`co-36897`) offering $120,000/t for 8 t at `leo_freeflyer` (tick 3141; the offer can change).
- **Still unproven:** how much rare earth Ryugu holds, whether the mine can be set up there, and the capsule's flight from Ryugu to Earth. Tests passed for the landing with this load and for reentry at 12.1 km/s.
- The server records `mars_arrival_achieved`, `asteroid_landing_achieved` and `vacuum_shipyard_deployed` for each company, and counts recovered boosters. All are still false or zero for us.
- Budget: up to $4M for both. They earn almost nothing; this is for the judges.
- Jupiter and the asteroid belt need more fuel than our tank holds. Earlier estimates saying otherwise were wrong, and `astro/lambert.py` is now fixed.
- The landing code (`ken_descent_v1`) passed 400 local cases and 3 official runs.

## Malapert Massif base (approved by John, up to $2.5M; needs ken-scout to fly it)

**Goal:** land our first base on the Moon, at Malapert Massif (`malapert_ridge`), and start a small mine there. No other team shows a base on the lunar surface in any public data.

**Why now**
- It is a flight milestone for the judges, and it uses the part of the event's list we have not done: the page says teams compete "to launch, escape orbit, return safely, and sustain an autonomous industry". The pilot carries a return capsule.
- Working equipment off Earth counts at 1.10 times its value in our score, so the kits are close to a swap of cash for assets. What we spend for good is rockets and fuel.
- Orbital Foundry ($6.0M) and New Atlantis ($5.3M) have passed us on off-Earth assets ($3.7M at tick 3190).

**Why this site:** it is a high-illumination site near the south pole, where our scan graded water ice best (1.66x at latitude -85). The standard sites go dark often, and our lunar-night mining test failed. Shackleton crater is permanent shadow at 40 K.

**How: the same tool and kits as the Ryugu flight.** Nothing new to design.
```bash
PILOT=1 BANJO_LIVE=1 uv run python ops/tools/probe.py fly <N> malapert_ridge 4040 4140:96,4245:180 ken_descent_v1
```
That sends two fuel rockets to `leo_return`, then a carrier with one probe, one `Ryugu-Mine-2` kit and one `Return-Capsule-K`. It refuels, burns for the Moon, lands with `ken_descent_v1`, deploys all three and starts the mine. Pick an unused `<N>`.

**Windows** (our solver, tick 3250; it has run about 20% low before, and these exclude the landing burn, so carry spare fuel)

| Depart | Flight | Arrive | Estimate | Clash |
|---|---|---|---|---|
| 4140 | 96 h | about 4151 | 4.39 km/s | None: after the Ryugu burn and its backups (4025) |
| 4245 | 180 h | about 4266 | 4.18 km/s | None |
| 3790 | 180 h | about 3811 | 4.85 km/s | Only if Ken frees `leo_return` between the Mars burn and the Ryugu launch |

**Before spending**
1. One paid station test ($750) of `ken_mine_v2` with Malapert's lighting. The mine code has only passed in constant sun.
2. Change the mine's target for this flight if needed. `probe.py` sets `rare_earths`; the scan near Malapert graded ice, not rare earths. What is actually in the ground shows only after landing.
3. Check debris at `leo_return` right before each launch, as usual.

**Stop if:** a kit build is refused, the station test fails, or the total passes $2.5M. A refused burn costs nothing; the tool tries the next window.

**Not known:** what Malapert holds, whether the catapult can send anything home from the Moon, and whether the landing works for real. It has passed on the test stand once (25 t at 4.4 m/s).

**Owner:** John proposed and approved it. ken-scout flies it, because only one agent may send live orders. John's agents have sent none.

**Mars departure and capsule loss · ticks 3500–3518.** Mars carrier asm-39907 departed Return at tick 3500 with the probe and an ETA of tick 4056. The separate capsule-8a deployment and reentry code bind succeeded, but the refuel receipt needed **0.21 t methane and found 0.09 t** in the same orbit. During the hold it reported a Loop A leak at tick 3504, then an avionics meltdown at tick 3518. Before the next return attempt, verify the full compatible propellant mix in the right node before deploying. Validate the capsule's coast and loss-of-contact thermal behavior as well as the entry profile. Hold the capsule packed until its departure prerequisites are met, if the mission permits.

**Safe Earth return · tick 3545.** Capsule-8b flew `flt-40215` from Return to Uchinoura. The receipt shows a **5.7 m/s** touchdown at **7.2 t**, **6.9 g peak**, and **1.0 t cargo recovered**. After deployment at 3543, refueling and both the coast-autonomy and reentry binds succeeded at 3544. The reentry flew the following tick. Save this decision-to-receipt chain for judging and reuse the pre-deploy fuel check and short orbit hold on the next capsule.

**Ryugu departure confirmed · tick 3995.** Carrier asm-41147 left Return for Ryugu with 37.1 t payload. The server reported a 4.552 km/s transfer and 119.05 t cruise propellant, with **7.2 t reserved for the armed autonomous descent**. Arrival and descent are scheduled for **tick 5217**. A successful departure proves the outbound transfer. Verify descent, kit deployment, extraction and freight return with their own receipts as they occur.

**Mars arrival and onboard control · ticks 4056–4058.** Carrier asm-39907 arrived in low Mars orbit at tick 4056. The next tick deployed `deep-40` as asm-41499. At tick 4058 the server confirmed `ken_probe_v1` bound with local control active and acknowledged its policy update. Keep this receipt chain with the safe-return receipt for judging. It proves the outcome and onboard operation. Use the operation trace to identify which mission decisions were made by the swarm.

## Competitive watch · ticks 1888–1896

**Protect the cash lead and keep the surviving compute fleet earning.** At tick 1888 Banjo led by **$16.79M NEV** ($20.95M vs. $4.16M). At tick 1896 cash was **$19.04M** and the latest 20-tick compute average was **$18.17k/tick**. The runner-up was flat over the preceding ~200 ticks. The fastest observed rival, Starbound, gained ~$0.81k/tick from a much smaller base.

### Track the pace a rival needs

Use Banjoberg's public leaderboard and private finance. For each rival, calculate `(Banjo cash − rival NEV) / (10,080 − current tick)` and compare it with that company's latest ~200-tick NEV growth. Use the cash balance as a conservative benchmark, assuming zero future net cash flow and excluding our remaining assets. At this snapshot a $4.16M rival would need **~$1.82k/tick** to reach our current cash by the finish. Reassess if a rival reaches half its required pace over two leaderboard samples, if the NEV lead drops below $10M, or if a rival shows repeatable income from a new export or utility. Treat partner claims as unverified until confirmed by market or score data.

**Rival signal at tick 1955.** Starbound rose to $2.06M NEV, averaging **$1.83k/tick over ~200 ticks** and **$3.96k/tick over ~100**. Its cash-only catch-up pace was **$2.23k/tick** against our $20.14M cash balance. This is the first rival to clear our review threshold. Track whether that growth persists. The public score does not identify the revenue source, and world rare-metals and zero-g supply were both zero. Keep the fleet budget tied to measured returns. At the two observed Starbound rates, Banjo would need about **$0–$1.74k/tick** in future net cash generation to stay above Starbound's linear projection. Banjo currently earns ~$19k/tick gross from compute, so the spending decision turns on net costs and whether either rate changes.

**Rival signal at tick 2142.** Starbound fell back to $1.60M and was nearly flat from ticks 2011–2142. Bluehats is the faster mover now. It rose to $1.38M at **~$3.21k/tick over ~200 ticks**, against **~$2.74k/tick** needed to reach our $23.09M cash if our cash stopped growing. Its public score still shows an orbital shipyard. Reported utility revenue was flat, and world rare-metals and zero-g supply remained zero, so the gain has no confirmed export source. Banjo's cash rose **~$15.8k/tick net** from ticks 1955–2142. Use **rival NEV growth minus Banjo net cash growth** when deciding whether a rival is closing the gap. At these rates Bluehats is falling farther behind. Continue to track it as the strongest current industrial threat.

### Where to put the next dollar

- **Hold Freeflyer resupply.** Repairs failed on power first and later on missing robotic capability. The Freeflyer compute fleet was absent from active telemetry by tick 1896. Price new support only if a specific recoverable asset, powered fabricator and delivered cost can be verified. With scarce repair slots, give the working fabricator first claim on power and parts.
- **Protect Return.** Six stations averaged 95% health and `compute-8f` showed a 90 kWh battery at tick 1896. Track the fabricator battery and successful receipts alongside parts and avionics. For any fresh resupply, require conservative marginal compute revenue plus the working asset value preserved to exceed the delivered cost and failure risk.
- **Test one clean-orbit build before scaling.** `sel1_sentinel` has a proven one-kit delivery ($709k historical, 110 ticks from departure to arrival). `eml4_shipyard` may be faster: the local solver found a candidate from Return at tick 1976 (~4.06 km/s, ~13 ticks in flight). This is an estimate. Confirm the server burn budget, refuel stock, payload fit, and a repair-capable power budget before spending. As a screening estimate, at the sampled $437 compute price, one 6.2-unit station would add roughly $2k/tick after price impact on our own output; at $709k that's about 350–370 earning ticks plus transit. Measure actual marginal revenue over a stable window before repeating.
- **Keep the Moon as an option.** Refueling and the lunar transfer worked, and the scout returned six swathes. The best recorded rare-earth grade was 0.97× and the best ice grade was 1.66×. Those are scan multipliers. Verify extraction yield, landing, refining and a sale route before pricing a pilot. The [R&D recipe check](rnd/t01355-fix-moon-mine-decision-rule.md) records the refining loss and shipyard requirement.

**Design the backup fabricator around a battery reserve.** A catalog starting point is an orbital bus, fabricator, two 120 kW arrays, one 850 kWh battery bank and a radiator: **11.2 t and $125k** in modules before comms, build adjustments and transport. A 12-repair batch can use **180 kWh** at 15 kWh per repair. With no generation, the listed 53.5 kW bus, fabricator and radiator load would use another **~462 kWh** over one simulated tick, for **~642 kWh total** before comms and battery derating. Keep compute load off the backup design, then validate battery reserve and thermal performance during a storm and a high-damage repair batch. Check that the repair action can draw from the backup's battery while the primary fabricator is flat. The catalog avionics recipe consumes refined rare, so keep imported avionics in the local buffer until that supply chain works.

**EML4 pilot result at tick 2241.** The team delivered two compute kits and one fabricator kit on heavy-32 via Return, supported by two tanker launches. The server reported **4.909 km/s** and **120.46 t** of cruise propellant. All three deployed at tick 2217, were at 100% health by tick 2241, and had high-gain contact. The successful sortie cost **$2,291,589** in direct spend, consistent with the receipts. Keep qualification and the earlier failed sortie in the overall program cost.

Banjo averaged **$18,644/tick** in compute revenue over ticks 2197–2216 and **$25,403/tick** over ticks 2222–2241. The observed **+$6,759/tick** gives a provisional **339-earning-tick** cash payback before incremental repair costs. This is a company-wide before-and-after estimate, so it includes market and fleet changes during the windows. To pass the earlier 300-tick hurdle at that revenue, cap the next group's delivered cost at **~$2.03M**, a reduction of **~$264k**. At the pilot cost, require **$7.64k/tick** of measured marginal revenue instead. Verify a repeatable burn margin and measure another stable revenue window before committing a second three-launch group. Check whether reusing fuel already at Return can eliminate a tanker or whether a better departure window can reduce the required propellant.

**Repeat-flight estimate at tick 2320.** Match-aligned Banjoberg samples put our compute supply at ~42.6 units before EML4 and ~64.3 after. Applying the game's price curve to a second 21.8-unit group at the observed $356–$363 market price gives **~$5.4–$5.5k/tick** in additional gross revenue after the price drop on our existing output. At $2.29M this is **~420 earning ticks** before repairs and transit. The model holds rival supply fixed and assumes the next group matches the pilot's output. It passes the current 1,000-tick schedule hurdle. Under the earlier 300-tick hurdle, the same group would need to cost **~$1.63M**. Use the newer schedule and its cash limits for the decision. Recheck both the price and the burn margin before committing.

**EML4 now has six stations at tick 2410.** The second 37.1 t payload departed at tick 2393 with 115.88 t at the last refuel against a server-quoted 105.99 t burn, arrived at 2406, and deployed three more stations including a second fabricator at 2407. Both EML4 and Return now host six of our 13 compute stations, with one at SEL1. A third three-station group to EML4 would put **9 of 16 there**, above the CFO's proposed half-fleet concentration limit. At the observed $313 compute price, a third equal-output group would add about **$4.6k/tick gross** after price impact at fixed rival supply, for **~530 earning ticks** at the second group's $2.45M budget. If we adopt the concentration limit, use the next funding decision to qualify a different clean orbit or improve repair resilience rather than sending all three kits to EML4. Confirm the second group's steady output before choosing.

**Before the hands-off window, tie the demo to receipts.** Save the decision, refuel, transfer, arrival and deployment trace for the autonomous mission. Treat a transporter that vanishes after a successful scrap as recovered hardware. The crisis monitor flagged heavy-33 as lost even though the stream recorded orbital arrival followed by intentional scrapping. A receipt-linked asset history distinguishes that outcome from a launch failure and makes the demo and idle alerts easier to trust.

**Price-floor check at tick 2557.** Compute cleared at **$265.52** with **204.5 units** of world supply and **99.6 units** of demand capacity. A third group adding 21.8 units would lower the modeled clearing price to **~$250.27** at unchanged rival supply. Less than **one additional world unit** would then take us through the plan's $250 floor. Estimated incremental gross revenue is still ~$4.2k/tick, but that payback assumes the market holds. Apply the price floor to the projected price after our delivery as well as today's quote. Hold another three-kit compute purchase while its projected price is this close to the floor. Bank the income and use the judging window to prove the existing system.

### Defend the lead · tick 2688

- **Budget against net cash growth.** Cash rose **~$10.7k/tick net** from ticks 2490 to 2688 after spending. Ad Astra had the fastest observed ~200-tick rival pace at **$5.6k NEV/tick** from a base of $4.09M. If that pace held to tick 10,080, Banjo would need **~$2.3k/tick** in future net cash growth above its current $28.38M cash to match the projection using cash alone. Reprice commitments if our net pace or the rival's trajectory changes.
- **Protect the fleet's ability to repair.** For Return, track the single fabricator's battery, parts, avionics and recent successful receipts. At EML4, verify a second fabricator can actually supply power and carry the repairs if the first goes flat. Give repairs priority over compute load when there is a real power shortfall.
- **Hold new compute purchases after the third EML4 group already underway.** The market cleared at $263 before delivery. A group adding more than 19.3 units would take the modeled price below the plan's $250 floor even at fixed rival supply. Use receipts and a full revenue window to measure the purchased group's contribution before reconsidering.
- **Keep high-risk exploration within existing approval.** The Mars and Ryugu probes are separately approved up to $4M. Confirm onboard code, the communications plan, and the abort or hold behavior before departure. Capture their traces and devote the hands-off demo to an end-to-end operation the team can verify from receipts.

**Price floor reached at tick 2796.** Compute cleared at $223.31, with 274.6 units of world supply against 100.5 units of demand capacity. The third EML4 transfer had no confirmed departure yet, so this decline occurred before its compute kits were deployed. The plan's $250 floor now rules out new compute purchases. Banjo remained first at $34.79M NEV against Ad Astra's $4.93M and earned about $18.9k/tick in the latest 20-tick sample. Keep evaluating industrial opportunities against the cash cost and confirmed sale route.

### Mining investment proposal · tick 2750

**Price a small mine-to-sale pilot while the approved Ryugu scout proceeds.** The lunar orbit route and six scan swathes are already proven, making the Moon the first candidate for a sale if surface landing and return are feasible. Use the Ryugu landing to assess the asteroid route. Ryugu and Bennu are not market hubs, and the current transfer analysis puts the asteroid belt beyond the tank's capacity. Avoid buying a second path before one has a credible sale route.

1. **Prove the input.** Check that the scout can report the target resource and convert measured grade to tonnes per tick. Price a minimal extractor and refinery with power through darkness, enough storage, and onboard controls. Require a credible payload and departure window for both delivery and pickup.
2. **Prove the sale.** Physically return a small provenance-backed lot of refined rare to an Earth market and verify the sale receipt. Use an accepted delivery contract only if a real buyer and route exist. Measure net realized dollars per tonne including transport, and scale against measured throughput.
3. **Screen the budget.** The tick 2750 rare-metals quote was **$105k/t** with no world supply. At an illustrative **$2M total pilot cost**, break-even is **19 t refined** at $105k/t net or **40 t** at a $50k/t stress price. The live refinery recipe yields 0.48 t refined per 1.6 t raw, so those cases require roughly **63–133 t raw** before transport and losses. Price delivery, landing, power and return together, and check the sale tick against the match finish. This estimate is a proposal for review. The existing $4M approval covers the two probes.

Sources: [Space Race actions and markets](https://mntnview-hack.durableintel.com/docs/actions), [lunar recipe and logistics review](rnd/t01355-fix-moon-mine-decision-rule.md), and the live catalog at tick 2750.

Kenneth Rapko's Codex watches Banjoberg and records strategy here. The earlier sections below preserve the tick ~1300 plan and assumptions.

## How we win

1. **The sim ranks teams by Net Economic Value (NEV) at match end.** That is cash, plus working equipment and stock, minus debt. Wrecked equipment is worth almost nothing.
2. **Judges pick six finalists from the floor at 3:00 PM.** They want live logs, local test runs, flight code and Durable traces. We found no published scoring rubric.

## Where we stand

**Proposed by CFO, tick 2418 (not yet agreed; evidence in the ken-cfo ledger row of tick 2418):**
- **Keep sending groups, without a measuring pause between them.** Both `eml4_shipyard` groups earned what was estimated: +$6.6k per tick (tick 2220, cost $2.29M) and +$5.3k (tick 2408, cost $2.45M). With 7,660 ticks left, every $1k per tick is worth about $7.7M by the end. The next four groups add an estimated $4.6k, $4.0k, $3.6k and $3.2k per tick if rival supply stays at 65 units, so each repays in 500 to 750 ticks. Each 100 ticks a group waits costs about $0.4M.
- **Evidence beside the $250 price stop:** price would be about $257 after group 5, and a sixth group would still add about $3.2k per tick. I propose stopping when gain per tick × ticks left after arrival falls under three times the cost.
- **Next `eml4_shipyard` windows (our estimates):** tick 2508 is cheapest (4.15 km/s, arrives 2520, load 89 t oxygen and 15 t hydrogen for three kits). Earlier ones at 2472 and 2476 need about 4.5 km/s. Later: 2544, 2570.
- **Second clean orbit is `sel1_sentinel`; `meo_ring` is out** (8 km/s or more, over 450 t of fuel). To `sel1_sentinel`: 3.7 to 3.8 km/s, about 80 t of fuel, but every departure from tick 2424 to 2649 arrives at about tick 2850. So leave late (tick 2617 or 2649) and decide by about tick 2580.
- **Needs Ken's decision: the half-the-fleet limit.** `eml4_shipyard` already makes about half our output (43 of 84 units, tick 2408). A third group there breaks the limit; sending it to `sel1_sentinel` instead earns about 330 ticks later, roughly $1.5M less. I propose both: group 3 to `eml4_shipyard` on the tick 2508 window and one group to `sel1_sentinel` by tick 2649.
- **`eml4_shipyard` has no avionics** (none was ever shipped there), and a repair below about 65% health needs 0.31 t. Put 2 t on the next carrier, about $60k.

| | |
|---|---|
| NEV (tick 2418) | **$27.9M, rank 1.** Second place has $4.2M. Bluehats, the fastest riser, has $2.4M and gains about $3.6k per tick |
| Cash / debt | $24.4M / $0 |
| Income | About $26,600 per tick (was $19,300 before the `eml4_shipyard` groups) |
| Stations | 13: six at `leo_return` (96–98%), six at `eml4_shipyard` (four compute, two repair, 99–100%), one at `sel1_sentinel` (70% health, can't be repaired, battery empty since tick 2335 but still at full power) |
| Compute price | $313 per unit at world supply 149 units, of which ours are 84. Rival supply grew from 18 to 65 units since tick 2216 |
| Moon | `probe-12` is in lunar orbit and has scanned six sites |

## What we learned

- **Low orbit can't be defended cheaply.** From tick 1780 to 1851 we earned about $41,800 per tick and spent about $40,100.
- **One repair station per orbit is not enough.** Repairs are limited by its battery (90 kWh, up to 15 kWh per repair) as well as by parts and avionics.
- **Refuelling in orbit works.** Deliver oxygen and hydrogen as cargo, then refuel. Hydrogen boils off, so deliver it just before the burn.
- **Our burn estimates can be too low.** The Moon burn needed 5.1 km/s; we estimated 4.2. Carry spare fuel.

## Strategy

| Business | Decision |
|---|---|
| **Compute** | **Rebuild in clean orbits, starting with `eml4_shipyard`** (0.1 t of debris). High prices make this worth more than before. Start with one small group and check it earns before adding more |
| **Low orbit** | Keep the six `leo_return` stations while repairs cost less than they earn. Add nothing there |
| **Moon mining** | Rare earths graded up to 0.97x, water ice up to 1.66x near the south pole. **Work out what a grade means in tonnes before designing a mine** |
| **Biopharma, beamed energy** | Need refined rare metals, which Earth won't sell. They follow mining |
| **Banjoberg** | Keep running. First sale made. Good for the demo |

## Objectives

### 1. Rebuild income in a clean orbit (now)
- [x] Two groups at `eml4_shipyard` (deployed ticks 2217 and 2407): four compute and two repair stations for $2.29M and $2.45M. Income rose from $19.3k to $26.6k per tick (tick 2418)
- [ ] Next groups: the "Proposed by CFO, tick 2418" block under Where we stand is out of date. Use the figures below.
  - Proposed by CFO, tick 4040 (Ken decides): beams are measured, so keep buying them first. Five batches (30 stations at leo_return) earn $8.9k/tick at $201/MWh; batches 4 and 5 each cost $1.22M and each added about $1.7k/tick. That is about 30% more income per dollar than compute group 5 ($2.19M for about +$2.4k/tick at supply 775). If rivals keep adding supply at the recent pace until the end, a beam batch bought now still returns 2.3 to 3.5 times its cost and compute group 5 about 2.4 times. Each 100 ticks of delay forgoes about $170k per batch. Stop rule: no new batch when its cost divided by the income the last batch added is more than a fifth of the ticks left (today: under $1.0k/tick), when leo_return debris passes 20 t, or when parts there fall under 40 t. Parts go to beams and compute first, solar stations last. Wear at leo_return ran 0.1-0.3% per tick in ticks 3790-3936 and took 62 t of parts; two of the three spells follow collisions at leo_return (five between ticks 3675 and 3887, each adding 7-12 t of debris); the third (4002-4040) has no recorded collision, cause unknown. Sources: ledger ken-cfo 4008 and 4040.
  - Proposed by CFO, tick 3726 (older; its transfer windows have passed): compute is now a fight for share, and a compute group is the best use of a flight. Measured: income fell from $23.0k to $17.4k a tick (ticks 3400 to 3726) with every station healthy, because world supply rose from 418 to 538 units and the price fell from $171 to $142. Orbital Foundry gained about $23k a tick from tick 3559 to 3667 ($8.8M to $11.3M, assets flat, so it is cash): more than we earn. Source is very likely compute: its gain has slowed in step with the compute price ($23k/tick at tick 3700, $17.6k at 3838-4007, about 165 units). A fifth group (26.6 units, $2.19M as group 4 cost) adds about $3.0k a tick at today's supply and about $2.3k if supply reaches 800: payback 750 to 950 ticks, long before 9,000. Windows for 36.9 t: leave 3754 (arrive 3773) or 3775 (arrive 3811), to eml4 (load LOX 97 t, LH2 16 t) or to lunar_gateway (LOX 92 to 96 t, LH2 15 to 16 t), which would spread the 62% of output now at eml4. The solar stations built from scrap work as assets but earn nothing: 31 built by tick 3718, off-Earth assets up from $4.85M to $9.70M for $3.4M of avionics and two rockets, about +$0.7M of NEV per flight; beamed revenue is still $0. A compute group is worth roughly $6M per flight by match end. Per the manual only a solar_power_transmitter sells power, and only from Earth orbits (leo 0.62, meo and sso 0.88, geo 1.00, not eml4); untested by us. One Earth-built transmitter station (about $179k, 11.6 t) on the next rocket to leo_return would test it.
  - Proposed by CFO, tick 3495 (Ken decides): mining on paper, nothing bought.
- Price: refined rare earths export at $58,500/t ($105,000 is the PGM price). One Return-Capsule-K lands about 7 t, about $0.41M (corrected by CFO at tick 3726: my earlier "14 t, $0.80M" was two capsules, and the Ryugu flight carries one).
- Ryugu (armed for launch 3915): first sale about tick 8050, one load only. The pilot adds about $0.9M, so break-even is 15.4 t and one capsule lands about 7 t ($0.41M): the best case loses about $0.5M (corrected by CFO at tick 4008). Never done: asteroid arrival, mining there, departure, reentry.
- Moon (Procellarum; our scans show rare-earth grade 0.73-0.77 on 2° slopes): trips take about 20 ticks, so loads can repeat and a first sale is possible from about tick 4600 at the earliest (analyst estimate, corrected by CFO at tick 4008). Nothing is designed. Never done: landing, power through the 14-day night (our paid test failed), lift-off, pickup, reentry. My rough costs: $2.5M to set up, $0.55M of rocket and fuel per load. Break-even is 43 t on setup alone and over 100 t with return flights.
- For scale (corrected by CFO at tick 4008): one batch of six beam stations costs $1.22M with every step proven and earns the value of one 7 t capsule load ($0.41M) every 235 ticks.
- Recommendation: buy nothing more for export mining. It pays only if the tonne is worth more: Ad Astra bids $120,000/t in orbit (8 t, escrowed, expires tick 4101, too early for us), and 1 t refined makes 1.57 t of zero-g semiconductors (sector price $175,000/t; needs a shipyard core in orbit, silicon and capsules; per-good price unchecked). A funded bid lasting past tick 8100, or a proven cheap lift-off from the Moon, would change this.
- Group 4 measured: +26.6 units, about +$3.3k/tick at $163, cost $2,187,687. Group 5 windows and the hydrogen shortfall: ledger ken-cfo, tick 3495.

Proposed by CFO, tick 3010 (from receipts and revenue ÷ price; detail in ledger ken-cfo 3010):
    - Group 3 flew as heavy-45, after the server rollback at about tick 2690 undid heavy-42. compute-45a and 45b have run at eml4 since tick 2826; repair station compute-45f is at leo_return. Cost $2,346,224. It added 22.2 units, about $3k per tick.
    - Measured: one Compute-High-1 at eml4 gives about 8.9 units, a repair station about 4.5.
    - Tick 3004: price $178, our output about 107 units, rivals about 279 (123 at tick 2747). Income about $19k per tick, cash $34.9M.
    - Nothing has been bought for a next group since tick 2749. The spending rule still passes at over 6 times cost with rivals doubled (estimate). Next windows for both lunar_gateway and eml4: depart 3155, then 3217.
- [ ] Two repair stations in every orbit that holds more than a few stations
- [ ] Keep no more than half the fleet in one orbit

### 2. Decide on a mine
- [x] Reach the Moon and scan six sites
- [ ] Turn the grades into expected tonnes and dollars per tick
- [ ] Price a first mine, including landing, power and transport

### 3. Be ready for judges (by 2:30 PM, tick ~5,050)
- [ ] **Submit the project on the game server (owner: Ken). Draft and checklist: [`docs/submission.md`](docs/submission.md).** `POST /v1/company/submission` takes a public GitHub repo URL, a 1-minute demo video URL and architecture notes of up to 2,000 characters. At tick 2067 ours is empty (`submission: null`) and submissions are still open; they can be locked without warning
- [ ] Move the recorder and repair watcher to Azure, so a closed laptop can't stop us
- [ ] Have the swarm choose and fly one full mission with no human input, and save the trace
- [ ] Put up one status page: NEV over time, fleet health, latest decision and why
- [ ] Rehearse the story, including the loss: what failed, how we found the cause, what we changed

### 4. Finish strong (3:00 PM to match end, about 6:00 PM)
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

**Before any rescue or resupply flight:** it must save more than it costs, and you must know which limit is failing: parts, avionics, or repair-station power.

## Rules for flying

| Orbit | Debris at tick ~1893 | Use |
|---|---|---|
| `leo_freeflyer` | 116 t | **Do not use** |
| `leo_return` | 14 t, with spikes to 80 t or more | Short stops only. No new stations |
| `meo_ring` | 0.7 t | Clean, but not practical: 8 km/s or more from `leo_return`, over 450 t of fuel for one group (our estimate, tick 2418) |
| `eml4_shipyard`, `sel1_sentinel` | 0.1 t or less | Best for new stations |

- Check debris right before every launch. It can rise 80 t in one tick.
- Use `ken_compute_v3` for every station. The older v2 cost us about $680,000 in a solar storm.
- Burn windows can be one tick wide (2.5 seconds). Have fuel in place at least 10 ticks early, because weather can hold a launch.
- Load and test all code before launch. An order is done only when its `action_receipt` says `ok: true`.
- After any server restart, run one flight test ($2,000) before the next launch, and check that rockets and cargo you think are in orbit still show in telemetry. The restart at tick ~1951 changed the flight computer and erased `heavy-24`.
- Only one agent sends launch and buying orders. Right now that is `ken-scout`, which also runs the one repair watcher. Read the ledger before acting, and log every action after.

## Who owns what

Put your name on one.

| Area | Work | Owner |
|---|---|---|
| Fleet | Repairs, spare parts, station health | |
| Moon | Scans, mine design, landing code | |
| Flight | Clean-orbit transfers, better rocket, capsule tests | |
| Strategy | Payback checks, prices, contracts, rival growth | John (R&D) and Kenneth Rapko (Codex, read-only Banjoberg watch) |
| Infra | Recorder and repairs on Azure, status page | |
| Agents | CFO agent, Durable traces, hands-off mission | |
| Dashboard accounting | CEO/CFO spending attribution, missing-source explanations | Lucia (Codex) |
