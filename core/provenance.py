"""Per-run provenance sidecars, written next to each brief in briefs/.

For every real (non-dry) run the pipeline writes two files alongside
`briefs/<name>-<stamp>.md`:

- `<name>-<stamp>.prompt.txt`   — the exact system + user prompt sent to Claude,
                                   so a brief is fully reproducible.
- `<name>-<stamp>.inputs.jsonl` — one JSON line per IngestedItem (source, time,
                                   author, id, link_back, content) — the trace
                                   index: brief thread -> source -> exact messages
                                   + links to the live originals.

Text only and small; both live under briefs/ (gitignored). This is what lets you
trace a brief back to its sources and re-read the raw inputs long after the feeds
and chats have moved on (RSS entries roll off; chat messages get deleted).
"""

from __future__ import annotations

import json
from pathlib import Path

from core.models import IngestedItem


def prompt_path_for(text_path: Path) -> Path:
    return text_path.with_suffix(".prompt.txt")


def inputs_path_for(text_path: Path) -> Path:
    return text_path.with_suffix(".inputs.jsonl")


def write_prompt(text_path: Path, system: str, user_prompt: str, *, model: str) -> Path:
    """Write the exact composed prompt sent to Claude, next to the brief."""
    out = prompt_path_for(text_path)
    out.write_text(
        f"# Exact prompt sent to {model} (sampling params in core/synthesize.py)\n\n"
        f"===== SYSTEM =====\n{system}\n\n"
        f"===== USER =====\n{user_prompt}\n",
        encoding="utf-8",
    )
    return out


def write_inputs(text_path: Path, items: list[IngestedItem]) -> Path:
    """Write one JSON line per input item, chronological, capturing full
    provenance (source label + the item's meta, which carries author, the
    platform/source_id/message id, and the link_back to the original)."""
    out = inputs_path_for(text_path)
    with out.open("w", encoding="utf-8") as f:
        for it in sorted(items, key=lambda i: i.timestamp):
            f.write(
                json.dumps(
                    {
                        "source": it.source,
                        "timestamp": it.timestamp.isoformat(),
                        "content": it.content,
                        "meta": it.meta,
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )
    return out
