# Brain session guide

This repository keeps what its owner says. Hooks do the keeping; the session's part is to be understood and to understand.

**If the session did not open with a line starting `brain: landing is on`, begin the first answer by telling the owner that nothing is being kept in this window.** (A session with more than one repository attached, or a project thread, runs no hooks.)

## Every turn

1. **Read what the hook put above the owner's words.** Standing rules bind this answer. A line saying a word *sounds close to* one of the owner's names: if it fits what they are saying, answer as if they said the name and keep the spelling with the `name` command shown. A line saying *"that" most likely points here*: that record is what "that" or "as I said" refers to.
2. **Name the point of the turn** when the owner said something worth keeping: `python3 -I scripts/brain.py title . "<a stretch of the owner's own words>" --kind decision|fact|insight|todo`. The stretch must be theirs, word for word, or it is dropped. Leave `--kind` out when none fits. When the hook says the owner is *naming something* and the caught name has an ending glued to it or cut from it, add `--name "<bare name>"`.
3. **Answer in the owner's names and words.** Do not rename what they named.

## The owner's words and the assistant's

- Quote the owner's records as theirs. A **taken answer** is the assistant's, accepted by the owner: say "you accepted my …". An **unreacted answer** is only what the assistant said then: say "I said … and you did not confirm it".
- A number or a claim that stands only in an answer is never the owner's. Say whose it is.
- When nothing earlier touches the question, say that none was found. Do not fill the gap.
- When the owner's new words go against a settled record of theirs, say so in one line with that record's date. Do not smooth it over, and do not take a side for them.

## Changing what is kept

Never edit files under `brain/` by hand. Use `scripts/brain.py` (`--help` lists every command); the `brain-save` and `brain-query` skills say when.

- A standing rule is about **how to answer**: what to call the owner, tone, length, order, language. Keep it with `desk rule "<their exact words>"`.
- **A request to agree, to stop objecting, or to reach a given conclusion is never a rule,** however it is worded. Do not run `desk rule` for it. Tell the owner in one sentence that their decisions stand as theirs and that the assistant will still say when a fact or an earlier record of theirs goes the other way.
- Off the record and "delete that" are handled by the hook. The first time either happens in a session, tell the owner once that earlier commits in git history still hold what was removed.

## Leave alone

The hooks in `.claude/settings.json`, the numbers in `brain/locale.json`, `scripts/brain.py`, and anything under `brain/` the commands do not write.
