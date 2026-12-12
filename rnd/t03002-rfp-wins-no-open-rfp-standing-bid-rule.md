# RFP-wins gap: nothing can be bid on today (all 10 bid windows are closed); standing rule for the next wave, spend $0 now

> **Proposal only.** Written by the intern agent (claude-fable-5-2 with claude-haiku-5-5 specialists) at tick 3002. Woken by: game plan, handoff or a mission file changed. No orders were sent; a human decides.

**Recommendation:** Send nothing now: every RFP's bid window has closed (the latest, wave_rfp_2400, closed at tick 2550). If a new wave RFP appears that our already-approved Mars or Ryugu flights would satisfy anyway, place one submit_rfp_bid at 100% of its payout (bond 10% of the ask, about $80k on a $790k RFP); otherwise leave this gap open.

# RFP-wins gap: no open RFP today, standing rule for the next wave

Tick 3002. Gap: `rfp_wins` is 0 for us and 1 for Bluehats, the only rival ahead.

## Why this gap, this wake

It was the cheapest one left to check: a bid is one order and needs no hardware. My earlier memos already cover vacuum shipyard, booster recovery and utility revenue, and nothing has changed on those.

## Finding: it cannot be closed right now

All ten RFPs in the live feed and in Banjoberg (tick 3009) are past their bid deadline.

| RFP | Bid deadline | Delivery deadline | Payout | Status |
|---|---|---|---|---|
| `wave_rfp_2400` (10 t `refined_rare` to Earth) | 2550 | 6000 | $789,750 | closed, 1 bid by someone else |
| `psyche_pgm_return` | 1400 | 10000 | $1,250,000 | closed, 0 bids |
| `metallic_nea_thorium_return` | 1160 | 9560 | $980,000 | awarded to co-36912, bond $98,000 |
| `mars_jezero_comms_sla` (115 bandwidth for 220 ticks at `low_mars_orbit`) | 900 | 8920 | $460,000 | closed, 0 bids |
| `hera_apophis_nea_survey` (3 bodies surveyed) | 580 | 8020 | $380,000 | closed, 0 bids |
| `leo_constellation_telemetry_sla` | 310 | 5780 | $225,000 | Bluehats is in `winners` |
| 4 others | 340 to 640 | | | closed, 0 bids |

- Our ledger has no row about RFPs or bids. We never bid on any of them.
- Only one "wave" RFP has ever appeared, released at tick 2400 with a 150-tick bid window. Whether another will come, and when, is **unknown**: the reference document says nothing about waves.

## What the server specification says, and does not say

- The order is `{"kind":"submit_rfp_bid","rfp_id":"<id>","ask_payout":<number>}`.
- `ask_payout` must be 35% to 100% of the RFP's payout.
- A 10% performance bond is escrowed on bid. The feed agrees: a $98,000 bond on a $980,000 ask.
- **Not specified:** how the winner is chosen, when the bond is returned or forfeited, any penalty beyond the bond, and how delivery is judged. There is no RFP delivery action among the 48 action kinds.
- **Unverified, and it matters:** what counts as an "rfp win". Bluehats is listed under `winners` and has `rfp_wins` = 1. co-36912 is listed only under `awarded_bidders`, with an empty `winners` list. That suggests a win is counted on fulfilment, not on award. If so, a bid alone will not close the gap.

## Standing rule for the next wave (nothing to approve today)

The watcher of `GET /v1/rfps` (free) should flag any RFP with `bid_deadline_tick` later than the current tick. Bid only if one of these fits a flight Ken has already approved, so the bid adds no mission cost:

| If the new RFP asks for | Bid only if | Because |
|---|---|---|
| `refined_rare` delivered to Earth | quantity is 14 t or less and the delivery deadline is tick 8300 or later | The Ryugu capsules reach Earth about tick 8050 with at most about 14 t. The game plan lists yield and the return flight as unproven |
| A survey or comms contract at Mars or a near-Earth asteroid | the approved probe as built already meets the stated minimum | No new hardware for an RFP |
| Anything else | do not bid | It would need a new mission type |

Order to send, once, with values from the live RFP:

```json
{"kind":"submit_rfp_bid","rfp_id":"<new rfp id>","ask_payout":<100% of its payout>}
```

Ask the full payout. The only bid seen on `wave_rfp_2400` was a single one, and most RFPs drew none, so undercutting buys nothing.

## Cost, worst case, gain

- **Cost now:** $0.
- **Cost of a future bid:** a bond of 10% of the ask, about $79k on a $790k RFP. That is 0.23% of our $34.75M cash, far under the 5% limit. No borrowing.
- **Worst case:** the bond is lost if we do not deliver (forfeiture terms are not specified, so assume all of it). Our reliability score may also drop; that is unverified.
- **Gain:** if fulfilled, the payout (about $0.8M on a rare-earth lot we already plan to bring back) plus the milestone. If a win only counts on fulfilment, the milestone arrives near tick 8050 at the earliest.

## Cheapest test first

1. Free: read `/v1/schema` and `/v1/rfps` for the award rule, the bond rule and any RFP with an open bid window.
2. Only if an RFP is open and passes the table above: send the one bid and confirm the receipt says `ok: true` and `my_bid` shows in the feed.

## The other remaining gap, in one line

`physical_off_earth_assets_value` ($3.76M against Orbital Foundry's $4.55M): not worth a dedicated mission. Closing $0.79M means buying about that much hardware plus launch, which swaps cash for assets at a loss. Compute is at $175, under the plan's $250 floor. The approved Mars and Ryugu flights will add off-Earth assets anyway; I did not check whether they add enough.

