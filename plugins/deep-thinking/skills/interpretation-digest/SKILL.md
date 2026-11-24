---
name: interpretation-digest
description: Write or refresh the digest pages that gather a reader's numbered readings by idea — where their thinking stands, what they settled, what is open. Use on a schedule, at the start of a session after readings were added, or when asked to tidy or summarise the readings.
allowed-tools: Bash, Read, Write, Edit, Grep, Glob
argument-hint: <an idea or work, or nothing for all>
---

# Interpretation Digest

A **digest page** is the assistant's page about one idea of the reader's: it arranges what the reader has said, reading by reading, so a later session — or the reader — can see where the idea stands. It adds nothing of its own: each line either quotes the reader or points at readings, and it is rewritten from the readings every time. The readings in `interpretation/` are never edited by this skill.

Run every command from the folder that holds `interpretation/`.

## Steps

1. **Choose the pages.** `python3 scripts/interpretation.py pages .` lists every name the reader uses and the readings that carry it — its Reaches, plus the readings in a topic file of that name. A page is due where it says `due` (three readings or more). A work gets a page only when an argument names it. An argument names one page.

2. **Gather.** `python3 scripts/interpretation.py material . --reach "<name>"` (or `--work <id>`) prints exactly those readings, oldest first, without quotes. Read all of it.
   Done when you have read every reading listed — the check fails a page that leaves one out.

3. **Write `digest/<name>.md`** in the reader's language, in the [format](#format).
   - Every bullet ends with the numbers of the readings it rests on: `(12)` or `(3, 12)`.
   - The reader's words go in 「」, copied character for character from a reading the bullet cites. Outside 「」 use only connecting words — who, where, which work, which line.
   - A tentative reading never appears under Settled. It may stand in Where it stands — the reader's latest thinking is often tentative — with the tentative mark (`tentative_mark` in `interpretation/locale.json`, default `(tentative)`) in the bullet.
   - A `###` sub-heading is the reader's words or one of their names, never yours.
   - Keep what the reader hedged: a reservation inside a settled reading stays in the same bullet, in 「」.
   - What the reader took back appears under its own heading with their reason.
   - A paragraph of the assistant's inside a reading is not the reader's: leave it out, or cite it as the assistant's.

4. **Check.** `python3 scripts/interpretation.py digest-check .`
   Done when it exits 0. Fix a rejected bullet by recopying the reader's words or correcting its numbers.

5. **Report**: the pages written and how many readings each rests on.

## Format

```
---
type: note
description: "<one line — the idea this page gathers>"
timestamp: <ISO 8601>
generated_by: <model>
human_reviewed: false
tags: [digest, <name>]
---

# <name>

> The assistant's page. Every line rests on the reader's numbered readings; the readings are the record.

## Where it stands
- <the reader's current statement of the idea, in 「」> (12)

## Settled
- <one line per settled reading, grouped under ### sub-headings when the readings form sets> (7)

## Open
- <tentative readings, and what the reader said would settle them> (9)
- <what the reader said to leave unknown> (14)

## Taken back
- 「<what they dropped>」 — 「<why>」 (5)

## Against
- library/<work>.txt:<n> — 「<what the reader said about that line>」 (16)

## Reaches
- <their projects and concepts this idea touches, in their words> (15)

## Works read
- <work>: <the lines the readings stand on, as line numbers> (3, 6, 7)
```
