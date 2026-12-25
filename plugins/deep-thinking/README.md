# Deep Thinking Plugin

A Claude Code plugin for deep research, prompt engineering, trend analysis, and meeting documentation.

## Installation

```bash
# Add marketplace (one-time setup)
/plugin marketplace add JSON-OBJECT/claude-code

# Install plugin
/plugin install deep-thinking@jsonobject-marketplace
```

## Update

Apply a new plugin version to the current Claude Code session without a restart:

```bash
# 1. Pull latest marketplace metadata and cache the new plugin source
/plugin marketplace update jsonobject-marketplace

# 2. Hot-reload the active session
/reload-plugins
```

With `autoUpdate: true` on the marketplace (default), refresh also happens automatically at Claude Code launch.

## Skills

Every entry below is a skill (`skills/<name>/SKILL.md`). Since 1.24.0 the plugin ships no `commands/` files — Claude Code merged custom commands into skills, so each one still runs by name as `/deep-thinking:<name>`, and Claude can also pick it up from a matching request unless its frontmatter sets `disable-model-invocation: true`.

### LLM Wiki Skills

These skills turn a folder of markdown notes into an **LLM Wiki vault** — a grounded knowledge base with a section-level FTS5 BM25 index (`vault.fts5.db`) — and operate on it. Run `init-vault` once; the rest work inside the vault, in roughly this lifecycle order.

Vault frontmatter follows an **OKF-compatible contract** ([Google Cloud Open Knowledge Format](https://github.com/GoogleCloudPlatform/knowledge-catalog/blob/main/okf/SPEC.md)): every concept file carries the v0.1 required trio `type` / `description` / `timestamp`, plus two optional v0.2 keys — `stale_after` (re-verify-after date) and `status` (`draft`/`stable`/`deprecated`) — with the pipeline's provenance keys (`generated_by`, `human_reviewed`, `supersedes`, `superseded_by`) as OKF extension keys. `fts5-reindex.py` indexes all five — `type`/`timestamp`/`stale_after`/`status` as filterable columns, `description` as a searchable column — so `/ground` can filter by document kind, drop retired documents, and match curated summaries.

`stale_after` exists to keep review finite: `human_reviewed: false` never expires and therefore only accumulates, while a date turns the backlog into a queue you can actually work — review what expired, not everything.

| Skill | Description |
|-------|-------------|
| `/deep-thinking:init-vault [directory]` | Transform any folder of markdown files (or an empty folder) into an LLM Wiki vault in one shot — per-OS FTS5 trigram preflight, pipeline CLI install, `fts5-reindex.py` deployment, `_inbox/`/`_archive/`/`_answers/` scaffolding, `git init` + `.gitignore`, non-destructive CLAUDE.md vault protocol with command routing, and a BM25 smoke-query verification |
| `/deep-thinking:ground {question}` | 5-stage pipeline (Discovery → Map → Pinpoint → Verify → Augment) that grounds answers in the local `.md` archive with mandatory `file:line` citations; web augmentation only for proven gaps |
| `/deep-thinking:journal "{raw thoughts}"` | Turn a raw thought-dump into a clean, lineage-aware, ground-searchable entry in the monthly insight log — supports add, refine, promote, and review modes |
| `/deep-thinking:schedule {path-or-directory}` | Create, refine, or audit schedule/calendar markdown into month-anchored, bookmark-style ground-truth indexes optimized for grounding, RAG retrieval, and chunk-based parsing instead of narrative-stuffed tables |
| `/deep-thinking:deep-research {topic}` | Comprehensive multi-source research with 15+ searches, Reddit/news cross-validation, and Ki-Sho-Ten-Ketsu structured report — the primary way new long-form source documents enter the vault |
| `/deep-thinking:lint [scope]` | Vault health check — report-only lint that audits contradictions, supersession lineage, broken links, frontmatter provenance, and index freshness without mutating a single vault file |
| `/deep-thinking:save-answer` | Archive the previous grounded answer verbatim into `_answers/` — a quarantine folder permanently excluded from `/ground` and FTS5 indexing, so LLM-synthesized answers never feed back into LLM sources |
| `/deep-thinking:verdict [_answers/ file]` | Distil a settled thread into verdict cards — binding conclusions a future session obeys instead of re-researching, with rejects, appeal conditions, and a `stale_after` expiry. Runs on request ("file this as a verdict"); new cards land as `draft` and only the user's approval promotes them to `stable` |

### General Skills

Standalone research, writing, and creative utilities — no vault required.

| Skill | Description |
|-------|-------------|
| `/deep-thinking:pulse {topic}` | Morning briefing on a topic you follow: dated events since the last briefing, swept twice from different starts (local-language news in up to 37 countries; GitHub, Hugging Face, official price pages, Reddit), measured against your verdict cards, and checked by a fresh agent. Add `quick` for a single sweep. Remembers what it already told you, across topics, in `_pulse/told.jsonl` in a vault or `~/.local/share/pulse` elsewhere |
| `/deep-thinking:apprentice {a question about a field you are new to}` | Coach you inside the conversation from outsider to judging a field for yourself. Answers first, with sources; asks where you will use it and teaches only what that needs; starts from what your own files show you already know; lets you find the pattern in your own cases; and asks for your call before its own when you bring the real thing. Keeps one progress note per topic in `~/.apprentice/`. Also fires on its own when you say you are new to a field and ask about it |
| `/deep-thinking:best-stack {what you want to make}` | Propose and set up the best environment for your coding agent to build something on your own machine — core tool, agent access (CLI, MCP, skills), and a way for the agent to see its own result. Picks the newest combination someone independent has already finished with, checked against official pages. One pick, a runner-up, and what would change the answer; on request, a project skeleton with a small demo that tests the riskiest part |
| `/deep-thinking:meeting-notes {transcript}` | Transform meeting transcripts into narrative-driven documentation with counterparty research and verified terminology |
| `/deep-thinking:translate-kr {article}` | Transcreate English IT articles into native Korean with terminology verification and anti-translation-artifact rules |
| `/deep-thinking:blog-cover {title and concept}` | Generate anti-AI-looking blog cover image prompts for Gemini Nano Banana Pro with visual metaphors and title typography |
| `/deep-thinking:blog {topic or draft}` | 16-year veteran IT tech blogger framework — fact-based, source-cited content with mandatory bullet point formatting and inline hyperlinks |
| `/deep-thinking:five-lens {subject}` | Explain an object, brand, person, concept, or event through five lenses — TL;DR, one-liner, encyclopedia, sharp insights, narrative and metaphor. Every cell draws from one source-paired fact ledger, and a final trace deletes any era, figure, or "first/only/never" claim the ledger cannot back. Also fires on its own when you ask for "five lenses" |
| `/deep-thinking:library-ingest {source text}` | Ingest a long-form source (book, paper, report) into the library as canonical text — valid CommonMark under a Dublin Core metadata block, in the author's divisions — with a structure ledger and a passage-level search index. Seven steps with checkable completion criteria; per-work `rules.json` fixes what the normalizer misreads, and the source as received stays untouched in `raw/`. |
| `/deep-thinking:library-query {question}` | Answer from the library's canonical texts with verbatim quotes anchored to file and line. Spelling bundles, whitespace-insensitive search (`--work`, `--not-work`), quote blocks, absence blocks for one work, the whole library, or the whole library except named works, and a checker (`library-quote-check.py`) that rejects altered quotes, loose anchors, and absence claims for a spelling the text has as typed. |
| `/deep-thinking:interpretation-init [owner] [room name]` | Turn a repo into a reading room (사유의 방) for one owner — run after `init-vault`, before the first book. Asks whose room it is and what to call it (사유의 방 is the suggestion), then writes the hooks, the engine and library scripts, a `CLAUDE.md` block naming the room and its owner with the session guide and a distilled profile of how a name-coining reader talks (the init-vault protocol stays below, unfollowed), and `interpretation/`; for cloud use, autosave and the skills vendored into the repo. Books then come in through `library-ingest`, and `CLAUDE.md` is yours to edit outside the block. |
| `/deep-thinking:interpretation-save` | The reader's second brain, landed by hooks — every turn becomes a numbered reading in the reader's own words with the passages the answer quoted, chained to the readings before it, with no "save" command and no model in the loop. The reader's coined names (and every speech-to-text spelling of them) grow in `names.tsv`; their own words for firm and not-yet set the status. The skill firms up, retitles, or corrects a reading. The hooks ship with the plugin and wake only in a reading room — a repo whose library `library-ingest` has indexed — so the first book is the only setup. Set a repo up with `interpretation-init`. md files + SQLite FTS5 BM25 only. |
| `/deep-thinking:interpretation-query` | Bring back what the reader said before — about a work, an idea, one of their names, what is still tentative or was taken back, and where the last session stopped (including the question the assistant left open) — in the reader's own words, with reading numbers. |
| `/deep-thinking:interpretation-digest [idea or work]` | Write or refresh the digest pages that gather the reader's numbered readings by idea — where their thinking stands, what they settled, what is open. Each line quotes the reader or points at readings; the pages are rewritten from the readings every time and the readings themselves are never edited |
| `/deep-thinking:brain-init` | Turn a private repository into a second brain for one owner — asks only their name and language, then installs the engine, the hooks, the session guide and the brain skills into the repository itself, so a cloud session with nothing but that repository attached keeps everything the owner says. Autosave is always on |
| `/deep-thinking:brain-save` | Firm up what the hooks already landed, in the owner's own words only — settle or hedge a record, name a theme, keep a dictation spelling, take words back, make an earlier utterance a record without asking the owner to repeat it, keep a standing rule about how to be answered (never about what to conclude) |
| `/deep-thinking:brain-query` | Bring back what the owner said or decided before, word for word with dates, and keep three things apart: the owner's words, an answer they accepted, and what the assistant only said |

## Usage Examples

```bash
# What is new on a topic since the last briefing
/deep-thinking:pulse smart glasses

# Deep dive into a specific topic
/deep-thinking:deep-research Claude Code plugin marketplace best practices

# Learn a field you are new to, starting from a question
/deep-thinking:apprentice I know nothing about coffee. Why are a long black and an americano separate on the menu?

# Find the best stack for a job, and prove it with a small demo
/deep-thinking:best-stack a third-person 3D exploration game that opens from a link, with a demo

# Process meeting transcript
/deep-thinking:meeting-notes [paste transcript or provide file path]

# Translate English IT article to Korean
/deep-thinking:translate-kr [paste English article or provide file path]

# Generate blog cover image prompt
/deep-thinking:blog-cover "Why Microservices Fail" | "complexity debt accumulates faster than you think"

# Write an IT tech blog article with source-cited bullet points
/deep-thinking:blog Why Microservices Fail — complexity debt patterns from 16 years of post-mortems

# Ground an answer in your local markdown archive
/deep-thinking:ground What does my archive say about microservices failure modes?

# Refactor a schedule file into a ground-truth index
/deep-thinking:schedule schedules/schedule-2026-06.md --mode=refine

# Capture a raw thought-dump into the monthly insight log
/deep-thinking:journal "realized passive index investing only works if I never check prices"
```

## Requirements

- Claude Code 1.0.33+

### MCP Server Dependencies

| Skill | Required | Optional |
|-------|----------|----------|
| `/deep-thinking:init-vault` | None | - |
| `/deep-thinking:ground` | None | Brave Search, Reddit, Fetch (Stage 5 gap-filling only) |
| `/deep-thinking:journal` | Time | - |
| `/deep-thinking:schedule` | None | - |
| `/deep-thinking:deep-research` | Time, Brave Search, Reddit | - |
| `/deep-thinking:lint` | None | - |
| `/deep-thinking:save-answer` | None | - |
| `/deep-thinking:pulse` | None (Python 3) | Brave Search, Reddit, Fetch (built-in web search otherwise) |
| `/deep-thinking:apprentice` | None | Brave Search, Fetch (built-in web search otherwise) |
| `/deep-thinking:best-stack` | None | Brave Search, Reddit, Fetch, Context7 (built-in web search otherwise) |
| `/deep-thinking:meeting-notes` | Time, Brave Search | Context7, Fetch |
| `/deep-thinking:translate-kr` | Brave Search | - |
| `/deep-thinking:blog-cover` | None | - |
| `/deep-thinking:blog` | Time, Brave Search, Reddit | Fetch, Context7 |

### Quick MCP Setup

```bash
# Time
claude mcp add time -s user -- uvx mcp-server-time

# Brave Search (get API key: https://brave.com/search/api)
claude mcp add-json -s user brave-search '{"command":"npx","args":["-y","brave-search-mcp"],"env":{"BRAVE_API_KEY":"YOUR_API_KEY"}}'

# Reddit
claude mcp add reddit -s user -- uvx --from git+https://github.com/adhikasp/mcp-reddit.git mcp-reddit

# Context7 (Library Documentation)
claude mcp add context7 -s user -- npx -y @upstash/context7-mcp

# Fetch (Web Crawling)
claude mcp add fetch -s user -- uvx mcp-server-fetch
```

### CLI Tools for `/deep-thinking:ground`

The 5-stage pipeline relies on modern shell CLIs, plus SQLite (FTS5-enabled) and Python 3 for the BM25 index that ranks Stage 1 candidates. One-shot Homebrew install:

```bash
brew install fd ripgrep bat sd fzf scc tokei yq glow lychee sqlite python mq
```

| Tool | Role |
|------|------|
| `fd` | Stage 1 filename match |
| `rg` (ripgrep) | Stage 1 content scan; Stage 3 `-C 5` context extraction |
| `mq` | **Stage 2 Markdown AST heading extraction — critical.** Zero false positives on `##` inside code blocks |
| `yq` | Stage 1 YAML frontmatter filtering |
| `glow` | Stage 4 render verification |
| `lychee` | Archive-wide link validator |
| `sqlite` | **Stage 1 BM25 ranking via `vault.fts5.db`** — FTS5-enabled SQLite CLI; biggest context-budget saver when the index exists |
| `python` | Runs `fts5-reindex.py` at the vault root to (re)build `vault.fts5.db` with the trigram tokenizer (~3s for 200 files) |
| `bat`, `sd`, `fzf`, `scc`, `tokei` | General modern-CLI layer referenced by Stage 0 tool awareness |

> Homebrew's `sqlite` ships with FTS5 compiled in, unlike some system-shipped builds. After install, ensure `$(brew --prefix)/opt/sqlite/bin` is on your `PATH` so `sqlite3` resolves to the FTS5-capable binary rather than the OS default.

#### Optional but Recommended — Build the FTS5 Index

The `/deep-thinking:ground` pipeline runs without an index (Stage 1 falls back to `rg`/`Grep`), but the FTS5 index unlocks **BM25-ranked candidate selection** — the single biggest context-budget saver across the 5 stages, especially for CJK substring matching via the trigram tokenizer.

> **Shortcut:** run `/deep-thinking:init-vault` inside the folder — it performs the CLI preflight above, deploys the script, scaffolds the vault conventions, builds the index, and verifies it with a BM25 smoke query, all in one command. The manual steps below remain for setups outside Claude Code.

Drop `fts5-reindex.py` into the markdown directory you want to ground against (it auto-detects its own parent as the vault root) and run it once:

```bash
# 1. Copy the script into the LLM Wiki / markdown archive root
cp ~/.claude/plugins/marketplaces/jsonobject-marketplace/plugins/deep-thinking/fts5-reindex.py /path/to/your/llm-wiki/

# 2. Build vault.fts5.db at that root (~3s for ~200 files)
cd /path/to/your/llm-wiki
python3 fts5-reindex.py
```

Re-run after major edits to refresh the index. If `vault.fts5.db` is absent or stale, Stage 1 transparently falls back to `rg`/`Grep` — the index is purely an acceleration layer.

**The reindex is also the vault's lint pass.** Because the run already reads every file and parses every frontmatter block, it prints a `[contract]` report on stderr for free — frontmatter gaps, `human_reviewed: false` counts, expired `stale_after`, `status: deprecated`, off-contract `type` values, and oversized files (per the `/ground` context-budget table). It is report-only: it never edits a file and never fails the run. Deterministic counting costs zero tokens and returns the same numbers on every OS, so judgment work — contradictions, semantic duplicates, claims that rotted inside a file that has not expired yet — is left to `/deep-thinking:lint` and the agent. Adopt a wider `type` vocabulary without editing the script: `OKF_TYPES="a,b,c" python3 fts5-reindex.py`.

The optional Stage 5 MCP servers (Brave Search, Reddit, Fetch) are already covered in **Quick MCP Setup** above — no ground-specific MCP is required.

## License

MIT
