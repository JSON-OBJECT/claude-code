---
name: best-stack
description: Finds and sets up the best current environment for an agent to build something on the user's own machine — the tech stack plus the CLIs, MCP servers, skills, and run-and-check loop that let the coding agent do the work itself — fitted to the requirements, machine, budget, and quality bar, and proven with a small working demo. Use when the user asks what to build something with, which engine, framework, model, CLI, or MCP server to pick, what the best or latest setup is right now, or wants the skeleton of a project set up before building — for any kind of work an agent can do (games, apps, video, data, documents, automation), even when they never say "stack", and even when the answer seems obvious, since it reads what practitioners on Reddit use today instead of answering from memory.
argument-hint: "<what you want to make or automate> [+ constraints] [+ \"with a demo\" | \"quick\"]"
---

# Best Stack

Propose, and on request set up, the best environment for **you, the agent in this session,** to build this on this machine:

**$ARGUMENTS**

Two rules decide the pick:

- **The loop closes.** You can write, run, see the result, and fix it yourself, with no human relaying the screen. Judge the whole combination: the core tool, how you drive it (files and CLI, API, MCP, skills), how you see its output, and supporting pieces.
- **Someone finished with it.** Choose the newest combination that independent people have already carried to the finish. A dazzling newcomer goes on the watch line; its undiscovered blockers cost the user a rebuild.

**Read Reddit first, every time, above all when you already know the answer.** This skill exists because a capable model asked "what is best?" will answer well from memory, and the better it sounds, the harder it is to notice that the field moved last week. What you lack is **field knowledge**: what practitioners are using, breaking, and abandoning this week. It never comes with a model, however capable, and Reddit is the best place to start looking for it. Write down the answer you would have given, then go and find out what it missed. An earlier report or a saved note is the same kind of memory: a place to start looking.

## 1. Frame

Measure, read-only: the machine, the agent (version, connected MCP servers, skills, plugins), and any existing project. Read names only: a plain `claude mcp list` or a configuration file prints API keys into the session, so in Claude Code use `claude mcp list | sed 's/: .*//'`. On WSL, a container, or a remote host, find which side the GPU, browser, and GUI apps live on; tools break at that boundary.

**In a deep-thinking vault, look for a verdict card before researching**: `./verdict-lookup.sh <keyword>`, trying several keywords of three characters or more. A card sets how much to research; Reddit is still read either way.

- **Live card, same requirements: re-check it.** Read recent threads for the card's appeal conditions and for contenders newer than the card, and confirm its versions, prices, and licenses on official pages. Report what changed, or that the pick stands as of today. If an appeal condition has fired or a newcomer could win, go on to the full research.
- **Expired card, or different requirements, machine, or budget: research in full**, with the card's rejects and known failures as leads to re-check.

**Question the request before researching it.** People name the tool they have heard of, not the one that fits. Run a few searches on the framing itself: is this the right kind of tool, is it outdated, what do experienced people say to use instead, what does it depend on. If the premise is off, say so first and research the better question. Also search what people wish they had known before starting: prerequisites, the part that took most of the work, why some gave up on the whole idea. **Follow each blind spot to its answer.** Spotting it is half the job: research that direction as seriously as the original question, and let it move the pick, the scope, or the order of work.

Ask at most three questions, only where the answer changes the pick, each with your assumed answer. If nobody can answer, proceed and state the assumptions.

Keep exact hardware, names, paths, and project details out of search queries: "10GB GPU", not the card's model. If the user's data must stay on the machine and your model runs in the cloud, whatever you open or print leaves: work through scripts that report structure only.

## 2. Research

Community threads tell you what people tried, where it broke, and what they left. Read [REDDIT.md](REDDIT.md) before the first search and dig that way; give its path to any subagent that researches. Versions, prices, licenses, and maintenance come only from official pages opened today. Start from today's date and the latest releases, then work back. Search in English and once in the user's language, where regional formats and local failures show up. Look at recent videos for exact settings and for whether the thing really runs; read their transcripts when you can. When a page is blocked, reach the same fact another way before calling it not confirmed. Date every claim, and check which version a complaint was about: a blocker from two releases ago may be fixed, and a success may no longer reproduce.

**Build the slate from two sides**: names practitioners use, and the current leaders on independent leaderboards, catalogs, and price pages. Reddit alone misses a strong option nobody in those threads has tried; rankings alone miss what breaks in real work. Every serious contender you came across ends with a stated fate, so none disappears silently, least of all one that is much cheaper. Before proposing to build a piece yourself, search repositories for one that already exists and is maintained.

Then try to knock out your front-runner. Stop when more searching no longer changes the pick and each of these is filled or marked **not confirmed**:

- two independent people who finished comparable work with it, used the way you propose to use it
- its known failures, and why people left it
- current version, last release, price, license
- it runs here, and you can see its result from here
- what the user did not ask but would regret not knowing, or where you looked and found nothing

Take the time this needs. Only a request for a quick answer cuts it to one round, labeled as such.

## 3. Report

In the user's language, claims linked to pages you opened, about forty lines so it reads on one screen; keep the rest for when they ask:

**Pick** and why it wins here · **You didn't ask, but** · table of core / agent access / eyes / support with versions and what is already installed · **Proof it finishes** · **Where it hurts** · **Runner-up** and when it is better · **Ruled out**, three at most · **Watch**, the one newcomer or event that would change the pick · **Assumed / not confirmed** · **What memory would have said**, and what today's reading changed, in one line · **Checked** date and time, and what is about to change (announced releases, betas, price changes) · set-up commands

**You didn't ask, but** holds up to three findings that change what the user builds, what it costs, or what they will regret, each as what they missed, the source, and the answer you found for it, already built into the recommendation where it applies. They belong there even when the pick stays the same, because nobody can ask about what they do not know exists.

End by offering the set-up: what it installs, what it changes in the agent's configuration, what the demo proves, and which rival it runs against when the choice is close. In a vault with a verdict layer, offer to keep the result as a card too (section 5). Continue without asking only if the user already asked for a set-up or demo.

## 4. Set up and prove

Work in one new folder with project-local installs and project-scoped agent configuration. Ask before anything beyond it: system-wide installs, admin rights, global agent settings, paid calls, sign-ins, uploads, very large downloads.

1. **Close the loop first**: run it, capture what it shows, break it on purpose, and see the error.
2. **Demo the riskiest part**, the thing most likely to sink this pick here, with the proof named in advance. An install that succeeds or a blank window proves nothing. Use real input and inspect the real output.
3. If it fails from a limit of the stack rather than a set-up mistake, demo the runner-up and correct the pick. If the top two are too close to call, demo both; the comparison only means something when it includes the strongest rival, not the easiest one.
4. Leave a clean skeleton with an agent instruction file holding the run command, the check command, and the traps you found. Pin the exact versions that passed, so the project keeps working after the recommendation goes stale. Stop what you started. Show the evidence and what is left for a human to judge.

## 5. Keep it

Only in a vault with a verdict layer (`verdicts.md` at its root), and only once the user says yes. After a set-up, offer again if the demo changed the pick. File it with the `verdict` skill:

- **Amend the card that already owns the question**, wherever it lives. Mint only when none does, in the domain the vault's own instructions name, otherwise by the `verdict` skill's own rule.
- **One card per thing to build** ("a browser 3D game"), not per tool. It holds the pick with exact versions, the rejects with reasons, where it hurts, the appeal conditions (the **Watch** line belongs here), and whether the demo **passed, failed, or was not run**.
- **Expire it in 30 to 60 days**, sooner when a release or price change is already announced.
- Describe the machine by class ("10GB GPU"). A stack for a private or company project goes to the vault's private card root if it has one; with none, ask before writing.
