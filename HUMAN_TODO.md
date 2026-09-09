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

Recurring (not a task): the daily 07:00 run and podcast delivery just happen. The
only thing that needs you is when something breaks — see SETUP.md § Troubleshooting.

---

## Part 2 — YOUR COURT

**Still open (verified against the machine 2026-09-09):**
- **Make the podcast server survive reboots** — the one real outstanding item.

### Make the podcast server survive reboots (admin PowerShell, ~2 min)

**Why it's yours:** the podcast server (`python -m podcast_server`, port 8766 —
what your phone fetches from) currently runs only as a hand-started process, so it
dies on reboot/logout. It's already gone down twice, each time silently stopping
phone delivery until noticed. The durable fix is a Scheduled Task that starts it at
boot and restarts it if it crashes — and registering that (S4U, at-boot) needs an
**elevated** PowerShell. An unelevated shell gets "Access is denied", which is why
Claude can't do it. (Same reason the hub's Steps 11/12 were yours.)

1. Open an **admin** PowerShell: Win+X → **Terminal (Admin)**.
2. Paste (registers the task the way the machine's "keep it online" recipe
   specifies — S4U, at-startup + at-logon, restart-on-crash — and starts it now):
   ```powershell
   $py="C:\Users\Stephen\miniforge3\envs\personal-briefing-engine\python.exe"
   $repo="C:\Users\Stephen\Documents\GitHub\personal-briefing-engine"
   Register-ScheduledTask -TaskName "PodcastServer" -Force `
     -Action    (New-ScheduledTaskAction -Execute $py -Argument "-m podcast_server" -WorkingDirectory $repo) `
     -Trigger   @((New-ScheduledTaskTrigger -AtStartup),(New-ScheduledTaskTrigger -AtLogOn)) `
     -Principal (New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType S4U -RunLevel Limited) `
     -Settings  (New-ScheduledTaskSettingsSet -StartWhenAvailable -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1) -MultipleInstances IgnoreNew)
   Start-ScheduledTask PodcastServer
   ```
3. Verify: `Get-ScheduledTask PodcastServer | Select State` and open
   `http://127.0.0.1:8766/feed/daily-morning.xml` — it should return the feed.
4. Until then: phone delivery drops whenever the process isn't running, and the
   hub's `/status` flags briefing-engine.

---

*Nothing else needs you right now. If a question or human-only task comes up in a
future session, Claude adds it here rather than doing it silently.*
