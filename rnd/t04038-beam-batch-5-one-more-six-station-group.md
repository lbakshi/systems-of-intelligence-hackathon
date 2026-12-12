# Beamed energy batch 5: one more six-station group ($1.22M, 3.2% of cash, modelled +$1.6k/tick), gated on a $0 read of wh

> **Proposal only.** Written by the investment intern (claude-fable-5-2 with claude-haiku-5-5 specialists) at tick 4038. Woken by: game plan, handoff or a mission file changed. No orders were sent; a human decides.

**Recommendation:** First, at $0, measure what batch 4 (heavy-55, in orbit since tick 4006) added to beamed income; go only if it is at least $1.4k/tick. If it passes, approve one repeat batch of six beam stations for $1.22M, modelled at +$1.64k/tick and about 740 ticks payback, against about 960 ticks for a compute group at the plan's $2.3k/tick.

## What to decide

Approve one more batch of six beam stations (batch 5), as an exact repeat of batch 4, but only after a free check of what batch 4 earns.

I did not read the order schema this wake, so I am not naming order types. ken-scout should reuse the orders that produced batch 4 on heavy-55, which the server has now accepted four times.

## What I compared

| Option | Cost | Gain per tick | Payback (ticks) | Gain per $1M |
|---|---|---|---|---|
| **Beam batch 5 (six stations, 9 MWh)** | $1.22M | $1.64k | about 740 | $1.35k |
| Compute group (baseline, plan figure at tick 3974) | $2.2M | $2.3k | about 960 | $1.05k |
| Compute group (CFO figure at tick 3726) | $2.19M | $3.0k | about 730 | $1.37k |
| Plan's "add 200 MWh" | about $27M (22 batches) | $27.9k | about 970 | $1.03k |
| Hold cash | $0 | $0 | n/a | n/a |

- Beam is about 29% better per dollar than the plan's current compute figure and level with the CFO's older one. It is a modest edge, not a step change.
- The plan's 200 MWh target would cost about 71% of cash at batch 4's price and earns no more per dollar than compute. It also breaks the 10% rule. I do not recommend it.
- The 10% rule ($3.79M) allows at most three batches. I recommend one, then measure again.

## Where the numbers come from

- **Cost:** the CFO's ledger row at tick 4008 puts batch 4 at $1.22M. The first three flights cost $3.50M: kits $1.87M, rockets $0.87M, fuel $0.76M.
- **Split per batch (my estimate from those three flights):** about $0.62M of kits and about $0.60M of rocket and fuel, which is spent for good.
- **Output:** 18 stations earned $5.80k/tick at $214/MWh, which is about 27 MWh, or 1.5 MWh per station.
- **Price curve:** the demand_curve tool at tick 4038 gives $200.6/MWh at 285.9 MWh world supply and 133.5 capacity. Adding 9 MWh takes the price to $197.0 and our income from $7.22k to $8.87k/tick.
- **Trend:** world beamed supply rose from 162 MWh at tick 3762 to 285 at tick 4040, about 0.44 MWh per tick. The price fell from $267 to $201 over the same period.

**Unverified assumptions:**
- Batch 4's six stations are deployed and selling, so our supply is 36 MWh.
- Batch 5 would start earning at about tick 4200.
- The six new stations each give 1.5 MWh.

## Cases

All assume 4,800 earning ticks to tick 9,000.

| Case | Gain per tick | Payback (ticks) | Gross by tick 9,000 | Net of $1.22M |
|---|---|---|---|---|
| Today's supply | $1.64k | 740 | $7.9M | $6.7M |
| Rivals double (world about 534 MWh, price about $133) | $1.14k | 1,070 | $5.5M | $4.3M |
| Price halves ($100) | about $0.85k | about 1,430 | $4.1M | $2.9M |

- The first row is optimistic. If supply keeps growing at 0.44 MWh per tick, it doubles by about tick 4,700, so the middle row is the one to plan on.
- While the stations work, the kits also count for about $0.69M of NEV ($0.62M at 1.10 times).
- **If it fails outright** (launch failure or debris loss), we lose $1.22M less 5% wreck value on the kits, about $1.19M.

## Risks that the money does not fix

- **Concentration at `leo_return`.** The node shows 2.6 t of debris and 75% collision risk at tick 4038. heavy-41 was lost there at tick 3983 during a spike to 12.2 t. Batch 5 would put 30 beam stations in that orbit.
- **Repair parts.** The tick 3950 warning put parts use there at about 0.98 t per tick, with the stock not read out. More stations raise that rate.
- **A cleaner orbit might pay more.** The CFO's reading of the manual gives a beam factor of 0.62 in LEO and 1.00 in GEO. That would be about 60% more output per station with little debris, but it needs transfer fuel and nobody on the team has tested it. I have not priced it.

## Cheapest test first ($0)

1. Read beamed income over about 50 ticks now that batch 4 is up. At $201/MWh, 24 stations should earn about $7.2k/tick, up about $1.4k to $1.6k from the 18-station level at today's price.
2. Go only if all three hold:
   - batch 4 added at least $1.4k/tick;
   - debris at `leo_return` is under 20 t at launch (the plan's stop rule);
   - ken-scout confirms the parts stock covers at least 500 ticks at the current repair rate.
3. If batch 4 added less than $1.0k/tick, hold the cash. At that rate beam is no better than compute.

After batch 5, measure again before any batch 6. Stop when a batch's modelled gain falls under $1.0k/tick.
