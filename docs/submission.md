# Project submission (owner: Ken)

The game server asks for three things at `POST /v1/company/submission`. You can also paste them into the form on the match website. Organizers can lock submissions without warning, and our own deadline is 2:30 PM.

## Checklist

- [ ] **Record the video** (60 seconds at most) and upload it to Loom, YouTube or Drive, viewable by anyone with the link
- [ ] **Submit early with what we have.** You can update it until it locks
- [ ] **Rewrite the top of `README.md`.** It is still the organizers' template and says nothing about our project
- [ ] **Make the repo public.** Only the repo owner, Lakshya, can do this. Agree on the timing: rivals will be able to read our plan and ledger as soon as it is public
- [ ] Add the final NEV to the notes before the last update

**Before going public:** a pattern search of every branch and all history found no keys or tokens. Teammates' email addresses are visible in the commit history and in some files, as are our Azure tenant and subscription IDs. Those IDs are not passwords, but each teammate should be OK with their email being public.

## Architecture notes (2,000 characters at most)

```text
Banjo Aeronautics runs its space company with a team of AI agents and one rule: only one agent at a time may send live orders.

HOW IT WORKS
- Recorder: a WebSocket ingestor saves every packet to SQLite, because the server keeps only recent ticks. It reconnects by itself and replays what it missed.
- Operations agent (Claude Code): plans and flies missions. Each order has an idempotency key and counts as done only when its receipt says so.
- Repair bot: plain Python, checks station health every tick and sends batched repairs.
- Advisers that cannot send orders: a CFO agent on Azure, an R&D agent (Opus with Haiku specialists) and a crisis monitor.
- Shared memory: a game plan and an action ledger in Git. Every agent reads them before acting and logs costs, results and mistakes.
- Banjoberg: our DuckDB store of match history on Azure. Agents query it with SQL, and other teams can buy access.

FLIGHT SOFTWARE
Our own ascent guidance, reentry and station-control programs. We check them with a VM linter, a local RK4 simulator and seeded wind and thrust variations before paying for the official stand. A Lambert solver finds departure windows.

WHAT WE LEARNED
We took first place with orbital compute, then lost 21 stations when low-orbit debris rose from 3 t to over 150 t. Our only repair station in that orbit ran out of battery. We recorded the cause, changed the plan and moved to clean orbits. A server update then removed a value our launch code read, and we lost a rocket. Two agents found the cause independently. We fixed it, passed two official tests and flew again.

We now refuel in orbit: two fuel rockets supply a third, which carried three stations to EML-4, where there is almost no debris.

CAPITAL
We check payback before each mission, start with one small group, measure real income and only then add more. We hold a cash reserve and have no debt.
```

## One-minute video

| Seconds | Show | Say |
|---|---|---|
| 0 to 10 | Leaderboard with us in first | "We're Banjo Aeronautics. A team of AI agents runs our space company." |
| 10 to 25 | The ledger and game plan on GitHub | "One agent sends orders. Others watch money, research and danger. They share one plan and one log, including our mistakes." |
| 25 to 40 | Dashboard, or the debris alerts | "Debris destroyed 21 of our stations. The agents recorded why, and changed the strategy." |
| 40 to 52 | Receipts from `heavy-30`, `31` and `32`, then the three stations at EML-4 | "So we learned to refuel in orbit, and moved to a place with almost no debris." |
| 52 to 60 | Income before and after | "We test small, measure, then scale." |
