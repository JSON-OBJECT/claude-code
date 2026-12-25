---
name: pulse
description: Briefs the user on what is new in the world on a topic they follow, like a morning newsletter written for them — dated events since the last briefing, gathered from local-language news in several countries and from Reddit, with what each one changed. Use when the user asks for the latest news, trends, or developments on a topic ("동향", "최신 소식", "what's new in X", "what happened overnight"), asks what changed since last time, or wants a daily or morning update, even when the answer seems known, since anything remembered is already old.
argument-hint: "<topic or question> [since when] [quick]"
allowed-tools: Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/pulse.py" *)
---

# Pulse

Tell the user what is new, worldwide, on:

**$ARGUMENTS**

The reader follows this topic and opens this most mornings, the way others open a newsletter. They already know the background and yesterday's news. They want to know **what happened since they last looked, whether it is true, and what it changes**. The two failures that cost their trust are telling old news as new and missing the thing everyone else will mention today.

**News is an event with a date.** Something was released, ruled, priced, broken, withdrawn, measured, or widely turned against, on a day you can name. A popular post, a gallery, an opinion piece, or a topic that is simply always discussed is not news. Votes tell you how big a community is, so never rank by them.

The helper below supplies the dates. It needs only Python 3 and the network:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/pulse.py" told "smart glasses"
```

## 1. See what they already know

Run `told` with this topic. It lists the last briefing on each topic, every story told lately under any of them, and stories that were found but held back, which are yours to tell today if they still matter. The same topic may be on record in other words; reuse that name.

**The record decides what is new; the window only decides where to look hardest.** Look hardest at the time since the last briefing (the last 24 hours when there is none), and always sweep the last 7 days as well, because every briefing misses something and this is the only chance to catch it. An event in neither the record nor a live card is new to this reader even if it is ten days old. A story already told under a neighbouring topic gets one line here, not a second telling. If the user named a period, use theirs.

If the topic is a question, the briefing answers it. If it is broad ("AI"), keep it broad and let the day's events decide what matters; do not ask the user to narrow it.

**Then see what they already use and have decided.** What changed can only be judged against where this reader stands. In a deep-thinking vault that is the verdict layer: run `./verdict-lookup.sh <name>` with the names in this field, one or two at a time (models, products, companies; the topic's own wording usually finds nothing), and again for the names the sweep turns up. Read the live cards that own a current choice, follow the cards they link to for how that choice is made, and note what they use now, what they rejected and why, and what would reverse it. Expired cards show only what they once thought. Elsewhere, use what the project and this conversation show.

- A fact already in a live card is known, exactly like a story already told.
- A way of deciding that a card rejected, such as going by leaderboard rank, is not how to frame the news for them.
- An event that meets a card's reversal condition, or breaks a number the card reasons from, is the news they most need. Name the card and every line in it that is now wrong, and whether its reversal condition is met in full or in part.

Cards are private. Search the web for public names only, never for what a card says about the reader or their work.

## 2. Sweep

One sweep is a sample. It finds what its first queries led to and cannot tell what it missed, so **sweep twice from different starting points**. When you can start agents, start two in the same message and let neither know what the other is doing:

- **The press sweep** starts from countries: the news editions, the national stories, regulators and courts, the big announcements.
- **The makers' sweep** starts from the places where the field breaks its news and from Reddit, and opens the official price page and changelog of every product the reader uses or is weighing. Those pages are opened every time, whether or not anything hinted at a change, because they move without a headline.

Give each the topic, the window, the names to cover, this file to read sections 2 and 3 from (`${CLAUDE_SKILL_DIR}/SKILL.md`, from "Settle where" on; the agent sweeps alone and starts no others), and the helper's full path (`${CLAUDE_SKILL_DIR}/scripts/pulse.py`). Give it public names only. Ask for a list of every dated event it found, small ones included: what happened, the day, the status, the exact figures with their conditions, the page it opened, and what it could not read. Without agents, do the two in turn. If the user asked for a quick one, make a single sweep, starting from the products they use, and say so in the last line.

Then merge. What only one of them found, and what they disagree on, is where to open the original yourself. The rest of this section is how to sweep.

**Settle where this field breaks its news first, and read that place itself.** A name you do not recognise is a lead, not noise: what you remember of this field is out of date by definition. The press is only one answer, and for fields where people build things it is the wrong one: a tool that changes tomorrow's work can go out on GitHub and never see a headline. Courts and regulators break rulings, exchanges break deals, official blogs and changelogs break products, GitHub and Hugging Face break tools and open models. Name the two or three places insiders check for this topic and open them every time. For anything made with code or models:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/pulse.py" made --since 7d Comfy-Org/ComfyUI org:MiniMaxAI new:"minimax h3"
```

It lists a repository's releases, an organisation's new models, and what was just published under a name, with exact times. Take the names from this week's Reddit feeds, where makers say what they are using, and run it again on every repository those threads link: `new:` finds what was just created, and only the repository's own name finds a new version of something older.

**The world's news, in its own languages.** Choose four to seven countries for this topic: where it is made, sold, regulated, and argued over, plus the user's own. Write each query in that country's words, not a translation of the English term: smart glasses are "AI眼镜" in China.

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/pulse.py" news --since 24h US:"smart glasses" CN:AI眼镜 JP:スマートグラス KR:"스마트 글래스"
python3 "${CLAUDE_SKILL_DIR}/scripts/pulse.py" news --since 7d US:"Rokid" US:"Even Realities" CN:雷鸟创新 US:"Android XR glasses"
```

It prints local publishing times, how many outlets ran each story, and Hacker News. The first form, the topic itself, finds what everyone covers. When one story fills the list, run it again without that story (`'US:"smart glasses" -Meta'`, quoted whole) to see what it buried. The second form, one query per name over 7 days, finds the rest: a release is usually headlined by its own name, never by the topic, and specialist news sits at the bottom of an outlet count. Take the names from the record, the feeds, and the field's current leaders; ten or more is normal. Run the countries first: when the feed starts refusing, a missing name can be found another way, but a missing country leaves no trace. Anything listed as NOT READ is a gap, so run it again, then fall back on the session's own news search set to that country.

**Reddit, as a regular reads it.** News says what was announced; Reddit says what broke, what turned out to be hype, and what people switched to this week. Search `site:reddit.com` for the topic over the last week to see which subreddits keep coming back, then read the hot list of three to six, about 25 posts each. Leave out the giant general ones unless they carry the topic. Feeds mix today's posts with old ones and usually show no dates, so get rough ages from the post IDs, all lists together:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/pulse.py" age 1yslhnn 1yt69fn 1yswjj9
```

Open the threads that carry an event or an argument (more comments than votes) and read deep into the replies, where the correction usually is. When the field is led from a country that is not on Reddit, read that country's own community the same way, in its language: a Chinese product's users are on Chinese forums.

Use whatever search and reading tools the session has. When a source will not open, reach the same fact another way, and name it in the last line of the briefing if you could not.

**Done when** another query brings only stories you already have, every part the topic names has been swept in its own right ("AI image and video" is two sweeps), and neither a country nor a first-hand place is left unread.

## 3. Check each story

Before a story goes in, open the page it rests on, and the original if that page is a rewrite. Settle five things:

- **When it happened.** An article from this morning is often about last week, and in a 7-day sweep a follow-up is all you see of anything older. The date of the page you opened is not the date of the event. Unless the page states the day, find when the story broke:

  ```bash
  python3 "${CLAUDE_SKILL_DIR}/scripts/pulse.py" when US:"meta muse glasses"
  ```

  When the day still will not settle, write "first report found <date>", in the briefing and in the record alike.
- **Whether it is new to this reader.** If an earlier briefing told it, it returns only when something moved, and then you report the movement.
- **How real it is.** Announced, in preview, usable today and where, in force, or only claimed. A vendor's own numbers are the vendor's. A story that many outlets copied from one source has one source.
- **What it really says.** Shortening is where a true story turns false. Keep its direction: a rule that lets one thing in and keeps another out is both, in the order the source gives them. Keep each gain with its own limit: a product's best figure and its safest mode are often different settings, and a price holds for one resolution or input. Keep who is affected as wide or as narrow as the source has it, use "first", "only" and "still" just when a source says so for the whole field and not one product line, and give a reason for a change only when a source gives it. Before telling the reader anything they might act on, open the maker's own documentation, not a summary.
- **What it changed.** Compare with the state before: the old price, the old record, the previous rule. If you cannot name a difference, it is not a story.

Then try to break the lead: look for a denial, a correction, or an earlier date. Do the same for the claim that nothing happened, by checking the field's biggest names once more.

## 4. Write the briefing

In the user's language, for a phone on the way to work: about three minutes, no tables, news first.

```markdown
**<What changes this reader's choices most, in a sentence or two, with its limit. On a quiet day: "Quiet since yesterday.">**

### <Headline saying what happened>
<event date> · <where> · <announced | preview | on sale | in force | reported | claimed>
<Two to four sentences: what is different from before, the detail that decides whether it matters to this reader, and what is still open. Link the page you opened.>

### Found late
- <event date> <An older event no briefing or card had, that changes no choice of theirs. One or two sentences with its link.>

### From the people using it
- <Experience, not releases: a thing that broke, a promise that failed in real use, a workaround, a switch they are making. With date and thread.>

### Still moving
- <A story told earlier that took a step: what it was, what it is now. A thing an earlier briefing got wrong goes first, corrected plainly.>

### Coming up
- <date> <A deadline, launch, ruling, or event that today's reading turned up.>

### You might have missed
<One thing outside the user's wording that will reach this topic: a neighbouring field, a country the English press ignored, a small post that explains a big story.>

*<Window · countries and communities read · what you could not open or confirm>*
```

**A story earns its own headline by changing something this reader would do or decide**, whatever its date; at most five, and everything else is one line. Keep the whole briefing to about fifteen items: past that, the ones that matter are lost among the ones that do not, and what you leave out is held, not lost. **Lead with the story that changes what this reader would do or decide today**, whoever announced it and however little it was covered: for someone who makes AI video, a release that removes a limit they work around comes before an executive leaving, and a version number that changes nothing for them is not a story at all. When everyone is talking about something that leaves this reader's choices alone, it goes second, short, so they are not the last to know. The first may run longer when it earns it. On a quiet day there may be one headline or none. Drop any section with nothing in it. Someone reading only the headlines and the lines under them should still come away with the news.

Where sources disagree, say who says what, and trust the original document over the coverage. Give the news and stop there: scores, rankings by votes, and suggested follow-up research do not belong in it.

## 5. Have it checked, then remember it

**The one who wrote a briefing cannot see what it left out or bent.** Give the draft to a fresh agent, with the sweeps' reports, the paths of the cards you read, and this instruction: do not search for more news, and return only

- each line of those cards that something in the reports touches and the draft does not mention, or gets wrong;
- each price, date, and sentence with "only", "still", "no", "first" or a stated reason, that the page behind it does not support, after opening that page;
- each event in the reports that is not in the draft, so that you can hold it with a reason or mark it known.

Fix the draft from its answer, the order of the stories included. On a quick briefing, or without agents, go through the three lists yourself.

Then record it, and send it. Record as told exactly the stories in the briefing, since those will not be told again. One line per story: event date, what happened, and the state you left it in, which is what tomorrow compares against. Record a quiet day too, with empty input.

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/pulse.py" keep "smart glasses" <<'EOF'
2026-12-24 | Dutch court orders Meta to stop selling its glasses | in force; Meta says it will appeal; fines start 01-18
EOF
python3 "${CLAUDE_SKILL_DIR}/scripts/pulse.py" keep --held "smart glasses" <<'EOF'
2026-12-10 | Xiaomi AI Glasses Pro on sale in China, 2,799 yuan | two weeks old; briefing already long
EOF
```

The record only marks what has been told. It is never a source for what is true today: a state written there ("no draft mode yet") is a thing to check again, not to repeat.
