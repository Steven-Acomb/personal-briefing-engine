# HUMAN_TODO — what's done, what's in YOUR court

Rewritten 2026-09-09 to match the home_central_ai pattern: agents do the work;
what they need **from Steve** — decisions, input, and human-only tasks (admin
shells, external accounts, phone steps) — lands here. Two parts: the **done
ledger** and **your court** (if it's not in "your court", it's not your job).

- Setting up a fresh clone from scratch → **SETUP.md** (stateless tutorial).
- What's left to *build* → **ROADMAP.md** (Claude's queue, not yours).

---

## Part 1 — ✅ DONE (the ledger)

Completed your-court items and major milestones, newest last. Long entries get
collapsed into one-liners over time.

| When | What |
|---|---|
| 7/8 | Fresh clone stood up on this PC: conda env `personal-briefing-engine`, `.env` keys (Anthropic + OpenAI), config copied; fake-data smoke test + first real Discord digest verified |
| 7/11 | Failure visibility (FAILED markers + rotating log); live config gitignored like `.env`; dead schema fields removed; per-source `context` gloss; CRLF-in-web-form fix |
| 7/11 | Localhost authoring web UI (`python -m web`) — create/edit/delete sources + briefings |
| 7/11 | Decided: reboot survival is the user's problem, no OS-scheduler code (ROADMAP ISSUE-2) |
| 7/12 | Telegram adapter (Telethon) built; **you did the one-time login + API id/hash** and wired real Telegram chats (was §7) |
| 7/12 | `daily-morning` wired to real sources; Task Scheduler `PersonalBriefingDaily` @ 07:00 daily |
| 7/12 | Generic RSS adapter (feedparser) — unlocks blogs / Substacks / trade press |
| 7/13 | Added your twin's + Nick Decker's Substacks, then a 17-feed batch (semis + AI/ML) → `daily-morning` now pools 30 sources; "open with the date" instruction |
| 7/19 | Podcast delivery: `podcast` target (per-briefing RSS feed) + `podcast_server` (Range-capable) |
| 7/27 | Podcast live to your phone end-to-end: **you installed Tailscale + Downcast**, set `podcast_base_url`; Downcast confirmed fetching on-device (Apple Podcasts/Overcast can't) (was §8) |
| 8/22 | Podcast server root returns 200 → killed the hub's false "delivery down" alarm; twitter-purge retired from hub monitoring |
| 9/8 | Per-run provenance sidecars: exact prompt + raw inputs saved per brief; `scheduler.py show <briefing>` traces a brief back to its sources |
| 9/9 | HUMAN_TODO reshaped to ledger + your-court; fresh-clone tutorial split out to SETUP.md |
| 9/9 | Podcast server made reboot-proof: **you registered the `PodcastServer` S4U task** (boot + logon triggers, restart-on-crash); server hardened for no-console launch. Delivery now survives reboots — verified Running + feed 200 local & tunnel |

Recurring (not a task): the daily 07:00 run and podcast delivery just happen. The
only thing that needs you is when something breaks — see SETUP.md § Troubleshooting.

---

## Part 2 — YOUR COURT

**Nothing open right now** (verified against the machine 2026-09-09).

The last item — making the podcast server survive reboots — is done: the
`PodcastServer` S4U scheduled task is registered and Running, so delivery comes
back on its own after a reboot. If it ever *does* stop, it's an incident, not a
todo: see SETUP.md § Troubleshooting ("App can't reach the feed").

*If a question or human-only task comes up in a future session, Claude adds it
here rather than doing it silently.*
