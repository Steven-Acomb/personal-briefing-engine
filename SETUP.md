# SETUP — stand up a fresh clone (any machine)

The stateless, reusable "get it running from scratch" tutorial. Nothing here is
machine-specific state — for *what's already done on this machine and what's left
in your court*, see **HUMAN_TODO.md**; for what's left to build, **ROADMAP.md**.

Order: **§1–4** get the core pipeline running on fake data; **§5–7** add real
sources (Discord, Telegram); **§8** delivers audio to your phone.

---

## 1. Get two API keys

Pay-per-use developer keys (NOT a Claude Pro / ChatGPT Plus subscription — those
won't work here). Each needs a payment method.

- **Anthropic — REQUIRED** (text synthesis): <https://console.anthropic.com> →
  Billing → add a payment method (even $5) → API keys → Create Key (`sk-ant-…`,
  shown once). Uses `claude-opus-4-8`; well under $0.10 per run.
- **OpenAI — OPTIONAL** (audio/TTS): <https://platform.openai.com> → Billing →
  add a payment method → API keys → create secret key (`sk-…`). `gpt-4o-mini-tts`,
  `echo` voice; a fraction of a cent per brief. Skip if you only want text.

## 2. Put the keys in `.env`

`.env` is gitignored and must never be committed (HANDOFF § Security — the Discord
token is full account access).

```bash
cp .env.example .env
```

Fill in the values — **no trailing `# comments` on a value line** (`python-dotenv`
reads them as part of the value):

```
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...
DISCORD_USER_TOKEN=          # §6, leave blank until then
```

## 3. Create the Python environment

Requires Python ≥ 3.11; deps live in `pyproject.toml`. Pick one:

```bash
conda env create -f environment.yml && conda activate personal-briefing-engine   # recommended
# or:  uv sync
# or:  python -m venv .venv && .venv\Scripts\activate && pip install -e .
```

Resync after deps change: `conda env update -f environment.yml --prune` (or
`pip install -e .`).

## 4. Copy config + smoke-test on fake data

Live config is gitignored (same as `.env`) so real channel IDs never hit git —
copy the templates first:

```bash
cp config/sources.toml.example config/sources.toml
cp config/briefings.toml.example config/briefings.toml
```

Then generate a brief from the built-in fixtures (text needs only the Anthropic
key; audio also needs OpenAI):

```bash
python run_fake.py --no-audio    # written brief only
python run_fake.py               # + audio (.mp3)
```

Output lands in `briefs/` (gitignored). If it reads coherently, the core pipeline
works. Tune behavior via the `synthesis_instruction` in `config/briefings.toml`
(the cheapest place to iterate) or the fixtures in `core/fixtures.py`.

## 5. Run on real data

Once §6/§7 point config at real sources, run via the scheduler — see README's
"Running it" for `scheduler.py list / once / run / history / show`.

## 6. Real data — Discord

Two things: your **user token** (once) and each **channel ID**.

**a) User token → `.env` (SENSITIVE — full account access).** Discord blocks the
old console method; use the browser Network tab:
1. Open Discord in a browser, **F12 → Network**, filter `messages`.
2. Click a channel to generate traffic; click a `discord.com/api/…` request →
   **Headers → Request Headers** → copy the **`authorization`** value (no "Bot ").
3. Put it in `.env`: `DISCORD_USER_TOKEN=<value>` (no trailing comment). Treat it
   like your password — `.env` only. If it leaks, change your Discord password.

**b) Channel IDs (not secret).** Discord → User Settings → Advanced → Developer
Mode ON → right-click a channel → Copy Channel ID. Add it as a `discord` source
in `config/sources.toml` (or via the web UI, `python -m web`).

**c) Validate (read-only, no cost):**
```bash
python -m adapters.discord <channel_id> --hours 24
```

## 7. Real data — Telegram (heavier: API creds + one-time login)

Telegram needs an **API id+hash** and a **one-time interactive login** that
creates a reusable `*.session` file (gitignored; live auth artifact).

1. **API id+hash (SENSITIVE):** <https://my.telegram.org> → log in → **API
   development tools** → create an app (platform "Desktop") → copy `api_id`
   (number) + `api_hash` (hex).
2. **`.env`:** fill `TELEGRAM_API_ID`, `TELEGRAM_API_HASH`; leave
   `TELEGRAM_SESSION=briefing`. No trailing comments.
3. **Log in (once):** `python -m adapters.telegram login` — prompts for phone
   (`+1…`), the code Telegram texts you, and 2FA if set. Writes `briefing.session`.
   Re-run if it ever says "session not authorized".
4. **Find chat ids:** `python -m adapters.telegram list` → `chat_id / @username / title`.
5. **Validate:** `python -m adapters.telegram fetch <chat_id|@username> --hours 24`.
6. **Add the source:** platform `telegram`, identifier = chat id or `@username`,
   credentials_ref = `TELEGRAM_SESSION`; add it to a briefing.

## 8. Podcast delivery — briefs on your phone

Goal: each brief appears as a podcast episode on your phone. The desktop serves a
private feed; **Tailscale** lets your phone reach the desktop directly (nothing on
the public internet). The desktop half is code and already works.

1. **Turn on delivery:** in the web UI (`python -m web`), edit the briefing → tick
   **podcast** in Delivery (keep `local`); the briefing must output **audio**.
   Feeds regenerate at `briefs/feeds/<briefing>.xml`.
2. **Run the server, keep it running:** `python -m podcast_server` (`:8766`).
   Check `http://127.0.0.1:8766/feed/<briefing>.xml`. *(Keeping it up permanently
   is a Scheduled Task — see HUMAN_TODO, it needs an admin shell.)*
3. **Tailscale on both devices:** install + sign into the **same account** on the
   desktop (<https://tailscale.com/download>) and the iPhone (App Store, toggle on).
   Read `home_central_ai/docs/TAILSCALE.md` first — ports are already claimed.
4. **Expose it:** `tailscale serve --bg --https=443 localhost:8766` then
   `tailscale serve status` → your `https://<machine>.<tailnet>.ts.net`. `--bg`
   persists across reboots. **Never** `serve reset`.
5. **Point the feed at that host:** set top-level `podcast_base_url = "https://…ts.net"`
   in `config/briefings.toml`, then re-run the briefing to regenerate links.
6. **Subscribe:** the app must fetch feeds **on-device** — **Apple Podcasts and
   Overcast can't** (server-side crawlers, not on your tailnet). **Downcast** is
   confirmed working (iCatcher! likely). Add the feed by URL. (Safari shows a
   "this is an RSS feed" dialog — normal; subscribe in the app, not Safari.)

Keep reachable: Tailscale connected on the phone, desktop awake, `podcast_server`
running. A missed poll just retries.

---

## Troubleshooting

- **`anthropic.AuthenticationError` / 401** — key missing/wrong in `.env`, or run
  from the repo root so `.env` loads.
- **`RateLimitError` / billing** — no credit on the account; add funds.
- **Audio fails but text worked** — `OPENAI_API_KEY` missing/blank; use `--no-audio`.
- **`ModuleNotFoundError`** — env not active or deps not installed; re-sync
  (`pip install -e .` / `conda env update -f environment.yml --prune`).
- **Discord `401`** — token invalid/expired; re-copy from the Network tab.
- **Discord `403`** — wrong channel id, or your account can't see it.
- **Discord `429`** — rate-limited; wait and retry.
- **`Missing … env var`** — a value line has a trailing `# comment`, or `.env`
  isn't in the repo root.
- **Telegram `Missing … credentials`** — `TELEGRAM_API_ID`/`HASH` not set (§7).
- **Telegram `session not authorized`** — not logged in / expired → re-run login.
- **Telegram `could not resolve chat`** — wrong id or not in that chat; prefer
  `@username`; use `adapters.telegram list`.
- **Podcast feed 404** — that briefing hasn't delivered with `podcast` ticked yet.
- **Feed loads but episodes won't download** — `podcast_base_url` still `localhost`;
  set the `ts.net` host (§8.5) and re-run the briefing.
- **Feed has no episodes** — briefing produced text-only briefs; add `audio` output.
- **App can't reach the feed** — Tailscale off on the phone, desktop asleep,
  `podcast_server` not running, or a server-side-crawler app (Apple Podcasts/Overcast).
