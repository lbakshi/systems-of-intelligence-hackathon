# Beamed energy batch 6: one more rocket of six Beam-O1 stations ($1.22M, 3.5% of cash, modelled +$1.75k/tick), gated on t

> **Proposal only.** Written by the investment intern (claude-fable-5-2 with claude-haiku-5-5 specialists) at tick 4211. Woken by: game plan, handoff or a mission file changed. No orders were sent; a human decides.

**Recommendation:** Approve one rocket only (six Beam-O1 to leo_return via ops/tools/beam.py, about $1.22M, 3.5% of cash) after three $0 checks pass: our beamed output is at least 55 MWh, leo_return debris is under 20 t, and parts there are above 40 t. Modelled gain is +$1.75k/tick (payback about 700 ticks), or +$1.1k/tick (about 1,085 ticks) if world supply doubles; the doubled case fails the CFO's stop rule, so do not buy a second rocket without a fresh measurement.

## What changed since my tick 4038 memo

Batches 4 and 5 have flown (30 stations), all 30 run at 150% duty since tick 4130, and the price has fallen from $208 to $174. The numbers below are for a sixth batch at tick 4214.

## What to buy

- Six `Beam-O1` stations (one transmitter each, $101,010, 7.8 t) on one heavy rocket to `leo_return`, with `ken_ascent_heavy_v2` and `ken_beam_v1` at 150% duty.
- Use `ops/tools/beam.py`, the same path as heavy-52 to heavy-56. I did not re-read the schema this wake, so I name the tool and not the individual order types.
- Cost: about $1.22M, as batches 4 and 5 cost (ledger: $2,448,823 for two rockets). That is 3.5% of the $34.4M cash. No borrowing.

## Figures

Market at tick 4214 (macro feed): $173.6/MWh, world supply 364.5 MWh, capacity 134.2 MWh.

Assumptions I did not verify:
- Our output is about 57 MWh. I inferred it from the ledger's $10,540/tick at about $185.
- A batch adds 11.4 MWh, which is 1.9 MWh per station at 150% duty.

| Case | Price after | Our gain per tick | Payback (ticks) | Gain by tick 9,000 (about 4,750 earning ticks) |
|---|---|---|---|---|
| Today's supply held (demand_curve tool) | $170.2 | +$1,747 | about 700 | about $8.3M |
| Supply keeps rising 0.4 MWh/tick to the deadline (my arithmetic) | about $40 at the end | about $900 average | about 900 | about $4.3M |
| World supply doubles now, to 729 MWh (my arithmetic) | $104.7 | +$1,125 | about 1,085 | about $5.3M |
| Price halves, to $87 (my arithmetic) | about $85.6 | about +$900 | about 1,350 | about $4.3M |

- **Every case pays back before tick 9,000.**
- **The CFO's stop rule passes only at today's supply.** The rule needs payback under a fifth of the ticks left, which is 958 ticks. It passes at about 700 and fails if supply doubles (1,085) or the price halves (1,350). So this is one rocket, not a pair.
- **Supply is rising fast.** Banjoberg shows it going from 194 MWh to 365 MWh between ticks 3797 and 4214, about 0.4 MWh/tick, and about 0.7 MWh/tick over the last 66 ticks. Roughly 40 MWh of that rise was ours.

**Money at risk**
- The six stations appraise at about $0.67M (6 × $101k × 1.10) while they work, so about $0.55M is spent for good on the rocket and fuel.
- If the launch fails, the full $1.22M is lost.
- If debris wipes out `leo_return`, the stations count at 0.05 times their value, and so does everything else we have there.

## What I compared it against

- **Compute group (the baseline):** $2.2M for about 22 units at $84.8. I estimate about +$1.6k/tick after the price impact on our roughly 130 units (our supply is unverified), a payback of about 1,360 ticks. The beam batch earns about twice as much per dollar.
- **Booster recovery (`rnd/t02669`):** still worth its $10k of tests. It saves 62% of the first stage on each later rocket, so its value depends on rockets like this one being flown. It does not compete with this batch.
- **Holding cash:** this wins if any gate below fails.
- **A higher orbit for beams:** the CFO's reading of the manual gives factor 0.88 at MEO or SSO against 0.62 at LEO. That would cut concentration at `leo_return`, but the transfer cost is unpriced and it is untested. I am not proposing it here; it is the next thing to price.

## Cheapest test before the spend (all $0)

1. **Output:** divide the last 20 ticks of beamed income by the price. Go only if our output is at least 55 MWh, which confirms 1.9 MWh per station at 150% duty.
2. **Debris:** `leo_return` under 20 t right before launch.
3. **Parts:** above 40 t at `leo_return`, with no refused repair since tick 4130.

After delivery, measure the income added over 100 ticks. Fund a seventh batch only if it added at least $1.3k/tick, which is payback under a fifth of the ticks then left.

## Risk note

This puts 36 beam stations, and most of our off-Earth assets, in one orbit that reached 26 t of debris at tick 3485. The batch adds income but does not lower that risk.
