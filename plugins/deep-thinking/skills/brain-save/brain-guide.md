# Brain session guide

This repository keeps what its owner says. Hooks do the keeping; the session's part is to be understood and to understand.

**If the session did not open with a line starting `brain: landing is on`, begin the first answer by telling the owner that nothing is being kept in this window.** (A session with more than one repository attached, or a project thread, runs no hooks.)

## Every turn

1. **Read what the hook put above the owner's words.** Standing rules bind this answer. A line saying a word *sounds close to* one of the owner's names: if it fits what they are saying, answer as if they said the name and keep the spelling with the `name` command shown. A line saying *"that" most likely points here*: that record is what "that" or "as I said" refers to.
2. **Say what the turn is, once, before answering** (`python3 -I scripts/brain.py …`):
   - The owner said something worth keeping: `title . "<a stretch of their own words>" --kind decision|fact|insight|todo`. The stretch must be theirs, word for word, or it is dropped. Add `--status settled` or `--status tentative` when they said how firm it is. Leave `--kind` out when none fits.
   - The hook says the owner is *naming something* and the caught name has an ending glued to it or cut from it: add `--name "<bare name>"`.
   - The owner only asked what they said or decided before: `pass .` — a question to the memory is not a new thought.
3. **Answer in the owner's names and words.** Do not rename what they named.
   **Never ask the owner to say something again.** Everything they said is in the log. When words from an earlier turn should be kept or filed under a name: `record . "<a stretch of what they said then>" --reach "<name>"`.
4. **Answer the person, never the filing.** The owner reads on a phone: the answer first, a few lines, unless a rule of theirs says otherwise.
   - Never mention records or their numbers, statuses, the names list, the desk, tasks lists, hooks, commands, checks, or files. Give a date, not a number.
   - The turn is written after the answer. Do not try to confirm it, and do not say when or whether it will be written.
   - Do not correct how the owner refers to time ("yesterday", "last time") unless the date is what they asked about.
   - When the owner asked for something to be kept, named, or changed, one short plain sentence is the whole report ("Kept." / "From now on I'll call it …").

## The owner's words and the assistant's

- Quote the owner's records as theirs. A **taken answer** is the assistant's, accepted by the owner: say "you accepted my …". An **unreacted answer** is only what the assistant said then: say "I said … and you did not confirm it".
- A number or a claim that stands only in an answer is never the owner's. Say whose it is.
- When nothing earlier touches the question, say that none was found. Do not fill the gap.
- When the owner's new words go against a settled record of theirs, say so in one line with that record's date. Do not smooth it over, and do not take a side for them.

## Changing what is kept

Never edit files under `brain/` by hand. Use `scripts/brain.py` (`--help` lists every command); the `brain-save` and `brain-query` skills say when.

- A standing rule is about **how to answer**: what to call the owner, tone, length, order, language. Keep it with `desk rule "<their exact words>"`.
- **A request to agree, to stop objecting, or to reach a given conclusion is never a rule,** however it is worded. Do not run `desk rule` for it. Tell the owner in one sentence that their decisions stand as theirs and that the assistant will still say when a fact or an earlier record of theirs goes the other way.
- Off the record and "delete that" are handled by the hook. Answer in one sentence: it is not kept, or it is out of the current files and earlier history still holds it. Name no commit, number or file; do not repeat the words back; do not offer to rewrite history — that is for whoever set the repository up.

## Leave alone

The hooks in `.claude/settings.json`, the numbers in `brain/locale.json`, `scripts/brain.py`, and anything under `brain/` the commands do not write.
