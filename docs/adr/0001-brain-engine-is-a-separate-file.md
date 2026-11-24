# The brain engine is its own file, not a profile of the reading-room engine

The brain skills land an owner's utterances the same way the reading room lands a reader's, so the obvious move was a second profile inside `interpretation.py`. We wrote `brain-save/scripts/brain.py` as a separate file instead, because the two differ in six places that reach through the whole script — the folder they own, keeping the assistant's answers, tiers, kinds, no library anchors, and no send-back gate — and because a vendored repository should carry only the engine it uses.

## Consequences

A fix to how spoken turns are handled (titles, name spellings, signal words) has to be made in both files by hand. If the shared part stops changing, lift it into one module then.
