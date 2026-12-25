#!/usr/bin/env python3
"""Dated evidence for the pulse skill. Standard library only, no keys.

  pulse.py told [TOPIC]                       what earlier briefings already told, on any topic
  pulse.py keep [--held] TOPIC < lines        record this briefing, one story per line;
                                              --held for stories found but left out
  pulse.py news --since 24h US:"smart glasses" JP:"スマートグラス" ...
  pulse.py when US:"meta muse glasses"        day by day, to find when a story broke
  pulse.py made --since 7d Comfy-Org/ComfyUI org:MiniMaxAI new:"minimax h3"
                                              releases, and what was just published
  pulse.py age ID_OR_URL ...                  when Reddit posts were written

--since takes 24h, 3d, or an ISO time. The ledger is one file for all
topics: _pulse/told.jsonl in a deep-thinking vault, otherwise ~/.local/share/pulse.
"""
import argparse
import concurrent.futures as cf
import datetime as dt
import email.utils
import json
import math
import pathlib
import random
import re
import sys
import unicodedata
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

NOW = dt.datetime.now().astimezone()
EDITIONS = {  # region: (interface language, edition language)
    "US": ("en-US", "en"), "GB": ("en-GB", "en"), "CA": ("en-CA", "en"),
    "AU": ("en-AU", "en"), "IN": ("en-IN", "en"), "SG": ("en-SG", "en"),
    "KR": ("ko", "ko"), "JP": ("ja", "ja"), "CN": ("zh-CN", "zh-Hans"),
    "TW": ("zh-TW", "zh-Hant"), "HK": ("zh-HK", "zh-Hant"),
    "DE": ("de", "de"), "FR": ("fr", "fr"), "IT": ("it", "it"),
    "ES": ("es", "es"), "NL": ("nl", "nl"), "PL": ("pl", "pl"),
    "BE": ("nl", "nl"), "CH": ("de", "de"), "AT": ("de", "de"),
    "SE": ("sv", "sv"), "NO": ("no", "no"), "MY": ("en-MY", "en"), "PH": ("en-PH", "en"), "TR": ("tr", "tr"), "RU": ("ru", "ru"),
    "UA": ("uk", "uk"), "IL": ("he", "he"), "SA": ("ar", "ar"),
    "AE": ("ar", "ar"), "BR": ("pt-BR", "pt-419"), "PT": ("pt-PT", "pt-150"),
    "MX": ("es-419", "es-419"), "AR": ("es-419", "es-419"),
    "ID": ("id", "id"), "VN": ("vi", "vi"), "TH": ("th", "th"),
}


def since(text):
    m = re.fullmatch(r"(\d+)([hd])", text)
    if m:
        n = int(m.group(1))
        return NOW - (dt.timedelta(hours=n) if m.group(2) == "h" else dt.timedelta(days=n))
    try:
        return dt.datetime.fromisoformat(text.replace("Z", "+00:00")).astimezone()
    except ValueError:
        sys.exit(f"--since: use 24h, 3d, or an ISO time, not {text!r}")


def stamp(t):
    return t.astimezone().strftime("%m-%d %H:%M")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (pulse feed reader)"})
    for wait in (3, 8, 20, None):  # Google News answers 429 or 503 to a burst, then recovers
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            limited = e.code == 403 and "api.github.com" in url  # ten searches a minute
            if wait is None or not (limited or e.code in (429, 500, 502, 503)):
                raise
            if limited:
                wait = 25
        except (urllib.error.URLError, TimeoutError):
            if wait is None:
                raise
        time.sleep(wait + random.random() * 2)


# ---------- news ----------

def grams(title):
    s = "".join(c for c in unicodedata.normalize("NFKC", title).lower() if c.isalnum())
    return {s[i:i + 2] for i in range(len(s) - 1)}


def cluster(items):
    """Fold headlines about one story together, keeping the earliest time seen.

    Alike titles weeks apart are different events (one state's ban, then another's), so a
    headline joins a story only within two days of the last one that did."""
    out = []
    for it in sorted(items, key=lambda i: i["time"]):
        g = grams(it["title"])
        for c in out:
            if (it["time"] - c["last"] <= dt.timedelta(days=2) and g and c["g"]
                    and 2 * len(g & c["g"]) / (len(g) + len(c["g"])) >= 0.6):
                c["outlets"].add(it["outlet"])
                c["last"] = it["time"]
                break
        else:
            out.append({**it, "g": g, "last": it["time"], "outlets": {it["outlet"]}})
    return sorted(out, key=lambda c: (-len(c["outlets"]), -c["time"].timestamp()))


def google_news(region, query, start):
    hl, lang = EDITIONS[region]
    days = max(1, math.ceil((NOW - start).total_seconds() / 86400))
    q = urllib.parse.urlencode({"q": f"{query} when:{days}d", "hl": hl, "gl": region,
                                "ceid": f"{region}:{lang}"})
    items = []
    for i in ET.fromstring(get("https://news.google.com/rss/search?" + q)).iter("item"):
        when = email.utils.parsedate_to_datetime(i.findtext("pubDate"))
        if when < start:
            continue
        outlet = i.findtext("source") or "?"
        title = re.sub(r"\s+-\s+" + re.escape(outlet) + r"$", "", i.findtext("title") or "")
        items.append({"title": title, "outlet": outlet, "time": when})
    return items


def hacker_news(query, start):
    q = urllib.parse.urlencode({"query": query, "tags": "story", "hitsPerPage": 30,
                                "numericFilters": f"created_at_i>{int(start.timestamp())}"})
    hits = json.loads(get("https://hn.algolia.com/api/v1/search?" + q))["hits"]
    return sorted(hits, key=lambda h: -((h.get("points") or 0) + (h.get("num_comments") or 0)))


def cmd_news(a):
    start = since(a.since)
    jobs, failed = [], []
    for spec in a.queries:
        region, _, query = spec.partition(":")
        region = region.upper()
        if region not in EDITIONS or not query.strip():
            failed.append(spec)
            print(f"SKIPPED {spec!r}: write REGION:query. Regions: {' '.join(sorted(EDITIONS))}")
            continue
        jobs.append((region, query.strip()))
    english = next((q for r, q in jobs if EDITIONS[r][1] == "en"), None)
    print(f"# {stamp(start)} to {stamp(NOW)} {NOW.tzname()}. Times are when the article was "
          "published, not when the thing happened.")
    with cf.ThreadPoolExecutor(3) as ex:
        futures = [(r, q, ex.submit(google_news, r, q, start)) for r, q in jobs]
        hn = ex.submit(hacker_news, english, start) if english else None
        for region, query, f in futures:
            print(f"\n## {region} | {query}")
            try:
                items = f.result()
            except Exception as e:
                print(f"FAILED: {e}")
                failed.append(f"{region}:{query}")
                continue
            groups = cluster(items)
            for c in groups[:a.limit]:
                more = f" +{len(c['outlets']) - 1} outlets" if len(c["outlets"]) > 1 else ""
                print(f"{stamp(c['time'])} | {c['outlet']}{more} | {c['title']}")
            if not groups:
                print("nothing in this window")
            elif len(groups) > a.limit:
                print(f"({len(groups) - a.limit} more stories; raise --limit to see them)")
            if len(items) >= 95:
                print("(the feed stops at 100 articles: narrow the query or the window)")
        if hn:
            print(f"\n## Hacker News | {english}")
            try:
                hits = hn.result()
                for h in hits[:10]:
                    when = dt.datetime.fromtimestamp(h["created_at_i"]).astimezone()
                    print(f"{stamp(when)} | {h.get('points') or 0} points, {h.get('num_comments') or 0} "
                          f"comments | {h['title']} | https://news.ycombinator.com/item?id={h['objectID']}")
                if not hits:
                    print("nothing in this window")
            except Exception as e:
                print(f"FAILED: {e}")
    if failed:
        print("\nNOT READ, so still a gap: " + ", ".join(failed))


def cmd_when(a):
    for spec in a.queries:
        try:
            timeline(spec, a.days)
        except Exception as e:
            print(f"FAILED: {e}\nNOT READ, so still a gap: {spec}")


def timeline(spec, span):
    region, _, query = spec.partition(":")
    region = region.upper()
    if region not in EDITIONS or not query.strip():
        print(f"SKIPPED {spec!r}: write REGION:query. Regions: {' '.join(sorted(EDITIONS))}")
        return
    items = google_news(region, query.strip(), NOW - dt.timedelta(days=span))
    days = {}
    for it in sorted(items, key=lambda i: i["time"]):
        days.setdefault(it["time"].astimezone().date(), []).append(it)
    print(f"# {region} | {query.strip()} | last {span} days, oldest first. "
          "A story usually broke on the day its coverage jumps.")
    words = grams(query)
    floor = 2 if len(days) > 8 else 1
    for day, its in days.items():
        if len(its) >= floor:
            its.sort(key=lambda i: -len(words & grams(i["title"])))
            print(f"{day} | {len(its)} articles | "
                  + " / ".join(f"{i['outlet']}: {i['title']}" for i in its[:2]))
    if floor > 1:
        print("(days with a single article are left out)")
    if not days:
        print("nothing found: try other words, or the edition where it happened")


# ---------- releases ----------

def releases(repo, start):
    atom = "{http://www.w3.org/2005/Atom}"
    out = []
    for e in ET.fromstring(get(f"https://github.com/{repo}/releases.atom")).iter(atom + "entry"):
        when = dt.datetime.fromisoformat(e.findtext(atom + "updated").replace("Z", "+00:00"))
        if when >= start:
            link = e.find(atom + "link").get("href")
            out.append(f"{stamp(when)} | {e.findtext(atom + 'title')} | {link}")
    return out


def new_repos(words, start):
    day = start.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    q = urllib.parse.urlencode({"q": f"{words} created:>{day}", "sort": "stars", "per_page": 10})
    out = []
    for r in json.loads(get("https://api.github.com/search/repositories?" + q))["items"]:
        if r["stargazers_count"] >= 2:
            when = dt.datetime.fromisoformat(r["created_at"].replace("Z", "+00:00"))
            about = (r["description"] or "")[:140]
            out.append(f"{stamp(when)} | {r['stargazers_count']} stars | {about} | {r['html_url']}")
    return out


def new_models(field, value, start):
    q = urllib.parse.urlencode({field: value, "sort": "createdAt", "direction": -1, "limit": 100})
    rows = []
    for m in json.loads(get("https://huggingface.co/api/models?" + q)):
        when = dt.datetime.fromisoformat(m["createdAt"].replace("Z", "+00:00"))
        if when >= start and (field == "author" or m.get("likes", 0) >= 2):
            rows.append((m.get("likes", 0), when, m))
    return [f"{stamp(when)} | {likes} likes | {m.get('pipeline_tag') or '?'} | https://huggingface.co/{m['id']}"
            for likes, when, m in sorted(rows, key=lambda r: -r[0])[:10]]


def cmd_made(a):
    start = since(a.since)
    jobs, failed = [], []
    for t in a.targets:
        kind, _, value = t.partition(":")
        if kind == "new" and value.strip():
            jobs += [(f"new on GitHub | {value}", new_repos, (value, start)),
                     (f"new on Hugging Face | {value}", new_models, ("search", value, start))]
        elif kind == "org" and value.strip():
            jobs.append((f"Hugging Face | {value}", new_models, ("author", value, start)))
        elif re.fullmatch(r"[\w.-]+/[\w.-]+", t):
            jobs.append((f"releases | {t}", releases, (t, start)))
        else:
            failed.append(t)
            print(f"SKIPPED {t!r}: write owner/repo, org:NAME, or new:'words'")
    print(f"# {stamp(start)} to {stamp(NOW)} {NOW.tzname()}. Releases carry their publishing time; "
          "a model page may have been created before it was opened to the public.")
    with cf.ThreadPoolExecutor(3) as ex:
        for name, f in [(n, ex.submit(fn, *args)) for n, fn, args in jobs]:
            print(f"\n## {name}")
            try:
                print("\n".join(f.result()) or "nothing in this window")
            except Exception as e:
                print(f"FAILED: {e}")
                failed.append(name)
    if failed:
        print("\nNOT READ, so still a gap: " + ", ".join(failed))


# ---------- reddit ----------

# Post IDs are one base-36 counter for all of Reddit. Measured on 1,419 dated posts,
# 2026-08 to 2026-12: 1.33 to 1.52 million a day, about 1.40 most of the time.
ANCHOR = (int("1yfnifl", 36), dt.datetime(2026, 12, 8, 3, 55, tzinfo=dt.timezone.utc))
SLOWEST, USUAL, FASTEST = 1.25e6, 1.40e6, 1.60e6


def cmd_age(a):
    ids = {}
    for x in a.posts:
        m = re.search(r"comments/([a-z0-9]+)", x) or re.fullmatch(r"(?:t3_)?([a-z0-9]{5,9})", x)
        if m:
            ids[m.group(1)] = int(m.group(1), 36)
        else:
            print(f"{x}: not a post ID or link")
    # One mistyped ID in the future would drag every other date with it.
    ceiling = ANCHOR[0] + ((NOW - ANCHOR[1]).total_seconds() / 86400 + 1) * FASTEST
    for k in [k for k, n in ids.items() if n > ceiling]:
        print(f"{k}: no post has this ID yet, left out")
        del ids[k]
    if not ids:
        sys.exit(1)
    # Take the newest post passed in as just written, unless even the slowest rate since the
    # anchor says it must be older than that.
    top = max(ids.values())
    behind = top - ANCHOR[0]
    latest = ANCHOR[1] + dt.timedelta(days=behind / (SLOWEST if behind > 0 else USUAL))
    top_age = max(0.0, (NOW - latest).total_seconds() / 86400)
    print("Hours are counted back from the newest post given, so pass whole feeds. "
          "Good for telling today from last week, not for dating an event.")
    if top_age > 1:
        print("(nothing recent in this list: dates are rough, by up to a tenth of the age)")
    for k, n in sorted(ids.items(), key=lambda kv: -kv[1]):
        days = top_age + (top - n) / USUAL
        ago = f"{days * 24:.0f}h" if days < 2 else f"{days:.0f}d"
        print(f"{k} | about {ago} ago | {NOW - dt.timedelta(days=days):%Y-%m-%d}")


# ---------- ledger ----------

def ledger(data):
    """One ledger per reader. In a deep-thinking vault it sits in the vault, so git carries it."""
    if data:
        return data / "told.jsonl"
    here = pathlib.Path.cwd()
    for d in (here, *here.parents):
        if (d / "vault.fts5.db").exists() or (d / "verdicts.md").exists():
            return d / "_pulse" / "told.jsonl"
    return pathlib.Path.home() / ".local/share/pulse/told.jsonl"


def key(topic):
    return re.sub(r"\W+", "", unicodedata.normalize("NFKC", topic).lower())


def cmd_told(a):
    path = ledger(a.data)
    rows = []
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
                r["when"] = dt.datetime.fromisoformat(r["at"])
                rows.append(r)
            except (ValueError, KeyError):
                pass
    if not rows:
        print(f"no briefing yet ({path})")
        return
    rows.sort(key=lambda r: r["when"])
    last = {}
    for r in rows:
        if not r.get("held"):
            last[r["topic"]] = r["when"]
    mine = next((t for t in last if key(t) == key(a.topic)), None)
    print("last briefings:")
    for t, when in sorted(last.items(), key=lambda kv: kv[1], reverse=True):
        print(f"  {when.astimezone():%Y-%m-%d %H:%M} | {t}{'  <- this topic' if t == mine else ''}")
    told = {r["story"].split("|")[1].strip() for r in rows if not r.get("held") and "|" in r["story"]}
    held = [r for r in rows if r.get("held") and NOW - r["when"] <= dt.timedelta(days=14)
            and r["story"].split("|")[1:2] and r["story"].split("|")[1].strip() not in told]
    if held:
        print("found earlier but NOT told (held on | topic | story | why):")
        for r in held:
            print(f"  {r['when'].astimezone():%m-%d %H:%M} | {r['topic']} | {r['story']}")
    print("already told, any topic (told on | topic | story):")
    for r in rows:
        if r.get("held"):
            continue
        if NOW - r["when"] <= dt.timedelta(days=30 if r["topic"] == mine else 14):
            print(f"  {r['when'].astimezone():%m-%d %H:%M} | {r['topic']} | {r['story']}")


def cmd_keep(a):
    stories = [s.strip() for s in sys.stdin.read().splitlines() if s.strip()]
    path = ledger(a.data)
    path.parent.mkdir(parents=True, exist_ok=True)
    at = NOW.isoformat(timespec="minutes")
    with path.open("a", encoding="utf-8") as out:
        for s in stories or ([] if a.held else ["(quiet: nothing new)"]):
            row = {"at": at, "topic": a.topic, "story": s}
            if a.held:
                row["held"] = True
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"{'held' if a.held else 'kept'} {len(stories)} stories under {a.topic!r} in {path}")


def main():
    for s in (sys.stdin, sys.stdout):
        s.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--data", type=lambda s: pathlib.Path(s).expanduser(),
                   help="ledger folder, instead of the vault or ~/.local/share/pulse")
    sub = p.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("told"); t.add_argument("topic", nargs="?", default="")
    k = sub.add_parser("keep"); k.add_argument("topic"); k.add_argument("--held", action="store_true")
    n = sub.add_parser("news"); n.add_argument("--since", default="24h")
    n.add_argument("--limit", type=int, default=30); n.add_argument("queries", nargs="+")
    w = sub.add_parser("when"); w.add_argument("queries", nargs="+"); w.add_argument("--days", type=int, default=45)
    m = sub.add_parser("made"); m.add_argument("--since", default="7d"); m.add_argument("targets", nargs="+")
    g = sub.add_parser("age"); g.add_argument("posts", nargs="+")
    a = p.parse_args()
    {"told": cmd_told, "keep": cmd_keep, "news": cmd_news, "when": cmd_when, "made": cmd_made, "age": cmd_age}[a.cmd](a)


if __name__ == "__main__":
    main()
