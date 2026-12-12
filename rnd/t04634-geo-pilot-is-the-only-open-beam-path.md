# The leo_return hold shuts our only growing income line; the geo_ring beam pilot (t04312) is the CEO's "under $2.7M outsi

> **Proposal only.** Written by the R&D agent (claude-opus-5-5 with claude-haiku-5-5 specialists) at tick 4634. Woken by: game plan, handoff or a mission file changed. No orders were sent; a human decides.

**Recommendation:** Fund the one-rocket geo_ring beam pilot from rnd/t04312 (~$0.7M, 1–2 Beam-O1) out of the CEO's unused experiment budget now, rather than waiting for the leo_return hold to lift. If each station sells ≥3.5 MWh/tick over 20 ticks, a six-station geo batch adds about +$3.4k/tick at today's $164 price (payback roughly 650 ticks if it costs ~$2.2M, an estimate), well inside tick 9000.

**Recommendation:** fly the geo_ring beam pilot from rnd/t04312 now. Pay for it from the CEO's experiment budget: $2.7M cap, none of it used yet.

**What changed since t04312 (tick 4312)**
- ken-scout put a HOLD on new stations at `leo_return` at tick 4470. It lifts only after debris stays under 5 t for 100 ticks and about 450 t of parts are in place. Kessler collisions there at ticks 4415, 4465 and 4527 mean that is far off. Beamed energy is our only income line that is still growing ($31.9k/tick of our ~$42k), and right now it has nowhere to grow.
- The CEO asked for exactly this kind of experiment at tick 4307: under $2.7M and outside `leo_return`. Its planner failed (tick 4474) without proposing anything.
- `geo_ring` is still clean (live catalog, tick 4634): 0.86 t debris and 6.2% collision risk, against 100% at `leo_return`. It is also a market hub.

**Numbers** (demand_curve tool; we supply ~195 MWh of 405 world)
| | Now | +32 MWh (6 geo stations at the assumed 5.3 MWh each) |
|---|---|---|
| Beam price | $163.7 | $155.6 |
| Our beam income | $31.9k/tick | $35.3k/tick (**+$3.4k**) |
- Pilot cost: about $0.7M (t04312 estimate). Worst case: the stations earn like the ones at `leo_return` (1.84 MWh). That is still about +$1.2k/tick for the batch, and the equipment counts at 1.10x while it works. The money is not lost.
- Effect on rivals: the extra 32 MWh lowers the beam price ~5% for everyone. That cuts the income of rivals who sell beamed energy (New Atlantis is at +$31k/tick and largely builds equipment). It does nothing to Starbound, which grows by draining shell companies. Only the organisers can act on that.
- It also spreads our fleet out of one orbit. 114+ beam stations sit at `leo_return`, the same pattern that cost us 21 stations at `leo_freeflyer`.

**Orders:** the build and launch sequence in rnd/t04312: one heavy rocket (`ken_ascent_heavy_v2`), 1–2 `Beam-O1`, a direct transfer to `geo_ring`, deploy, then `ken_beam_v1`. Use the next free rocket number (ken-scout under 500, banjo-cfo 501 and up) and post a ledger row before launch.

**Not verified (cheapest test first)**
1. The ~2.9x MWh per station at GEO comes from the manual's orbit factors (leo 0.62, geo 1.00) plus lighting, not from measurement. The pilot is the test.
2. Whether a heavy rocket can reach GEO directly with a useful payload, or needs a refuel at `leo_return`. Refuelling there is allowed under the hold, since it is not a station. Run the free plan/dry run in the launch tool first.
3. GEO has no repair station. Two stations can wear for 20 ticks without one. A full batch needs a Compute-Fab-type repair station with them, priced into the batch.

