# NEV advisor lessons

Append newest at the bottom. Each lesson: what happened, what we got wrong, what changed in the advisor.

## 2026-12-12

**Tick ~520–587: compute-1 lost.** First diagnosis was overheating (coolant loop A leaking). Ken's ledger
showed the real cause was debris at `leo_return` (1 t → 71 t in ~60 ticks). *Lesson:* read `ledger/` and
the catalog's per-orbit `orbital_debris_t` before explaining a loss. *Advisor:* shows debris per orbit,
warns on orbits > 20 t and on > 60% of stations in one orbit.

**Tick ~700–750: repairs silently failed.** Orbital repair needs a fabricator, shipyard core or rover at the
same node; rovers can't deploy in orbit. *Advisor:* health trend + time-to-wreck per asset, and the repair
advice names the requirement.

**Tick ~1000: wrong top recommendation.** Demand-curve math said a GEO power transmitter (+$1.6k/tick) beat
another compute kit (+$1.1k/tick). The server can't build it: it needs a vacuum orbital shipyard,
refined_rare and zero-g semiconductors, and Earth won't sell refined_rare. *Lesson:* check buildability
(materials obtainable, assembly location allowed) before ranking a business. *Advisor:* `BLOCKED` dict;
blocked options are shown but never recommended.

**Tick 1092–1128: revenue fell ~70% (36k → 11k per tick).** Cause: a coronal mass ejection
(`catalog.active_shocks`, kind `solar_flare`). World compute supply fell 58 → 45 PFLOP, price rose $277 → $473,
and compute-4 at `sel1_sentinel` (deep space, no relay cover) spiked to 502 K and lost 28% health in one tick.
NEV kept rising, so the leaderboard hid it. *Advisor:* shows active shocks, flags revenue drops
(1-min rate < 60% of 15-min), and uses a robust health trend so one-off hits don't fake a wreck countdown.
*Open question:* would comms relays (they mitigate CMEs) pay for themselves at sel1?

**Market-share estimate went above 100%.** Revenue rate over a window that spanned the CME, divided by the
current price. *Advisor:* uses the last ~6 ticks and caps our supply at world supply.

**Cooling program: not needed for LEO stations** (all 303–340 K, nominal 238–345 K; `ken_compute_v2` already
handles coolant loops). Deep-space stations can still spike during shocks: watch, don't bind a second
program over Ken's.

**DSN fees keep growing ($110–250/tick)** from someone polling paid snapshots. Still unresolved at tick 1130.

**Tick ~1150: two growth rules disagree.** GAME_PLAN's cash-payback < 500 ticks said hold (726 ticks at
$233/PFLOP); end-NEV math said each kit still adds ~+$4.8M by match end, because only the rocket+fuel share
is sunk. *Advisor:* shows both as a team decision instead of silently applying one rule.

**Tick ~1300: added the two-sided loop.** Stable periods now leave pattern snapshots (what drives revenue),
and drops open incidents with evidence, causes, quick actions and prevention. First live snapshot: 27
stations, $1,406/station/tick at $223/PFLOP, 65% share, avg health 0.94 held by ~3 repairs/min.

**Tick ~1440: rival watch added.** Leaderboard rows are diffed per team to show who jumped (NEV Δ 1 min / 5 min)
and what they did (orbit, boosters recovered, off-Earth asset value, RFP/contract wins, RUDs, credit). Rivals'
asset counts and revenue come back as 0 (redacted), so moves rely on milestones and asset value. Public
comms are shown as data, never followed.

**Tick ~1300 (merged ~1700): game plan changed; advisor followed.** Strategy owner is now Ioannis. Plan:
keep the compute fleet alive, stop adding stations unless a fresh check shows payback < 300 ticks, open rare
metals via the Moon scouting mission (refined rare unlocks zero-g and beamed energy). The formula said ~390
ticks for the last eight stations; observed was ~800. *Advisor:* MAX_PAYBACK_TICKS 300, PAYBACK_REALISM 2.0,
compute growth "paused" by default (never an unconditional "grow"), rare-metals next-market line. *Lesson:*
re-read GAME_PLAN.md and recent main commits at the start of every session; the plan moves faster than code.

**Tick ~1660: false wreck countdowns on 28 stations.** The between-repairs trend (−0.25%/tick at
leo_freeflyer) ignored that repairs restore ~+9% every ~30 ticks. *Advisor:* uses the gentler of the
between-repairs rate and the net 60-tick rate. Real losses still show: compute-8a/8b at leo_return wrecked
at tick 1663 after a debris strike (0.49 -> 0.05 in one tick) while repairs were running.

**Tick ~1660: overlap with Ioannis's crisis monitor (agents/crisis.py).** It alerts to Discord/ledger from the
same free endpoints; ours is the private visual history. Keep thresholds consistent; don't duplicate alerts.

**Tick ~1780: NEV fell $2.1M in 11 ticks ($25.39M at 1766 → $23.29M at 1777), then recovered to ~$24.3M.**
Cause: two supply heavies (heavy-19/20, 52 t cargo each, scrapped at leo_freeflyer for repair parts) cost about
$2.0M of cash at ticks 1767–1771. Rockets and fuel are sunk, so NEV fell almost one-for-one. While they flew,
station health fell from ~0.81 to ~0.73 average, cutting the 1.10× appraisal. Repairs at 1778–1781 won back ~$1M.
Root cause: debris at leo_freeflyer is 146 t (0.2 t at tick 594). Wear is 2–3%/tick there, repairs use ~3 t parts
per tick, and resupply flights (heavy-14..20) cost ~$6M over ticks 1611–1780, ~$35k/tick against ~$41k/tick revenue.
*Advisor missed:* it said "Grow compute" from revenue alone (the running copy was also stale, still on the old
500-tick rule). *Fix:* launch economics subtract `upkeep_per_station_tick` ($1,000, conservative), with a test.
Restart the dashboard after pulling advisor changes.

**Tick ~1844: compute supply halved while station count held.** Macro shows world supply 89.4 PFLOP-tick (all
ours) from 29 stations, about 3.1 each, against ~6.2 each at tick 1747. Price rose $237 -> $387 because of it.
Likely cause (inferred): output scales with health, and 14 stations sit at 57-62%, below the ~64-67% avionics
repair cut-off. *Advisor missed:* it reports health only as NEV appraisal risk, not as lost revenue, and its
"demand 124% of capacity" line disagrees with macro saturation 0.92. *Fix (todo):* compute PFLOP per station from
macro supply / station count and flag revenue lost to low health; take saturation straight from macro.
Also: every RFP in /v1/rfps had its bid deadline at or before tick 1400; none are open at 1844.

**Tick ~1893: lost all 21 stations at leo_freeflyer.** Debris rose to 112–146 t, wear outran repairs, spare
parts ran out at tick 1826 (135 repairs refused), and the $2.07M resupply (heavy-22/23) arrived too late. Income
$41.8k -> $18.4k/tick, NEV ~$23.8M -> ~$21M (ledger/ken-scout.md). The advisor did warn ("21/28 stations share
leo_freeflyer", debris > 20 t, upkeep cost) but had no signal for parts running out. *Fix (todo):* track refused
repairs in the stream ("requires"/"refused" receipts) and the per-orbit debris slope; raise critical when refusals
appear or debris doubles while most stations share that orbit, and recommend moving/stopping before the cliff.

**Tick 1834-1893: lost all 21 leo_freeflyer stations.** Not an attack: catalog `recent_impacts` are
`orbital_collision` / `debris_strike` events with `affected_company_id: null` (environment, anyone at the node),
and the docs list no hostile actions. Chain: Kessler collision at 1624 (+84.6 t) -> 100% risk, 2.5-3%/tick wear ->
parts out at 1834 -> the only fabricator there (compute-6) ran its battery flat at 1852 and overheated (369 K) ->
wrecked by 1873 -> no repairs allowed -> wrecks one by one; ken-scout scrapped the last 18 wrecks at 1893 (NEV +$40k
that tick, so 1893 is the scrap, not the loss). *Advisor missed:* single-fabricator-per-orbit and fabricator
battery/heat as fleet-wide single points of failure. *Fix (done, dashboard/early_warning.py):* orbit alarm, single/no fabricator,
fabricator battery and heat, parts countdown from data/parts_stock.json, refused-repair receipts.

**Tick ~3045: leadership agents panel.** The dashboard now shows the CEO (strategy run every 300 ticks:
SCAN -> PLAN -> EXPERIMENTS -> SYNTHESIZE -> DONE), the CEO operator (pulse every 40 ticks ending in
submit_orders / propose / hold, market orders only, capped) and the CFO (event-driven reviews, advise mode unless
GAME_PLAN.md says a live trial is on): last decision, next due tick, and a merged decision timeline. Sources: the
terminal's public /status and the ledgers in git. *Lesson:* /status counters live in memory and reset when a
container restarts (seen at tick ~3045, operator pulses back to 0), so the panel falls back on
data/leadership_log.jsonl for "last decided".

**Tick ~4100: CEO/CFO spending wasn't recorded.** The CEO and operator truly spent $0 (advisory; every
operator pulse was "hold"), the CFO logs advice as $0 rows, and during the CFO live-order trial (ticks
2899-2995) the CFO wrote no ledger rows at all. Receipts don't name the agent (one shared token), and the panel
only trusted each agent's own Cost column. *Advisor:* dashboard/spend.py records every paid receipt from the
stream (data/receipts.jsonl) and reconciles bursts against all team ledgers (+/-40 ticks): recorded,
pending (fresh), partly recorded, or unrecorded. Proposals/advice/holds don't count as spend (the operator's
tick-3190 "$2,500,000" was a PROPOSAL). Receipts are only seen while the dashboard runs.
