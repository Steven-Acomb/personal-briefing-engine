"""Podcast feed + audio server — a tiny, stateless static file server.

Serves the podcast to an iOS app, plus a liveness root:

    GET /                       200 index of available feeds (liveness probe target)
    GET /feed/<briefing>.xml    the generated podcast feed (briefs/feeds/)
    GET /audio/<file>.mp3       the episode audio (briefs/)

The root returns 200 (not 404) so health checks that probe `/` — e.g. the home
hub's `urllib.urlopen` liveness probe, which treats a raised 404 as "down" — see a
live server. Still read-only and stateless: no auth, no writes, no config access.

Deliberately separate from the authoring UI (`python -m web`, port 8765): this is
a different process on a different port with no config access, no write endpoints,
and no auth. **The tailnet is the security boundary** — it binds 127.0.0.1 only and
is fronted by `tailscale serve` for HTTPS access from the phone (HUMAN_TODO §8).

**Range requests matter:** podcast players scrub by requesting byte ranges, so
responses go through Flask's `send_file` with `conditional=True` (HTTP 206 partial
content). A plain `http.server` would NOT support this.

Run it and leave it running:

    python -m podcast_server            # http://127.0.0.1:8766
    python -m podcast_server --port N

How it stays running is your call (a terminal, a startup shortcut, whatever) —
this project deliberately ships no OS service installers or supervision. If it's
down, the phone's poll just fails and retries later.
"""

from __future__ import annotations

import argparse
import logging
import sys
import traceback
from datetime import datetime
from pathlib import Path

from flask import Flask, abort, send_from_directory

ROOT = Path(__file__).resolve().parent
BRIEFS_DIR = ROOT / "briefs"
FEEDS_DIR = BRIEFS_DIR / "feeds"
LOG_FILE = ROOT / "logs" / "podcast_server.log"


def _stdout_usable() -> bool:
    """A no-console launch (Task Scheduler S4U / pythonw) leaves stdout unwritable;
    writing to it then crashes the process on the first print()."""
    try:
        if sys.stdout is None:
            return False
        sys.stdout.write("")
        sys.stdout.flush()
        return True
    except Exception:
        return False


def create_app() -> Flask:
    app = Flask(__name__)

    @app.get("/")
    def index():
        """A 200 liveness/index page listing the available feeds (read-only)."""
        feeds = sorted(p.stem for p in FEEDS_DIR.glob("*.xml")) if FEEDS_DIR.exists() else []
        items = "".join(f'<li><a href="/feed/{f}.xml">{f}</a></li>' for f in feeds)
        return (
            "<!doctype html><meta charset=utf-8><title>Podcast feeds</title>"
            "<h1>Podcast feeds</h1><ul>" + (items or "<li>(none generated yet)</li>") + "</ul>"
        ), 200

    @app.get("/feed/<briefing>.xml")
    def feed(briefing: str):
        """The briefing's podcast feed. `send_from_directory` rejects traversal,
        and the <string> converter won't match a '/'."""
        return send_from_directory(
            FEEDS_DIR, f"{briefing}.xml",
            mimetype="application/rss+xml", conditional=True,
        )

    @app.get("/audio/<path:filename>")
    def audio(filename: str):
        """Episode audio, with Range support so players can scrub (HTTP 206)."""
        if not filename.lower().endswith(".mp3"):
            abort(404)  # audio only; nothing else in briefs/ is servable
        return send_from_directory(
            BRIEFS_DIR, filename, mimetype="audio/mpeg", conditional=True,
        )

    return app


def main() -> None:
    parser = argparse.ArgumentParser(description="Podcast feed/audio server (localhost).")
    parser.add_argument("--port", type=int, default=8766)
    args = parser.parse_args()

    # When launched by Task Scheduler (S4U, no console), stdout/stderr are dead and
    # any write crashes the process before it can bind — and there's no console to
    # see the error. So when the console isn't usable, send our output AND Flask's
    # request logging to logs/podcast_server.log, and capture any startup crash.
    if not _stdout_usable():
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        f = open(LOG_FILE, "a", buffering=1, encoding="utf-8", errors="replace")
        sys.stdout = sys.stderr = f
        logging.getLogger("werkzeug").addHandler(logging.StreamHandler(f))

    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] podcast server on http://127.0.0.1:{args.port}")
    print(f"  feed:  http://127.0.0.1:{args.port}/feed/<briefing>.xml")
    print(f"  audio: http://127.0.0.1:{args.port}/audio/<file>.mp3")
    try:
        # threaded so a player downloading an episode doesn't block the feed poll
        create_app().run(host="127.0.0.1", port=args.port, debug=False, threaded=True)
    except BaseException:  # ensure a task-context crash lands in the log, not the void
        traceback.print_exc()
        raise


if __name__ == "__main__":
    main()
