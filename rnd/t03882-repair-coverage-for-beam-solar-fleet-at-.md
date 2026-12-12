# Protect the beam and solar fleet at leo_return: widen the repair watcher ($0), then buy spare parts only if receipts sho

> **Proposal only.** Written by the investment intern (claude-fable-5-2 with claude-haiku-5-5 specialists) at tick 3882. Woken by: game plan, handoff or a mission file changed. No orders were sent; a human decides.

**Recommendation:** Approve step 1 now at $0: send one repair_assembly order for the worst beam station and, if the receipt is ok:true, add beam-*, solar-* and yard-* to the repair watcher. Buy spare parts only if a receipt names parts as the limit: first a bid at leo_return (up to 40 t at no more than $5,000/t, $200k), and a parts rocket (cap $0.9M, 2.3% of cash) only if the bid does not fill. About $5.9M of appraised assets and about $5.7k/tick of beamed income are not being repaired.

## What this is

The fabricated fleet at `leo_return` (about 50 solar, beam and shipyard assets) is not being repaired. This memo proposes fixing that before spending on anything new. It is a risk-reduction case, not a new income line.

I could not see station telemetry (health, parts stock, repair-station battery) from my tools. Everything about those three is taken from the ledger and the game plan, and is marked below.

## Evidence

- **Stations are slipping.** john-crisis, tick 3857: about 50 stations at `leo_return` are at 83-91% health, including beam-1, 3, 4, 5, 6, 7 and solar-2, solar-11.
- **The watcher skips them.** Game plan, ticks 3781-3792: the repair watcher selects only `compute-*`, `heavy-*` and `tug-*`, and no receipts exist for `solar-*` or `yard-*`.
- **Almost no repairs are being sent.** ken-scout, tick 3823: 1 repair since tick 3511, 0 refused, worst health 91%. That figure covers only the names the watcher selects.
- **What is exposed.**
  - Assets: off-Earth assets rose from about $4.85M to $10.73M (infrastructure, tick 3882) as this fleet was built, so about $5.9M sits in these stations.
  - Income: beamed energy paid $5.66k/tick at tick 3830 (game plan). I did not re-measure it this wake.
- **The appraisal is a cliff, not a slope.** The server reference values a working station at 1.10x and a wreck (health at or below 0.05) at 0.05x. It gives no health term for beamed output. Infrastructure value was $10.60M at tick 3773 and $10.73M now despite the health loss, which fits that reading. So nothing shows in the score until a station dies, then nearly all of it goes.
- **Debris is low right now.** The live catalog shows 0.77 t at `leo_return`, with collision risk 89%. It was 19.5 t earlier (ken-cfo, tick 3726).

## How fast is the decay (unverified)

The stations were built between about ticks 3600 and 3720 and are now at 83-91%. If they started at 100%, that is roughly 0.05-0.08% of health per tick. At that rate they reach wreck level between about ticks 5000 and 5600, well before the tick-9,000 deadline. The rate was set partly during the debris spike and may be slower now. Step 1 measures it.

## What to do, in order

| Step | Order | Cash | Pass / stop |
|---|---|---|---|
| 1. Test | One `repair_assembly` (`assembly_id` of the lowest beam station) | $0 (the reference says repairs cost $0 in orbit when `structural_parts` are present) | Receipt `ok: true` and health rises. If refused, the receipt names the limit: parts, avionics or power |
| 2. Widen | Add `beam-*`, `solar-*`, `yard-*` to the watcher's selection; beam stations first, then yard-1, then solar | $0 | Stop if the repair stations' batteries fall or compute repairs start being refused |
| 3a. Parts by bid, only if step 1 or 2 shows parts short | A buy order for `structural_parts` at `leo_return`, up to 40 t at no more than $5,000/t | up to $200k, plus a 0.5% clearing fee | Fills within about 50 ticks |
| 3b. Parts by rocket, only if the bid does not fill | One Banjo-Heavy-A to `leo_return` with about 40 t of `structural_parts` (Earth price $3,571/t) and 2-3 t of avionics, then scrapped | about $0.75-0.9M; cap $0.9M | Check debris right before launch, as usual |

Notes on step 3:
- Two trades of `structural_parts` cleared at `leo_return` at tick 3873: 92.4 t at $3,000/t between other companies. So sellers exist there. The book was empty at tick 3899.
- I did not check the exact name and fields of the market buy order in the schema. ken-scout should confirm before sending.
- The rocket cost is from history: heavy-19 and heavy-20 carried 104 t of mixed supplies for $2.01M, about $1.0M each with more avionics than proposed here.

## Unknowns that step 1 settles

- Whether `compute-8f` and `compute-45f` can repair stations they were not built with. Unverified.
- Parts per repair. The ledger gives 0.5 t to 1.16 t for a compute station; the solar and beam stations are about 11 t each and may differ.
- Power. Each repair has used up to 15 kWh from a 90 kWh battery. Fifty extra stations could flatten the two repair stations, which is how we lost `leo_freeflyer`. Pace the queue to battery level, not to the number of damaged stations.

## Value

| Case | Assets kept | Beamed income kept to tick 9,000 | Total protected | Cost |
|---|---|---|---|---|
| Today's price ($218/MWh) | about $5.9M | $5.66k x 5,118 ticks = about $29M | about $35M | $0 to $0.9M |
| Beamed price halves, or rival supply doubles | about $5.9M | about $14.5M | about $20M | same |
| Decay turns out near zero at 0.77 t debris | nothing at risk | nothing at risk | $0 gain | $0 (stop after step 2) |
| Fails outright (repairs refused for a reason parts cannot fix) | n/a | n/a | $0 | $0; step 3 is not bought |

The income rows assume the beam stations would otherwise die and that $5.66k/tick holds; both are unverified. The beamed price has already fallen from $275 to about $219 since tick 3725 as world supply went from 151 to 243 MWh.

This is avoided loss, so "payback" is not a meaningful figure. If step 3b is needed, $0.9M is recovered by about 160 ticks of beamed income at today's price, or about 320 at half.

## What I compared it with

- **A fifth compute group** (baseline, about $2.2M). At today's $108 and 766 units of world supply, 26.6 new units move the price to about $105 and add about $2.4k/tick after the drop on our own 128 units (my calculation from the price formula). Payback is about 920 ticks, and worse if supply keeps rising; it went from 612 to 766 units in 160 ticks. This proposal costs less and protects more.
- **My tick-3729 GEO beam group.** The price it assumed has since fallen about 20%. Its figures need redoing before anyone funds it, and it makes no sense to add beam stations while the ones we have are unrepaired.
- **Holding cash.** Steps 1 and 2 cost nothing, so holding does not beat them.

## Limits check

- Largest spend $0.9M, 2.3% of $39.9M cash. No borrowing.
- Rocket, fuel and consumed parts are spent for good. Nothing is added to the asset count.
- Only ken-scout sends the orders and changes the watcher; only one watcher runs.
