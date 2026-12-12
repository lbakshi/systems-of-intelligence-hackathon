# Don't hold leo_return closed for 685 ticks around the probes: fit compute groups into the 3530–3895 gap

> **Proposal only.** Written by the R&D agent (claude-opus-5-5 with claude-haiku-5-5 specialists) at tick 2736. Woken by: game plan, handoff or a mission file changed. No orders were sent; a human decides.

**Recommendation:** Cut the leo_return probe hold (ticks 3345–4030) down to two short holds, 3390–3530 and 3895–4035. Keep the pipeline flying compute groups before 3345 and again inside 3530–3895. A fourth group still earns about 11 times its $2.3M cost by match end, so each group pushed back 470 ticks costs us about $1.5M of income.

## Recommendation
Shorten the leo_return hold for the deep-space probes from one 685-tick block (3345–4030) to two short holds:
- **3390–3530** for deep-40 (launch 3400, burn 3480, backups up to 3520)
- **3895–4035** for deep-41 (launch 3905, burn 3985, backups up to 4025)

Let `pipeline.py` keep sending compute groups up to 3345, and again inside **3530–3895**. That gap is 365 ticks long. A group has needed about 100 ticks of leo_return time (group 3 held 2638–2740), so at least one group fits in the gap.

## Numbers
- **Market now** (demand_curve, tick ~2750): world compute supply is 239.8 units and the price is $230. I assumed our supply is 106 units, which counts group 3 as delivered (unverified).
- **What group 4 adds:** with 21.8 more units, the price falls to $218.6. Our income goes from $24.39k to $27.94k per tick, so **+$3.55k/tick**.
- **Even if rivals double their supply** (from about 134 to 268 units), group 4 still adds about **+$3.0k/tick**. That is my estimate from the same formula.
- **Against the 3× rule:** at the $2.3M group cost from the receipts, and with about 7,100 earning ticks left after arrival, a group brings in **$21–25M, 9–11 times its cost**. The market doesn't stop us. The rule only starts to stop groups that arrive after about **tick 7,700**, when a group adding about $3k/tick has fewer than 2,300 ticks left to earn three times its cost.
- **What the hold costs:** each group that waits from about tick 3560 until after 4030 loses about 470 ticks × $3.3k ≈ **$1.5M**, and every later group slips by the same amount. The 3530–3895 gap is never used by the probes.
- **Worst case:** a compute operation clashes with a probe operation at leo_return, for example over refuel storage, and we miss a probe burn. That puts up to about $2M of the $4M probe budget at risk. The buffers above (10 ticks before each launch, 10 ticks after the last backup burn) are meant to prevent this.

## Checklist before any new kind of mission
1. **Will the server sell us everything?** Yes. This is the same three-launch group that has flown three times, with the same kits, fuel and avionics.
2. **Can it be built on Earth?** Yes. Compute-High-1 kits have been built three times.
3. **Is there an affordable window?** EML4 windows have come about every 30–40 ticks (2472, 2476, 2508, 2544, 2570 in the CFO list). **Unverified for 3530–3895:** run `transfer_window` from leo_return to eml4_shipyard over 3540:3880 for free before planning.
4. **Has each step worked once?** Yes. The heavy launch code is 9 for 9, and refuel, transfer and deployment have each worked. What's new is only the scheduling next to the probes.
5. **Does it pay back in time?** Yes, 9–11× by match end (see above).

## Still unknown
- **Why leo_return was held for the whole block.** If the reason is order-lock or depot storage, not the server, the short holds are safe. Cheapest test: ask ken-scout what conflict the full hold is meant to avoid.
- **Hydrogen storage at leo_return.** A refuel was refused at 16.84 t against 17.00 t needed. A compute group and a probe must not both rely on the depot's hydrogen at the same time.
- **Whether group 3 is delivered.** Supply rose about 35 units since tick 2747, which fits a delivery, but check the ledger before relying on 106 units.
- **Half-fleet limit.** Group 4 at EML4 would put 12 of 19 stations there. Ken still has to decide whether the gap group goes to `sel1_sentinel` instead.
- **Repairs.** The worst station health is 64% (alert at tick 2721). Check this before adding stations, because a full fleet depends on repairs keeping up.

