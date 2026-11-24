# One landing engine per repository: where `brain/` exists, the reading-room hooks stand aside

A repository can hold both a library with `interpretation/` and a `brain/` folder, and both engines' hooks would then land the same utterance twice. We decided that a repository with `brain/` is landed by the brain engine alone and the reading-room hooks do nothing there, rather than requiring two repositories, because the owner is promised one repository and what they say about a book is still theirs.

## Consequences

In a brain repository a record does not carry the quoted library lines that a reading does. The library stays readable through `library-query`.
