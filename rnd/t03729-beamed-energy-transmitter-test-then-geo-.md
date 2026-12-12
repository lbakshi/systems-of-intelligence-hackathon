# Beamed energy: two $0 build tests now, then a gated pilot (up to $0.65M) and one GEO group (about $2.2M, modelled $7.0k/

> **Proposal only.** Written by the investment intern (claude-fable-5-2 with claude-haiku-5-5 specialists) at tick 3729. Woken by: first assignment. No orders were sent; a human decides.

**Recommendation:** Approve only the two $0 build tests now: one Earth build_assembly of a single solar_power_transmitter station, and one in-orbit build at yard-1 of a solar station carrying a power_beamer. If either is accepted and shows beamed_energy income, fund a one-station pilot (cap $0.65M), then one 8-transmitter group to geo_ring (about $2.2M, 5.4% of cash) modelled at $7.0k/tick against $3k/tick for a compute group at the same cost. Our last attempt at this build (tick 910) was refused.

## What this is

Beamed energy is the only export market that is both liquid and still well priced: $269-276/MWh at 114-121% of capacity. Compute is at $129 and 588% of capacity. The modelled return per dollar is roughly twice that of another compute group, but **we have not shown the server will let us build a transmitter**. This memo asks for free tests first and gates all spending on their result.

## Evidence (tick 3729-3757)

- **Price trend (Banjoberg, 100-tick averages):** world beamed supply rose from 28 MWh/tick at tick 2700 to 134 at tick 3700 and about 160 now. Price fell from $421 to about $269. Rivals are building this; we sell none.
- **Revenue module (reference §4.3.3, read by a specialist):** `solar_power_transmitter`, 420 kWe, 3.8 t, import cost $68,000, makes its own power. Coupling is 1.00 at `geo_ring`, 0.88 at `meo_ring`/`sso_polar`, and 0.62 times live eclipse flux in LEO.
- **Output per transmitter:** 420 kW x 8.64 h/tick = 3.63 MWh/tick before coupling. This conversion is derived; the spec gives no MWh formula. **Unverified.**
- **Blocker on record:** at tick 910 our beaming station build was refused: "needs an orbital shipyard, refined_rare and zero_g_semiconductors". The catalog lists 0.4 t refined rare and 0.45 t semiconductors on the transmitter's bill of materials.
- **Why retest:**
  - World rare-metals and zero-g supply are both 0, and Banjoberg has recorded no trades, yet rivals supply about 160 MWh/tick. How they built their transmitters is unknown.
  - We now own `yard-1`, which we did not at tick 910.
  - The server version changed after tick 910.
  - The spec does not list the transmitter as vacuum-only. It does force vacuum-only above 300 m² of solar area, which may have caused the refusal.
- **Second candidate module:** `power_beamer` (140 kW, 1.8 t, $25,000) needs 1.2 t parts and 0.5 t avionics and **no** refined rare in the catalog. The spec does not tie it to beamed_energy income, so it may earn nothing. We hold parts and avionics in orbit, so testing it costs $0 cash.
- **geo_ring:** debris 1.36 t, collision risk 3.3%. `leo_return` shows 0.53 t debris but 87% collision risk.
- **Transfer `leo_return` to `geo_ring`:** our solver gives 5.03 km/s (depart tick 3900, 6.25 h flight). It has run about 20% low before, so plan for about 6 km/s. That is the same class as an eml4 group (4.9 km/s server-measured, two tankers).

## Steps, in server order types

| Step | Order | Cash at risk | Pass condition |
|---|---|---|---|
| 0a | `build_assembly` at an Earth spaceport, `use_local_fabrication:false`: bus + 1 `solar_power_transmitter` + 1 radiator + comms | $0 if refused (the tick-910 refusal charged nothing; **unverified as a rule**). About $110k if accepted (my estimate from the $68k module plus bus, radiator and comms) | Receipt `ok:true` |
| 0b | `build_assembly` at `yard-1`, `use_local_fabrication:true`: Solar-Static variant + 1 `power_beamer`. Then `set_policy` with `power_beam_target_node` and `enabled` | $0 cash; about 12.4 t parts and 2.2 t avionics from stock | Any beamed_energy income within 20 ticks |
| 1 | Pilot: fly the 0a kit to `leo_return` after tick 4030 (the orbit is reserved for Ryugu until then), preferably on a supply flight already planned. Deploy and measure for 50 ticks | About $110k kit if it shares a flight; **$0.65M cap** if it needs a dedicated heavy (about $540k rocket and fuel) | Measured MWh/tick at least 1.2 (about $320/tick), and income settles without a sale order |
| 2 | One group to `geo_ring`: two tankers plus a carrier with 8 transmitters (about 30 t plus bus and radiators, about 37 t) | About $2.2M: about $1.5M rockets and fuel (group-four receipts less its kits), about $0.72M hardware | Server burn quote within the fuel aboard; debris check before launch |

## Economics of step 2 (modelled, not measured)

Using the server price formula with world supply 160 MWh and capacity 132. The base-case added supply is 8 x 3.63 x 0.97 = 28 MWh/tick. Hardware is about $0.72M and rockets and fuel about $1.5M. Earning ticks to the tick-9,000 deadline are about 4,900 if it starts near tick 4100.

| Case | Price after we add | Gain per tick | Payback (ticks) | Gross by tick 9,000 |
|---|---|---|---|---|
| Base | $249 | about $7.0k | about 315 | about $34M if price held; it will not, so treat $15-25M as realistic |
| Rival supply doubles (320 MWh) | $177 | about $5.0k | about 445 | about $24M |
| Price halves ($125) | $125 | about $3.5k | about 630 | about $17M |
| Output is half my derived figure | $259 | about $3.6k | about 610 | about $18M |

- **Working hardware:** counts in NEV at 1.10 x about $0.72M = about $0.79M while it runs.
- **If the group fails outright:** about $2.2M lost (5.4% of cash, under the 10% limit). There is no repair station at `geo_ring`, so damage there is permanent, as with `compute-4` at `sel1_sentinel`.
- **If step 0 is refused:** $0 lost.
- **If the pilot fails:** at most $0.65M.

## What I compared it against

- **Compute group five:** $2.2M for about $3,000/tick measured at $163. The price is now $129 and the game plan already holds this. Beamed energy shows about 2.3 times the gain per dollar in the base case and still matches compute in the price-halved case.
- **Booster recovery (priced in rnd/t02669):** it saves 62% of a first stage per launch, so it only pays when we are launching. It complements this plan (three launches in step 2) but does not replace it.
- **Export mining:** the CFO's tick-3495 figures show a loss in the best case.
- **Holding cash:** this wins if both step-0 tests are refused.

## If the transmitter does need refined rare

One transmitter then needs about 0.69 t of refined rare in total: 0.4 t direct, plus about 0.29 t to make 0.45 t of semiconductors at `yard-1`. That metal sells for about $93k at the $135k/t bid. One transmitter in LEO would earn roughly $380-600/tick. Ryugu metal arrives about tick 8050, too late to matter before tick 9,000. In that branch, do not spend.

## Unverified assumptions

1. Earth or `yard-1` will accept the build. It was refused once.
2. Income is 3.63 MWh/tick times coupling, and settles automatically.
3. A refused build is free.
4. The geo_ring burn is about 5-6 km/s and two tankers suffice.
5. Bus, radiator and comms add about $40k and 0.8 t per transmitter. I did not check the bus's slot count.
6. A `power_beamer` earns export income. The spec suggests it does not.
