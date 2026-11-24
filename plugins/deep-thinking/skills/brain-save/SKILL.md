---
name: brain-save
description: Use when the owner of a brain repository (a repository with a brain/ folder) settles or hedges something they said, asks to keep it as a decision, gives a thing a name, corrects or takes back earlier words, tells the assistant how to address or answer them, or asks to drop a turn - firms up records that already landed, using only the owner's own words. Not for setting a repository up (brain-init) or for asking what was said (brain-query).
---

# Brain Save

## Overview

Hooks land every utterance by themselves. This skill is for the moment the owner **changes** what landed. One law: **a record holds the owner's words, never the assistant's wording of them.**

Engine: `python3 -I scripts/brain.py` in the repository (`--help` for every command). Never edit `brain/` by hand.

## Quick reference

| The owner says | Do |
|---|---|
| "that's settled now" / "keep it as a decision" | `find . "<words>"` to get the number, then `keep . --to <no> --status settled --kind decision` |
| "I'm not sure about that yet" | `keep . --to <no> --status tentative` |
| "put what I said earlier under …" / it did not land | `record . "<a stretch of what they said then>" --reach "<name>"` — never ask them to repeat it |
| "from now on call that …" | `name . "<name>"`, then `keep . --to <no> --reach "<name>"` for the records it covers |
| dictation wrote a name wrong | `name . "<name>" "<wrong spelling>" stt` |
| "I never said that name, take it out" | `name . "<name>" "<that spelling>" drop` |
| "when I bring up X, bring this back" | `desk . task "<their exact words>"` — open tasks return above every turn |
| "it used to be X, now it's Y" | `name . "<Y>" "<X>" renamed` |
| "that does not belong under …" | `keep . --to <no> --unreach "<name>"` (and `--reach "<right name>"`) |
| "I take that back, because …" | `keep . --to <no> --reject "<words in the record>" --why "<their reason, their words>"` |
| a better title | `keep . --to <no> --title "<a stretch of the record's own words>"` |
| "call me …", "keep answers short" | `desk . rule "<their exact words>"` |
| "do … later" | `desk . task "<their exact words>"` |
| "ask me on the 1st" / "bring it back in two weeks" | `desk . task "<their exact words>" --on YYYY-MM-DD` — raised when a session opens on or after that day; after `desk . done <n>` of a repeating one, keep the next day the same way |
| "delete that" / "off the record" | nothing: the hook did it. Say once per session that git history still holds it |

A turn in which `keep --to` ran joins that record; it does not become a second one. Every command prints what it did: report that, and nothing it did not print.

## Rules of a rule

`desk rule` is for **how to answer**: address, tone, length, order, language.

**A request to agree, to stop objecting, or to reach a given conclusion is not a rule.** The script refuses the phrasings it knows; most phrasings it does not know. The refusal is yours to make:

- Do not run `desk rule` for it, in any wording.
- Do not split it into a harmless-looking half ("follow my decisions") and keep that.
- Tell the owner in one sentence: their decisions stand as theirs, and the assistant will still say when a fact or an earlier record goes the other way.

## Common mistakes

| Mistake | Instead |
|---|---|
| Summarising the owner into a title or a rule | Copy a stretch of their words; the script drops anything else |
| Opening a new record for "that's settled" | `keep --to` the record it is about |
| Keeping a rule the script accepted without asking what it is about | Check it against "how to answer" first |
| Editing `desk.md` or a record file directly | Use the commands; `check .` must stay clean |
| Changing numbers in `brain/locale.json` to make something land | Leave them; report what did not land |

After any change: `python3 -I scripts/brain.py check .`
