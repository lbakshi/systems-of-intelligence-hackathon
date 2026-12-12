# Fly compute group 5 to eml4_shipyard before the Malapert base. Group 5 adds about $8M of NEV by tick 9000; Malapert cost

> **Proposal only.** Written by the R&D agent (claude-opus-5-5 with claude-haiku-5-5 specialists) at tick 3570. Woken by: game plan, handoff or a mission file changed. No orders were sent; a human decides.

**Recommendation:** Approve compute group 5 (2 Compute-High-1 + 1 repair station to eml4_shipyard, about $2.2M, same kit set as group 4). Fly it in the leo_return gap before the Ryugu launch at 3915; our solver's best departure is tick 3806 at 4.51 km/s. It should add about $3.0k/tick now and about $1.3–1.9k/tick if rival supply keeps growing, so it pays back in roughly 730–1,200 ticks and nets about $8M by tick 9000. Rank Malapert below it. Malapert earns almost nothing, and once the hardware's 1.10x credit is counted it probably lowers NEV by about $1.5–2M.

## Recommendation
**Approve compute group 5 now. Keep Malapert as a judging item and fly it only if leo_return and ken-scout's time are still free after group 5.** Cash does not decide this: we hold $39.4M against the $10M floor. What decides it is which mission gets the leo_return slot before 3915, and which one adds NEV.

| | Group 5 (compute, eml4) | Malapert base |
|---|---|---|
| Cost | ~$2.2M (group 4 receipts: $2,187,687) | up to $2.5M |
| Income | +$3.0k/tick at today's supply; +$1.8k if rivals reach 1,000 units; +$1.3k at 1,600 | ~0 |
| Payback | ~730 ticks now, ~1,200 if rivals grow | never, in cash |
| Value at tick 9000 (estimate) | ~$10M of income minus $2.2M ≈ **+$8M** | −rockets and fuel (~$1.5–2M), partly offset by kits counted at 1.10x |
| Worst case | Burn refused: costs $0 and we wait for the next window. Lose the carrier: about −$2.2M | lands badly: about −$2.5M |

**Inputs (from the sim's price formula, my arithmetic).** P = 620 / (1 + 0.65·S/103.4). World supply S is 524 today, of which we supply about 125 and rivals about 399. Group 4 measured +26.6 units.
- Today: 125 × $144.4 = $18.05k/tick. With 151.6 units at $138.9 it becomes $21.06k, so **+$3.0k/tick**.
- Rival supply rose 123 → 279 → ~399 at ticks 2747, 3004 and 3570. That is slowing, now about +22 units per 100 ticks, which projects to ~1,600 by tick 9000.
- At 1,000 rival units the group adds +$1.8k/tick; at 1,600 it adds +$1.3k/tick. Averaged over ~5,200 earning ticks that is about $1.9k/tick, or ~$10M.
- Group 6 would add only about 5% less, because we are under a quarter of supply. More groups keep paying while they arrive before about tick 7000: $2.2M ÷ $1.5k ≈ 1,470 ticks short of 9000. **The $250 price floor in the game plan is out of date** (the ceo-operator said the same at tick 3190). Use payback to tick 9000 instead.

**Rival check.** Over ticks 3346–3575, Orbital Foundry gained $12.0k NEV/tick and we gained $11.3k. Our lead is $36.8M, so it would need about $6.8k/tick more than us to catch up by tick 9000. No threat. Income helps more than the judging milestones do.

## Checklist (group 5)
1. **Will the server sell every ingredient?** Yes. The same kits, rockets and propellant were bought for group 4 at ticks 3242–3256. Re-check the hydrogen shortfall at leo_return the CFO flagged (ledger ken-cfo, tick 3495) before buying the tanker.
2. **Can it be built on Earth?** Yes, four times. Build the kits first and buy rockets only once the builds succeed.
3. **Is there an affordable window?** Our solver found 3806, 360 h, **4.51 km/s, unverified.** It has run ~20% low before (pilot: 4.06 estimated, 4.909 charged), so plan propellant for ~5.4 km/s. The cheapest test is to ask the server for a burn quote on the first carrier before launching the tankers. If the margin isn't there, use the CFO's windows in ledger ken-cfo 3495. Everything must clear leo_return before the Ryugu launch at 3915.
4. **Has each step worked once?** Yes. Launch, refuel, transfer, deploy and repair have all worked, and group 4 started earning at 3319.
5. **Does it pay back at today's price?** Yes, in ~730 ticks, and by about tick 4,900 even if rival supply grows as projected.

## Why Malapert ranks lower (unverified points)
- The rules confirm "1.10x active placement value" for off-Earth infrastructure, but they don't define placement value or say whether unused kits and spent stages count. Our books show only $5.0M of infrastructure after more than $9M spent on groups, which suggests only the kits are credited, not the rockets or fuel. So most of Malapert's cost leaves NEV. The same is true of group 5's rockets, but group 5 earns that back.
- The value of the Malapert ground is unknown, its night-power mine test failed, and it competes for the leo_return slots at 4140 and 4245. That leaves the Ryugu backups at 4025 as the only buffer.

## Still unknown
- What the server will actually charge for the 3806 burn, and whether the propellant margin holds.
- How rival compute supply will grow. If it goes above ~2,000 units before tick 5000, re-measure before starting group 6.
- Whether eml4 debris stays near zero with ~15 of our stations there. Check before every launch, as usual.

