# Case study: a photo caption read as a review of a talk (daily-morning, Fri 2026-12-04)

Steve asked for this to be written up and kept for this project (12/04). The error was spotted by Elli, who was at Vivarium on Thursday night.

## What the brief said

From `briefs/daily-morning-20261204T140024Z` (the social paragraph, verbatim):

> On the social side, there's an event converging across two of your sources. Vivarium's public channel and the absolve Discord both point to activity at the venue. Someone named Josha Bacsch gave a talk at Viv that chrisleet called immaculate, and Luka confirmed it was recorded, so you can catch it. Separately in absolve, Vie was rounding up help to arrange furniture for something called CoevCon at the Metreon; Ishaan and Elli both offered to pitch in.

## What actually happened in the Viv Telegram "General" topic (Thu 12/03)

From Steve's screenshot (`img/2026-12-04-viv-general.png`), in order:

- 14:53, Ishaan: "Is there a talk at Viv today?"
- 16:25, David: "josha bacsch"
- 17:27, Ishaan: "Woahhh" / "When is it?"
- 20:36, a member posts a **photo** of the space: two posters on easels for a conference (one reads "...EVOLUTION ...NFERENCE", the other is a butterfly poster), with the caption **"the vibes are immaculate"**.
- 22:18, Luka (admin) replies **to Ishaan's 14:53 question**. The text is cut off in the screenshot.

"The vibes are immaculate" described the photo of the space and its posters. It was not about the talk. Elli's point: the generator didn't work this out from the context clues, especially the presence of an image it couldn't see or know about.

(Inferred, not verified: the posters look like the Coevolution Conference's, i.e. the same "CoevCon" the brief then treated as a separate event at the Metreon. If so, the brief split one story into two and stitched the wrong half onto the talk.)

## Why it happened (verified in code)

`adapters/telegram.py`, `_fetch_async`:

```python
text = (msg.message or "").strip()
if not text:
    continue  # media/service-only — skip for v0 (matches Discord)
meta = {"author": _sender_name(msg), "message_id": msg.id}
```

1. **A photo's caption comes through as ordinary text.** Telethon puts a media caption in `msg.message`, so "the vibes are immaculate" reached the model as a plain chat line, with no sign that it captioned a photo. Media-only messages are dropped altogether. Read chronologically after "josha bacsch" / "When is it?", a free-floating "immaculate" looks like a reaction to the talk.
2. **Reply structure is dropped.** `meta` keeps author and message id only, with no `reply_to`. So the model can't see that Luka's 22:18 message answered Ishaan's 14:53 question. The brief's "Luka confirmed it was recorded" is unverified for the same reason: whatever Luka said, the model saw it without what it was replying to.
3. **Same pattern likely in Discord** (the comment says the skip "matches Discord"; not checked).

## What a fix would need (ideas only; nothing built)

- Mark media in the ingested content, e.g. `[photo] the vibes are immaculate` (or `[photo, no caption]` instead of dropping it), so the model knows something it can't see is being referred to.
- Carry `reply_to` (the id, and ideally a short quote of the parent) in `meta` and into the prompt, so "replying to X" is explicit.
- A synthesis rule: don't attach a reaction or adjective from one message to an event named in another unless a reply link or explicit wording connects them. When unsure, say less ("there was a talk by Josha Bach") rather than invent a link.
- Re-run on the 12/03 Viv window to check: done = the brief no longer calls the talk "immaculate", and it treats the Luka line as a reply to Ishaan.

Related open item (hub task 9912d2): the same brief opened "It's Thursday, December 4th, 2026"; 12/04/2026 is a Friday.
