# Digging Reddit

Reddit is the best starting place for field knowledge: what people use now, what broke, and what they left, argued over in one place you can browse. Search answers questions you already know to ask; the feed shows what you did not know existed. Use both, in five passes that feed each other. Write queries in English whatever language the user speaks.

## 1. Let the results name the subreddits

Search all of Reddit first, limited to the last month: `site:reddit.com <task in the words practitioners use> <agent name>`. Count which subreddits keep coming back. They are often not the ones you would have guessed, and the obvious big one is often beginners or bans the topic.

Pick three to five across these roles: the **task** (people who make this thing), the **tool** (users of each candidate), the **agent** (people driving the same coding agent), and the **overlap** (people making this thing with agents), which is usually the richest. Check who runs a subreddit named after a product; a vendor's own is support and promotion. A subreddit devoted to one candidate also makes that candidate look like the whole field, so start with neutral ones and, if you read one tool's subreddit, read its rivals' too. If the user names subreddits they follow, start with those.

## 2. Read the feed like a regular

Do what a practitioner does over morning coffee: open the hot list of each chosen subreddit, about 30 posts each, one subreddit at a time, and read down the titles before searching for anything. Add the subreddits of what is already installed here, since that is what this user's own feed would show.

Open the posts that carry stack information, about ten in all:

- **Arguments**: more comments than votes. That is where people defend and attack a choice.
- **Long builds**: "4 months in", a repository, a cost, a breakdown of the tools used.
- **Unknown names**: a tool you have never seen, above all one built for agents.
- **Pinned posts**: megathreads, weekly tool threads, and resource lists.

Gallery subreddits, where finished pieces collect votes, rarely say how a thing was made; use them to see the quality bar and spend the reading time in workshop subreddits, where people post settings, failures, and timings.

Write down every tool named and how often it is named by unrelated people. That tally is the current stack as people live it, and it can overturn the candidate list you brought.

## 3. Query inside each one

Restrict to one subreddit at a time (`site:reddit.com/r/<name>`) and vary the intent, not just the wording:

| Intent | Words that find it |
|---|---|
| Leaving | "switched from", "went back to", "gave up on" + tool |
| Comparing | tool A vs tool B, "same prompt", "tested" |
| Finishing | "released", "months later", "postmortem", "what I learned" |
| Hitting a wall | tool + the exact error, limit, or platform |
| Newest | the version or model number released most recently |

Regret words across all of Reddit return noise; inside the right subreddit they return the threads you need.

**Keep it recent.** Always set a time filter, since an unfiltered search favors threads that are months or years old. Go last month first, then last week for what just changed, and the last year only to find people who lived with a tool. When a tool shows no date, compare post IDs: they are base-36 numbers that only go up, so a higher ID is a newer post.

## 4. Read the thread to the bottom

Open the thread before citing it; a search snippet is not evidence. A complaint often has its workaround in the replies, and posters sometimes take it back there, so link every claim you carry over and report the whole outcome, including what counts against your pick. Ask for many comments and deep replies (such as 100 comments, depth 6), because defaults return only the top layer. The sentence that decides a pick is often a low-scored reply: someone answering "why not X?" with what happened when they tried. Votes measure agreement and timing, not experience.

Take from each thread: who tried what, on which version, how far they got, what stopped them, and what they use now. Keep how they did it along with what they made, because a result reached another way is not proof for yours, and one unanswered post is only a lead. Weigh by proof shown (a repository, a playable link, logs, costs, a named failure). Discount launch posts, a poster whose history is one product, and links with a referral.

## 5. Follow the names

Every tool, repository, or workaround you did not know is a new query. So is every "don't use X, use Y", every notice that something is deprecated, and everything the front-runner needs in order to work. Run it through pass 3, and open the repository's issues for the same complaint. When two threads disagree, look for what differs: version, platform, project size, or which agent.

**Done when** a full round of new queries turns up no new candidate, no new failure of the front-runner, no new surprise worth telling the user, and no one who left it for a reason you have not seen.

## Doubt Reddit too

Reddit leans toward English speakers, hobbyists, and solo builders, and makers post their own launches there. After reading the feed, ask whether the people doing this exact work are really here. Signs that they are not: few recent threads, beginners answering beginners, mostly showcases, or threads that keep pointing to another place.

Then follow the practitioners to where they are, such as GitHub issues, a project's forum or Discord, model catalogs, or blogs and communities in the user's language, and dig the same way. Do the same when Reddit cannot be opened, and say so. In the report, name the source that decided the pick, even when it was not Reddit.
