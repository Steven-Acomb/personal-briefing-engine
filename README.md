# Personal Briefing Engine

A reduced layer over multiple information sources (group chats + research/news)
that boils them into periodic **briefings** — so you review a digest on a
cadence instead of tracking every source directly. Audio (podcast-style) is a
first-class consumption mode; **text is the source of truth and audio is derived
from it.** Personal, single-user side project.

---

## Start here (orientation)

New to the repo — whether a human or a fresh Claude Code session — read these,
in order. Each has a distinct job; this README is just the map.

| Doc | What's in it |
|---|---|
| **[HANDOFF.md](HANDOFF.md)** | The design: vision, the ontology (Source / Briefing / SourceConfig / Brief / IngestedItem), scope decisions, and the non-negotiable security constraints. Read before writing code. |
| **[SETUP.md](SETUP.md)** | The stateless "get a fresh clone running" tutorial — keys, env, Discord/Telegram, podcast. **Start here on a new machine.** |
| **[HUMAN_TODO.md](HUMAN_TODO.md)** | Stateful: what's already done on this machine + what's in your court (human-only tasks — admin shells, accounts). Agents add to it; they don't put their own build queue here. |
| **[ROADMAP.md](ROADMAP.md)** | Current status, known gaps/issues, and remaining work to build, with priorities. **Read before deciding what to build next.** |

---

## Status

Working end-to-end on real data: **Discord + Telegram + RSS ingestion →
cross-source Claude synthesis → text brief → OpenAI TTS → local + podcast-feed
delivery** (a private feed over Tailscale, listened to on the phone via Downcast),
with a SQLite history + incremental per-source watermark, and per-run provenance
sidecars (exact prompt + raw inputs). The framework is data-driven — adding a
source is a config entry, not code.

Runs leave a rotating log (`logs/briefing.log`) and drop a loud
`briefs/FAILED-<briefing>.txt` marker when a source errors, so an expired token
can't silently empty a brief (ROADMAP ISSUE-3).

Not yet built: more research/news adapters (arXiv/HN/GitHub — see ROADMAP's
tiered list) and email/web-page delivery. **Reboot survival is intentionally out
of scope** — `scheduler run` holds no persistent state and missed runs self-heal
via the watermark, so keeping it alive is a per-machine deployment choice, not
this project's job (ROADMAP ISSUE-2). See **ROADMAP.md** for the full list.

---

## Get it running

Full walkthrough (keys, environment, Discord/Telegram, podcast): **SETUP.md**.
Quick version — requires Python ≥ 3.11:

```bash
cp .env.example .env                             # add ANTHROPIC_API_KEY (+ OPENAI_API_KEY for audio)
cp config/sources.toml.example config/sources.toml       # live config is gitignored; edit locally
cp config/briefings.toml.example config/briefings.toml
conda env create -f environment.yml  # or: uv sync  |  or: python -m venv .venv && pip install -e .
conda activate personal-briefing-engine
python run_fake.py --no-audio        # smoke test: a brief from fake data (needs only ANTHROPIC_API_KEY)
```

Config follows the same pattern as `.env`: the tracked `config/*.toml.example`
files are neutral templates; your live `config/*.toml` (with real channel IDs)
are gitignored so they never get committed.

Resync after dependencies change: `conda env update -f environment.yml --prune`.
Dependencies live in `pyproject.toml` (single source of truth); `environment.yml`
just pins Python and installs from it.

---

## Running it

```bash
# dev / audition on fake data (tune the synthesis prompt, try voices)
python run_fake.py                 # + audio;  --no-audio = text only;  --wav = local-playable

# validate a source in isolation (read-only, no cost)
python -m adapters.discord <channel_id> --hours 24
python -m adapters.telegram fetch <chat_id|@username> --hours 24   # after one-time login (HUMAN_TODO §7)
python -m adapters.rss <feed_url> --hours 48                       # RSS/Atom: no auth needed

# real pipeline (needs DISCORD_USER_TOKEN in .env + a real channel in config/sources.toml)
python scheduler.py list                    # briefings + next fire times
python scheduler.py once --briefing NAME    # run one now  (--dry-run = free wiring check)
python scheduler.py run                     # start the scheduling loop (blocks; fires on cron; you keep it alive — ROADMAP ISSUE-2)
python scheduler.py history                 # past briefs (from SQLite)

# authoring UI — edit sources/briefings in a browser instead of hand-editing TOML
python -m web                               # http://127.0.0.1:8765 (localhost only)

# podcast feed/audio server — listen on your phone via Tailscale (HUMAN_TODO §8)
python -m podcast_server                    # http://127.0.0.1:8766 (localhost only)
```

Output → `briefs/` (gitignored): timestamped `.md`/`.mp3` plus a stable
`latest-<briefing>.*` pointer (the "delivery").

---

## Web editor

A localhost UI for editing your sources and briefings in a browser instead of
hand-editing TOML. It's just another editor of the same `config/*.toml` files —
not a separate config store, and **not** the scheduler (cron still runs the
briefings; see ROADMAP ISSUE-2).

```bash
python -m web            # http://127.0.0.1:8765
python -m web --port N   # different port
```

Open <http://127.0.0.1:8765> and you get a dashboard of every briefing and
source with **New / Edit / Delete**:

- **Sources** — id, platform, identifier (channel/chat id, feed url…),
  display name (blank = auto-derived, e.g. `discord/<channel>`), credentials ref
  (the env-var *name*, never the secret), and **context** (a sentence or two on
  what the source *is* — fed into synthesis so briefs interpret it correctly).
- **Briefings** — name, cron schedule, lookback window, output (text/audio),
  delivery, the `synthesis_instruction`, and one or more sources to pool (add /
  remove rows, each with an optional keyword filter).

Notes:
- **Localhost only.** It binds to `127.0.0.1` and is never exposed to the LAN or
  internet — it reads config that references your Discord token by env-var name.
  Don't put it behind a public reverse proxy.
- **Safe writes.** Saves are validated and atomic: the file is written only if it
  parses back cleanly (bad cron / duplicate id / missing field are rejected with
  the original untouched), and comments/formatting in your TOML are preserved. So
  hand-edits and UI-edits coexist, and a save can't corrupt a briefing mid-run.
- **Deleting a source that a briefing still uses is blocked** — remove it from the
  briefing first.
- Changes take effect on the next run; the app doesn't need a restart.

---

## Layout

```
core/
  models.py       # the ontology: Source, Briefing, SourceConfig, Brief, IngestedItem
  config.py       # load config/*.toml into the ontology
  fixtures.py     # hand-made fake IngestedItems (for run_fake.py)
  synthesize.py   # Claude synthesis — cross-source pass
  tts.py          # text -> audio (OpenAI echo-plain; see ROADMAP ISSUE-1)
  delivery.py     # delivery targets: local file drop + podcast feed (email: not built)
  podcast.py      # per-briefing podcast RSS built from the SQLite brief history
  store.py        # SQLite: brief history + per-source watermark (text stays as files)
  pipeline.py     # run one briefing end-to-end: gather -> synth -> tts -> deliver
  config_edit.py  # comment-preserving, atomic, validated TOML writer (web UI's write path)
adapters/
  discord.py      # Discord user-token REST history -> IngestedItem
  telegram.py     # Telegram (Telethon userbot) -> IngestedItem
  rss.py          # generic RSS/Atom (blogs, Substacks, trade press, …) -> IngestedItem  (arxiv/hn: not built)
web/              # localhost authoring UI (Flask): edit sources/briefings; python -m web
config/
  sources.toml    # where to read from (ships with one neutral example; add real channels)
  briefings.toml  # named scheduled digests + synthesis instructions
briefs/           # generated text + audio output (gitignored)
data/             # SQLite db (gitignored)
run_fake.py       # dev/audition runner (synthesize + voice A/B on fake data)
scheduler.py      # entrypoint: list / once / run / history
podcast_server.py # entrypoint: serves the podcast feed + episode audio (port 8766)
```

---

## Continuing development

The framework is data-driven — **sources and briefings are configuration, not
code.** Two seams are where new work plugs in:

- **New ingestion source** (Telegram, RSS, arXiv, HN): add an adapter that
  returns normalized `IngestedItem`s and a branch in
  `core/pipeline.py::gather_items`, which dispatches per `Source.platform`. Use
  `adapters/discord.py` as the reference implementation.
- **New TTS voice/provider**: `core/tts.py` (currently OpenAI-only). See ROADMAP
  ISSUE-1 for the queued usage-based options.

What to build next, and every known gap, lives in **ROADMAP.md**.

---

## Security

This tool touches personal accounts. Secrets live in `.env` only (gitignored);
config references them by env-var **name** via `credentials_ref`, never by value.
The **Discord user token is full account access** — treat it as the most
sensitive secret in the project. Full constraints: HANDOFF.md § Security.
