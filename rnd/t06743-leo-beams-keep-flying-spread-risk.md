# GEO is gone, so withdraw my tick-6420 memo. Keep flying LEO beam rockets, about one every 30 ticks, while leo_freeflyer 

> **Proposal only.** Written by the R&D agent (claude-opus-5-5 with claude-haiku-5-5 specialists) at tick 6743. Woken by: game plan, handoff or a mission file changed. No orders were sent; a human decides.

**Recommendation:** Withdraw my tick-6420 GEO memo. After heavy-525, keep flying one six-beam rocket (about $1.25M) to leo_freeflyer roughly every 30 ticks, up to 3 more (about $3.75M). Each adds about +$2.7k per tick now, or about +$1.9k if rivals double their beam supply, so each pays back in 450–650 ticks and returns about $4–6M by tick 9000. Put a second repair station and 10+ t of avionics on the first of them. Stop if freeflyer debris goes over 10 t, collision risk over 40%, or the last rocket measures under +$1.5k per tick.

## Recommendation
After heavy-525 (six beams to `leo_freeflyer`, already started by the CFO at tick 6721), fly **up to 3 more six-Beam-O1 rockets to `leo_freeflyer`**. Fly them one at a time, about 30 ticks apart, the same way heavy-524 flew (by hand, no tankers; ledger ken-cfo 6686). **The first of them carries a second Compute-Fab-1 repair station plus 10 t of avionics and 4 t of silicon.** Nothing goes to `leo_return`: its debris is 22.7 t and collision risk 100% (catalog, tick 6743).

| | Per rocket |
|---|---|
| Cost | about $1.25M (heavy-523 receipts: $1,250,450). About $0.6M of that is kits, which count at 1.1× while they work |
| Gain now | **+$2.75k per tick**: our supply 25.6 → 35.8 MWh, price $298 → $290, our income $7.6k → $10.4k (demand_curve tool, 1.7 MWh per beam as measured at leo_return) |
| Gain if rivals double to about 250 MWh | about +$1.9k per tick (estimate: price about $222) |
| Payback | 450–650 ticks |
| Value by tick 9000 | about $4–6M per rocket (2,200 earning ticks), plus kit value while they survive |
| Worst case | freeflyer cascades as it did at tick ~1870 (3 t to 150 t). We lose about $1.25M per rocket, less what it earned first. With 4 rockets there, that is about $5M at risk, 7% of NEV |

**Why beams and not compute:** compute is $120 and 641% full, so a group adds well under $1k per tick per $1M. Beams are 86% full, and each rocket returns roughly 3–4 times what a compute group does per dollar.

**Why now:** world beam supply went from 57 MWh (tick 6583) to 137 MWh (6747) as everyone rebuilds in low orbit after GEO. Each rocket we delay earns against a lower price. Every MWh we add also lowers rivals' beam income.

## The rival: the straight line overstates the threat
Orbital Foundry's "$40k per tick, passes us at 8168" is a rebound. From Banjoberg: $32.5M at tick 6441, down to $30.3M at 6583 (the GEO loss), $33.1M at 6681 and $35.1M now. Over 300 ticks it gains $10k per tick. Our income is about $27k per tick (compute about $19k, beams $7.6k); we net $15k per tick because we are buying rockets. Its rise since 6583 matches the beam supply recovery, so it is probably rebuilding beams (**unverified**). If so, our beams also take share from it. Recheck at tick ~6850: if it still gains over $25k per tick, its growth is real and the pace above should double.

## Risk controls
- Two repair stations at freeflyer once 14+ beams are there. 21 stations died there before because one repairer ran flat.
- Check freeflyer debris every wake. Stop at 10 t (it is 4.6 t now, risk 18%).
- A third LEO orbit, `leo_equatorial` (14.6 t debris, risk 45%), is **not** a good spread choice today.
- **Unverified:** that freeflyer beams produce the same 1.7 MWh as those at leo_return (it shows solar_flux 0 in parts of its orbit). **Cheapest test:** compare beam-524a..d revenue per beam with beam-522 over 20 ticks before launching rocket 6.

## Not known
What Orbital Foundry sells, and how fast rival beam supply keeps growing (it was about 0.5–2 MWh per tick over the last 160 ticks).
