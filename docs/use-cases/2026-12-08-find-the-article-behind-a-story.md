# Use case: "find me the article behind this line" (Steve, 2026-12-08)

Recorded at Steve's ask as an example case for the briefing-engine changes he
wants to make ("record this ask and what you do to fulfill it as an example
case for the PBE changes I want to make when we get around to that
project"). Related: ROADMAP ISSUE-9 / hub task 43671b ("pull up the original
source for any story"), 3afbcd ("talk about this story"), 33d68e.

## The ask, verbatim

He pasted one line from a listened-to brief:

> From Semiconductor Engineering, two pieces that pair well with the above.
> One is a reflective look at high-level synthesis — the decades-old dream of
> raising chip design abstraction from RTL to C to open hardware to software
> engineers — and essentially why it never delivered the productivity jump
> that gates-to-RTL did.

"Find me this article from my personal briefing engine daily briefing from
the 7th."

## What it took (hub session, by hand, ~2 minutes)

1. Found the repo (`personal-briefing-engine`) and grepped `briefs/` for
   "high-level synthesis": hit in `briefs/daily-morning-20261207T140029Z.md`,
   paragraph 7 (the line he pasted).
2. Opened the sibling `daily-morning-20261207T140029Z.inputs.jsonl` and
   grepped it for the same words: line 10 is the source item, with
   `meta.link_back`.
3. Answer: "What Happened To High-Level Synthesis?" by Brian Bailey,
   Semiconductor Engineering, published 2026-12-07 08:01 UTC,
   https://semiengineering.com/what-happened-to-high-level-synthesis/
   (the paired piece is line 11: "Speculative Decoding In AI Chips", Ann
   Mutschler, https://semiengineering.com/speculative-decoding-in-ai-chips/).

## What this shows for the design

- The data to answer is already kept: every brief has an `.inputs.jsonl`
  with each item's source, timestamp, title and `link_back`. What is missing
  is the join from a sentence of the brief to the input item(s) it came
  from, and a way for him to reach it from the phone, where he listens.
- He quotes the brief from memory or by copy, so lookup must work on a
  fuzzy text match against the script, not on ids.
- One brief sentence can cover several inputs ("two pieces"): the answer
  should return all of them, with the one he described first.
- The lookup is deterministic (text match + the inputs file); no model is
  needed for it (his standing preference: deterministic code over agents).

## Second case, same day: a "cluster" sentence from the 12/08 brief

He pasted, from `briefs/daily-morning-20261208T140026Z.md` paragraph 5:

> The semiconductor sources are heavily themed around AI infrastructure and,
> interestingly, AI eating into chip engineering itself. Semiconductor
> Engineering ran a cluster of pieces on agentic AI entering test and
> analytics: engineers can now state intent and let AI build DFT and test
> workflows, though the industry stays conservative and keeps deterministic
> checks as a backstop.

"find this one from today's too ... and do the same"

What it took: the brief says "a cluster of pieces", and the inputs file has
seven Semiconductor Engineering items (lines 21-27). Which one the sentence
describes had to be settled by checking each item's text for the sentence's
specific claims ("intent", "DFT", "deterministic", "conservative"). Only line
21 has all four:

- **The article:** "Agentic AI Accelerates Test And Data Analytics", Anne
  Meixner, https://semiengineering.com/agentic-ai-accelerates-test-and-data-analytics/
- The brief's next sentence ("Related pieces...") draws on lines 23-27:
  "Re-Architecting Analytics Around Workflows, Semiconductor-Specific Compute
  Engine" (PDF Solutions / Exensio Aurora), "New Frontiers In Multimodal
  Analytics", "Photonics Qualification Faces High-Volume Test", and the two
  metrology pieces.

What this adds for the design: the model writing the brief merges several
inputs into one sentence ("a cluster of pieces"), so a text match on the
pasted sentence alone finds the paragraph but not the item. Either the brief
generator records which input ids each sentence used (cheap, at write time),
or the lookup ranks the candidate items by overlap with the sentence's
distinctive words (what was done by hand here) and returns the best match
first, with the rest of the cluster after it.
