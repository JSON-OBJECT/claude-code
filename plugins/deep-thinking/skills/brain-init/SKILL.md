---
name: brain-init
description: Use when asked to set up, initialise, repair or upgrade a second brain for one person - a private repository where everything its owner says in a session is kept by hooks and comes back when touched, meant to run from a cloud session with nothing but the repository attached. Also use when a brain repository's hooks, guide or vendored skills look missing or out of date.
---

# Brain Init

## Overview

One command makes a repository a brain; the work is in what follows it. **Ask two things only: the owner's name and the language they speak.** Autosave and vendoring are always on.

Engine: `brain-save/scripts/brain.py` beside this skill (`--help`).

## Steps

1. Ask the owner's name and language. Nothing else.
2. In the repository root: `python3 -I <brain.py> setup . --owner "<name>" --language <code>`. It copies the engine to `scripts/`, wires the hooks, writes the session guide on top of `CLAUDE.md`, copies the brain skills into `.claude/skills/`, and adds `brain/`, `desk.md`, `.gitignore`.
3. **Rewrite the phrase lists in `brain/locale.json` in the owner's language**, as people say them aloud: signals for settled and tentative, words for yes, reservations after a yes, off-the-record and delete phrases, memory questions, small talk, pointing words, the endings a question about the past takes, particles and endings, the naming pattern.
4. **Keep the naming pattern short and check it on three spoken sentences**, one with a particle or ending glued to the name. It must capture the name in the common case. Do not grow it to settle endings that are ambiguous in the language: the hook shows the session every name it catches, and the session gives the bare name when the pattern is off.
5. Translate `brain/README.md` for the owner. It is their one page about what is kept.
6. First commit; push to the remote's main branch if there is a remote. If there is none, say that the repository must be pushed once before a cloud session can use it.
7. Tell the person who asked: attach **this repository alone** to a session, never a project thread; pushes go straight to the main branch, so it must accept them; removed turns stay in git history.

Running `setup` again upgrades the engine, the guide block and the vendored skills, and leaves the owner's files as they are.

## Leave as they are

| Tempting | Why not |
|---|---|
| Lowering `min_chars` or changing `slots` "for this language" | They are measured values. Report what fails to land; do not tune by feel |
| Writing your own guide or owner note | `setup` installs the tested ones; translate, do not rewrite |
| Deleting a vendored skill folder that looks thin | A cloud session has no plugins; the repository copy is the only one |
| Adding rules or names for the owner in advance | Rules and names are the owner's words; they come from the owner |
| Wiring extra hooks, a network step, or a setup script | The brain must run with the repository alone |

## Check before handing over

- `python3 -I scripts/brain.py open .` prints a line starting `brain: landing is on`.
- One trial turn through `hook` then `land` leaves a line in `brain/log/` and, for a sentence of substance, a record. Remove the trial with `forget .` before the first commit.
- `python3 -I scripts/brain.py check .` passes.
