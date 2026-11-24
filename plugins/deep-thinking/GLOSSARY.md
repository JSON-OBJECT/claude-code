# Brain

A second brain for one owner: what the owner says in a session lands in their own repository as plain files, and comes back when it is touched again. The brain skills (`brain-init`, `brain-save`, `brain-query`, `brain-compile`) share this language.

## Language

### People

**Owner**:
The one person whose words a brain repository holds. A repository has exactly one.
_Avoid_: user, reader, speaker

**Assistant**:
The session answering the owner. Its words are kept apart from the owner's.
_Avoid_: agent, model, AI

### What is kept

**Utterance**:
One thing the owner said in one turn, kept word for word with the second it was said.
_Avoid_: message, prompt, input, transcript

**Record**:
An utterance that was worth numbering. It carries a number that never changes, a kind, a status, and the themes it touches.
_Avoid_: reading, note, memory, entry

**Answer**:
What the assistant said in one turn, kept word for word and paired with the utterance it answered.
_Avoid_: response, output, reply

**Taken answer**:
An answer the owner accepted in their next words. It is attached to the owner's record and may ground a canon.
_Avoid_: accepted memory, confirmed fact

**Unreacted answer**:
An answer the owner neither accepted nor rejected. It is an account of what was said then, never evidence about the subject.
_Avoid_: draft, suggestion

**Tier**:
Whose words a kept line is: the owner's, a taken answer, or an unreacted answer. A tier decides how many places a line may fill when something is recalled, not how it is scored.
_Avoid_: trust score, weight, confidence

### How it is arranged

**Theme**:
A person, a project or a subject the owner has given a name. Records are filed under the themes they touch.
_Avoid_: topic, tag, category, folder

**Name**:
The word the owner uses for a theme, together with the spellings dictation gives it and the names it had before.
_Avoid_: alias, keyword, entity

**Kind**:
What a record is: a decision, a fact, an insight or a thing to do.
_Avoid_: type, label, class

**Status**:
How firmly the owner said it: settled, tentative, or simply taken down.
_Avoid_: state, confidence

### What is built from it

**Canon**:
The map of one theme, rebuilt from its records each time: what stays true without a date, where things stand on a stated day, and the owner's own words. It is a derived file, never evidence.
_Avoid_: summary, digest, profile, wiki page

**Sealed paragraph**:
A paragraph of a canon the owner said was right, with the day they said so. Rebuilding leaves it alone until it is old enough to ask again.
_Avoid_: pinned fact, locked section

### What happens

**Landing**:
Writing an utterance, and the record made from it, into the repository without the owner asking.
_Avoid_: saving, capture, ingest, memorising

**Recall**:
Bringing back the records an utterance touches, a fixed number of places per tier.
_Avoid_: retrieval, search, RAG

**Off the record**:
A turn the owner asked not to keep. Nothing of it is written.
_Avoid_: private mode, incognito
