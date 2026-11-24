---
name: brain-query
description: Use when the owner of a brain repository (a repository with a brain/ folder) asks what they said, decided or thought before, where things stand on something they named, what is still tentative, or what the assistant told them earlier - brings back their records word for word with dates, and keeps the owner's words apart from the assistant's answers.
---

# Brain Query

## Overview

Bring back what the owner said, as they said it. **Every fact in the answer is marked as the owner's words, an answer they accepted, or only something the assistant said.**

Engine: `python3 -I scripts/brain.py` in the repository. Read-only here: change nothing.

## Steps

1. The hook already put recalled lines above the owner's words. Start from them.
2. Search again in other words before concluding anything: `recall . "<other wording>"`, `find . "<a|b>"` (alternatives with `|`), `find . --theme "<name>"`, `--status tentative`, `--kind decision`. Try the owner's name for it, a dictation spelling, and the plain words.
3. "Show me <name> as one page" / "where does <name> stand": `sheet . "<name>"` — every record of the theme under the owner's boxes. Show all of it; choosing a few loses the one they wanted.
4. `show . <no>` for the full record: every Said line, a taken answer, what was rejected.
5. Answer.

## Whose words

| Line | Say it as |
|---|---|
| a record's Said line | "you said (date): …" — quote it |
| Taken (assistant's) | "you accepted my …" — the wording and the numbers are the assistant's |
| unreacted answer | "I said … then; you did not confirm it" |
| Rejected | "you took that back (date), because …" |
| Status tentative | say it is not settled |

- A figure that stands only in an answer is never "what you said". Name whose it is.
- Nothing found after step 2: say none was found and what you searched for. Do not reconstruct.
- A later record that goes against an earlier settled one: give both with their dates. Do not pick.

## Answer shape

The owner reads on a phone. The answer first, in one or two sentences, then one quoted line with its date. Standing rules from the desk come before this. Offer the rest; do not print it.

## Common mistakes

| Mistake | Instead |
|---|---|
| One search, then "nothing" | Three wordings at least: the name, a spelling, the plain words |
| Reporting the assistant's option list as the owner's decision | "you accepted my option A" |
| Paraphrasing a record | Quote the Said line |
| Treating a date in a record as today | Give the date; say what is not known since |
| Dumping every hit | One quoted line; offer more |
