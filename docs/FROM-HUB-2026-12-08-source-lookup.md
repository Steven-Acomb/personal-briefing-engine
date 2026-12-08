# From the hub session, 2026-12-08: "find the article behind a line of the brief"

SECOND-HAND. Written by Steve's hub session (home_central_ai), not by Steve.
His words are quoted and marked as his. Everything else is the hub's record
of what it did and its suggestions, which are not design decisions. The
design is Steve's to make when this project's turn comes.

## When

Steve's year plan puts the briefing engine in the hub's third quarter, June
to August 2027 (`~/life/_todo/year-28.md`, "The sequence"). The related hub
tasks are dated to the start of that quarter (2027-05-23). Steve, 12/08:
tasks dated earlier than the project plan "go with the project".

## What he asked (his words)

He listens to the daily brief as audio and wanted the source behind two
lines. He pasted each line and said:

- "Find me this article from my personal briefing engine daily briefing from
  the 7th. Also: record this ask and what you do to fulfill it as an example
  case for the PBE changes I want to make when we get around to that
  project"
- "find this one from today's too ... and do the same"
- "write your notes and what you said here as something for the PBE session
  to read and commit it to it please."

His earlier wish, from his 11/13 morning journal (ROADMAP ISSUE-9, hub task
43671b): "Also at the very least get some kinda tooling to be able to pull
up the original source fairly easily from what I have. My iCatcher! podcast
app is fine for delivery right now but doesn't let me build stuff like that
integrated into my experience." Related hub tasks: 3afbcd ("'talk about this
story' spins up a Claude session with the story loaded") and 33d68e
("Briefing stories open to follow-up").

## The two worked cases

Full record: `docs/use-cases/2026-12-08-find-the-article-behind-a-story.md`.

1. **12/07 brief, the high-level synthesis line.** The hub searched
   `briefs/daily-morning-20261207T140029Z.md` for the pasted words, then
   the sibling `.inputs.jsonl` for the same words. Line 10 is the item:
   "What Happened To High-Level Synthesis?", Brian Bailey,
   https://semiengineering.com/what-happened-to-high-level-synthesis/ (its
   paired piece, line 11: "Speculative Decoding In AI Chips", Ann Mutschler).
2. **12/08 brief, the "cluster of pieces on agentic AI entering test and
   analytics" line.** There were seven Semiconductor Engineering items
   (inputs lines 21 to 27), and the sentence merges several. The hub picked
   the one whose text holds all of the sentence's specific claims ("intent",
   "DFT", "conservative", "deterministic"): line 21, "Agentic AI Accelerates
   Test And Data Analytics", Anne Meixner,
   https://semiengineering.com/agentic-ai-accelerates-test-and-data-analytics/.
   The brief's next sentence ("Related pieces ...") draws on lines 23 to 27.

## What the hub told him (its read, not his decisions)

- The data needed is already kept. Every brief has an `.inputs.jsonl` with
  each item's source, timestamp, title and `link_back`. What's missing is
  the join from a sentence he heard to the item(s) behind it, reachable from
  his phone, where he listens.
- He quotes the brief by copying or from memory, so a lookup has to match
  text, not ids.
- When the brief merges several inputs into one sentence, matching the
  sentence finds the paragraph but not the item. Two ways out, both
  deterministic: the brief generator records which input ids each sentence
  used, at write time; or the lookup ranks the candidate items by how many
  of the sentence's distinctive words each contains, best first, with the
  rest of the cluster after it.
- Steve's standing preference (hub memory, 10/27): "as much should be made
  into deterministic code as possible, everywhere, always."
