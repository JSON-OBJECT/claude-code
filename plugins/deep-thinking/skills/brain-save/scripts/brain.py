#!/usr/bin/env python3
"""brain — one owner's second brain in a repository: what they say lands by itself and comes back when touched.

HOME is the repository root. Everything lives in HOME/brain/ and HOME/desk.md, as plain text.

  brain.py hook    <home> < hook-input.json      UserPromptSubmit: recall, then write the utterance to the log
  brain.py land    <home> < stop-hook-input.json Stop: the turn becomes a record, the answer is kept beside it
  brain.py open    <home>                        SessionStart: marker, sync, desk, names, where the last session stopped
  brain.py autosave <home>                       Stop: commit brain/ and desk.md, rebase on the remote branch, push to it
  brain.py auto    SessionStart|UserPromptSubmit|Stop < hook-input   plugin hooks: act only where brain/ exists
  brain.py title   <home> "<owner's words>" [--kind decision|fact|insight|todo] [--status settled|tentative] [--reach NAME] [--name "<bare name>"]
                                                 a point of this turn, verbatim (fillers may be left out): written as a record at
                                                 once, and the line it kept is printed. --reach files it under one of the owner's
                                                 names its words do not carry; --name sets a name just coined
  brain.py pass    <home>                        this turn only asks what was said before: it stays in the log, no record
  brain.py recall  <home> "<utterance>"          earlier records an utterance touches, a fixed number per tier
  brain.py find    <home> [--theme N] [--kind K] [--status S] ["<words>" ...]
  brain.py show    <home> <no> [<no> ...]
  brain.py sheet   <home> <name>                 one page of a theme: every record that reaches it, under the owner's own boxes
  brain.py record  <home> "<owner's words from an earlier turn>" [--reach NAME ...] [--kind K] [--status S]
                                                 an earlier utterance becomes a record, or gains a name — the owner never repeats
  brain.py keep    <home> --to <no> [--status settled|tentative|noted] [--kind K] [--title T] [--reach NAME ...] [--unreach NAME ...]
                   [--reject "<owner's words in the record>" --why "<owner's words>"]
  brain.py name    <home> <name> [<variant> [stt|renamed|name|box|drop]]   a theme's name, or one more spelling of it; drop takes a spelling off;
                                                 box is a heading of the owner's inside a theme: given with --reach, never caught from words
  brain.py lexicon <home>                        the owner's names, how many records each has
  brain.py desk    <home> show | rule "<owner's words>" | task "<owner's words>" [--on YYYY-MM-DD] | done <n>
                                                 a task with a day is raised when a session opens on or after that day
  brain.py forget  <home> [<session>]            take the last turn out of the working files (git history keeps it)
  brain.py index   <home>                        rebuild brain/brain.fts5.db
  brain.py check   <home>                        exit 1 on a malformed record
  brain.py setup   <home> --owner NAME [--language CODE]   make a repository a brain; safe to run again

LOG     brain/log/<date>.md       "- (HH:MM:SS) [s:<session> t:<turn>] 「utterance」"  — every utterance, word for word
ANSWERS brain/answers/<date>.md   "## (HH:MM:SS) s:<session> t:<turn>" then the answer as a quote block
RECORD  brain/<theme>/<YYYY-MM>.md
        ## <no> · <title in the owner's words>
        - **Said (<date> <time> · s:<session> · t:<turn>)**: 「utterance」
        - **Kind**: decision | fact | insight | todo        (absent when the session named none)
        - **Status**: settled | tentative | noted
        - **Reaches**: name, name
        - **Follows**: 12, 9
        - **Taken (assistant's · s:<session> t:<turn>)**:   an answer the owner accepted, in full, as a quote block
        - **Asked (assistant's)**: the answer's last open question
        - **Rejected (<stamp>)**: 「what the owner took back」 — 「why, in their words」
NAMES   brain/names.tsv           name <TAB> spelling <TAB> name | stt | renamed | box
LOCALE  brain/locale.json         the owner's signal words; English defaults below. Written once at setup.
TIERS   owner's words > taken answer > unreacted answer. A tier sets how many places a line may fill in a recall
        (locale "slots", default 4 / 2 / 1). It is never a score weight.
"""
import datetime, json, math, os, pathlib, re, shutil, sqlite3, subprocess, sys, unicodedata

KINDS = ("decision", "fact", "insight", "todo")
STATUSES = ("settled", "tentative", "noted")
RESERVED = ("log", "answers", "canon")
DEFAULT_LOCALE = {
    "language": "en", "min_chars": 20, "title_chars": 40, "chat_max_chars": 60, "adopt_max_words": 2,
    "settled_signals": ["we will", "i've decided", "decided", "definitely", "for sure"],
    "tentative_signals": ["maybe", "i think", "probably", "not sure", "for now"],
    "adopt_phrases": ["yes", "right", "exactly", "agreed", "good", "okay", "let's go with that", "that's it"],
    "reserve_words": ["but", "however", "though", "except"],
    "memory_phrases": ["what did i say", "where were we", "did i say", "remind me what"],
    "chat_phrases": ["got to go", "see you", "talk later", "good night", "thanks", "hello"],
    "off_record_phrases": ["off the record", "don't keep this", "do not keep this", "don't record this"],
    "forget_phrases": ["delete that", "scratch that", "forget that last"],
    "naming_regex": ["(?:call (?:it|this|that) |name (?:it|this|that) )([\\w-]+(?: [\\w-]+){0,3}?)(?= from now| from here| going forward| for short|[,.!?]|$)"],
    "naming_drop": ["the", "a", "an", "my", "our"],
    "no_rule_phrases": ["agree with me", "don't disagree", "never disagree", "always agree"],
    "title_drop_leading": ["uh", "um", "so", "well", "okay"], "tail_drop": [],
    "request_tail": ["explain", "tell me", "show me", "break it down"], "request_helpers": ["please"],
    "reaction_phrases": ["interesting", "makes sense", "that's hard"],
    "particles": "", "suffixes": [], "fillers": ["uh", "um", "er", "hmm"],
    "stopwords": ["the", "a", "an", "and", "or", "but", "of", "to", "in", "on", "at", "is", "are", "was", "it", "this", "that",
                  "he", "she", "they", "we", "you", "i", "me", "my", "as", "if", "not", "be", "so", "for", "with", "what", "about"],
    "question_endings": ["?"],
    "deictic_words": ["that one", "that thing", "as i said", "like i said", "earlier", "the same thing", "go on"],
    "short_chars": 8, "points_max": 6, "thoughts_file": "thoughts", "slots": [4, 2, 1], "unnamed_ask": 8, "unnamed_ask_days": 14, "rules_max": 12,
}
L = dict(DEFAULT_LOCALE)
SAID = re.compile(r"^- \*\*Said \((\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) · s:(\w+) · t:(\d+)\)\*\*: 「(.*)」$")
LOGLINE = re.compile(r"^- \((\d{2}:\d{2}:\d{2})\) \[s:(\w+) t:(\d+)\] 「(.*)」$")
ANSHEAD = re.compile(r"^## \((\d{2}:\d{2}:\d{2})\) s:(\w+) t:(\d+)$")
HEAD = re.compile(r"^## (\d+) · (.*)$")
TAKEN = re.compile(r"^- \*\*Taken \(assistant's · s:(\w+) t:(\d+)\)\*\*:$")


def squeeze(s):
    return re.sub(r"\s+", "", unicodedata.normalize("NFC", s)).lower()


def unfilled(s):
    """squeeze() without the owner's dictation fillers: "we uh will" matches "we will"."""
    f = {x.lower() for x in L["fillers"]}
    return squeeze(" ".join(w for w in unicodedata.normalize("NFC", s).split() if w.lower().strip(",.") not in f))


def within(stretch, text):
    """A stretch is the owner's own words when the text holds it letter for letter, fillers aside."""
    a = squeeze(stretch); b = unfilled(stretch)
    return bool(a) and (a in squeeze(text) or bool(b) and b in unfilled(text))


def when(stamp, sid=None, sids=()):
    """How to refer to a moment: this conversation, today, or its date."""
    if sid and sid in sids: return "earlier in this conversation"
    if len(stamp) < 16: return stamp
    today = datetime.date.fromisoformat(now()[:10])
    if stamp[:10] == today.isoformat(): return "today " + stamp[11:16]
    return ("yesterday " + stamp[11:16]) if stamp[:10] == (today - datetime.timedelta(days=1)).isoformat() else stamp


def now():
    return os.environ.get("BRAIN_NOW") or datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def opt(rest, name, default=None):
    return rest[rest.index(name) + 1] if name in rest and rest.index(name) + 1 < len(rest) else default


def multi(rest, name):
    return [rest[i + 1] for i, x in enumerate(rest[:-1]) if x == name]


def load_locale(home):
    f = home / "brain" / "locale.json"
    if f.exists():
        try: L.update({k: v for k, v in json.loads(f.read_text(encoding="utf-8")).items() if k in DEFAULT_LOCALE})
        except Exception: pass


def state(home):
    f = home / "brain" / "log" / ".state"
    try: return json.loads(f.read_text(encoding="utf-8"))
    except Exception: return {}


def save_state(home, st):
    d = home / "brain" / "log"; d.mkdir(parents=True, exist_ok=True)
    (d / ".state").write_text(json.dumps(st, ensure_ascii=False), encoding="utf-8")


def sid_of(inp):
    return (re.sub(r"\W", "", str(inp.get("session_id") or "local"))[:8]) or "local"


# ---------------------------------------------------------------- files

def log_lines(home):
    """[(date, time, session, turn, text)] oldest first."""
    out = []; d = home / "brain" / "log"
    for f in (sorted(d.glob("*.md")) if d.is_dir() else []):
        for l in f.read_text(encoding="utf-8").splitlines():
            m = LOGLINE.match(l)
            if m: out.append((f.stem, m[1], m[2], int(m[3]), m[4]))
    return out


def answers(home):
    """{(session, turn): (stamp, text)}"""
    out = {}; d = home / "brain" / "answers"
    for f in (sorted(d.glob("*.md")) if d.is_dir() else []):
        key = None; buf = []
        for l in f.read_text(encoding="utf-8").splitlines() + ["## (00:00:00) s:end t:0"]:
            m = ANSHEAD.match(l)
            if m:
                if key: out[key[1:]] = (f"{f.stem} {key[0]}", "\n".join(buf).strip())
                key, buf = (m[1], m[2], int(m[3])), []
            elif key is not None: buf.append(l[2:] if l.startswith("> ") else "" if l == ">" else l)
    out.pop(("end", 0), None)
    return out


def record_files(home):
    b = home / "brain"
    return sorted(p for p in b.glob("*/*.md") if p.parent.name not in RESERVED) if b.is_dir() else []


def parse(path):
    recs = []; cur = None
    for l in path.read_text(encoding="utf-8").splitlines():
        m = HEAD.match(l)
        if m:
            cur = {"no": int(m[1]), "head": m[2], "file": path, "lines": [], "said": [], "kind": "", "status": "noted",
                   "reach": [], "follows": [], "taken": [], "asked": "", "rejected": []}
            recs.append(cur); continue
        if cur is None: continue
        cur["lines"].append(l)
        s = SAID.match(l); t = TAKEN.match(l)
        if s: cur["said"].append((s[1], s[2], int(s[3]), s[4]))
        elif t: cur["taken"].append([(t[1], int(t[2])), []])
        elif l.startswith("  > ") or l == "  >":
            if cur["taken"]: cur["taken"][-1][1].append(l[4:])
        elif l.startswith("- **Kind**: "): cur["kind"] = l[12:].strip()
        elif l.startswith("- **Status**: "): cur["status"] = l[14:].strip()
        elif l.startswith("- **Reaches**: "): cur["reach"] = [x.strip() for x in l[15:].split(",") if x.strip()]
        elif l.startswith("- **Follows**: "): cur["follows"] = [int(x) for x in re.findall(r"\d+", l[15:])]
        elif l.startswith("- **Asked (assistant's)**: "): cur["asked"] = l[27:].strip()
        elif l.startswith("- **Rejected ("): cur["rejected"].append(l)
    return recs


def records(home):
    return [r for f in record_files(home) for r in parse(f)]


def render(r):
    out = [f"## {r['no']} · {r['head']}"]
    for stamp, sid, turn, text in r["said"]: out.append(f"- **Said ({stamp} · s:{sid} · t:{turn})**: 「{text}」")
    if r["kind"]: out.append(f"- **Kind**: {r['kind']}")
    out.append(f"- **Status**: {r['status']}")
    if r["reach"]: out.append("- **Reaches**: " + ", ".join(r["reach"]))
    if r["follows"]: out.append("- **Follows**: " + ", ".join(str(x) for x in r["follows"]))
    for (sid, turn), lines in r["taken"]:
        out.append(f"- **Taken (assistant's · s:{sid} t:{turn})**:")
        out += [("  > " + x) if x else "  >" for x in lines]
    if r["asked"]: out.append(f"- **Asked (assistant's)**: {r['asked']}")
    out += r["rejected"]
    return "\n".join(out) + "\n"


def write_file(path, recs):
    if not recs:
        path.unlink(missing_ok=True); return
    name = path.parent.name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"# {name} — {path.stem}\n\n" + "\n".join(render(r) for r in sorted(recs, key=lambda x: x["no"])), encoding="utf-8")


def put(home, rec):
    """Write one record back into its file (new or changed)."""
    f = rec["file"]; recs = [r for r in (parse(f) if f.exists() else []) if r["no"] != rec["no"]] + [rec]
    write_file(f, recs)


def home_of(home, reach):
    """The folder a record lives in: its first name that is a theme, never a box."""
    box = {r[0] for r in names_of(home) if r[2] == "box"}
    return home / "brain" / theme_dir(next((n for n in reach if n not in box), L["thoughts_file"]))


def theme_dir(name):
    s = re.sub(r"[\\/:*?\"<>|\x00-\x1f]", "", unicodedata.normalize("NFC", name)).strip().replace(" ", "-") or L["thoughts_file"]
    return s + "_" if s in RESERVED else s


# ---------------------------------------------------------------- names

def names_of(home):
    f = home / "brain" / "names.tsv"; out = []
    for l in (f.read_text(encoding="utf-8").splitlines() if f.exists() else []):
        x = [c.strip() for c in l.split("\t")]
        if len(x) >= 2 and x[0] and x[1] and not l.startswith("#"): out.append((x[0], x[1], x[2] if len(x) > 2 else "stt"))
    return out


def name_hits(home, text):
    """{name: (times said, where first)} for the names an utterance carries; spaces ignored, longest spelling matched first,
    a dictation spelling counts as its name, a box is never caught from words."""
    rows = [r for r in names_of(home) if r[2] != "box"]; flat = squeeze(text); out = {}
    spell = [(r[0], r[0]) for r in rows] + [(r[1], r[0]) for r in rows]
    for sp, nm in sorted(set(spell), key=lambda x: -len(squeeze(x[0]))):
        k = squeeze(sp); at = flat.find(k) if k else -1
        if at >= 0:
            n, first = out.get(nm, (0, at)); out[nm] = (n + flat.count(k), min(first, at)); flat = flat.replace(k, "\0" * len(k))
    return out


def names_in(home, text):
    """(names, lineage): the names an utterance carries, the one said most first; lineage adds the names each was renamed from or to."""
    hits = name_hits(home, text); rows = names_of(home)
    found = sorted(hits, key=lambda nm: (-hits[nm][0], hits[nm][1]))
    line = set(found)
    for _ in range(3):
        line |= {r[1] for r in rows if r[2] == "renamed" and r[0] in line} | {r[0] for r in rows if r[2] == "renamed" and r[1] in line}
    return found, sorted(line - set(found))


def add_name(home, name, variant=None, kind="name"):
    f = home / "brain" / "names.tsv"; f.parent.mkdir(parents=True, exist_ok=True)
    variant = variant or name
    if any(r[0] == name and squeeze(r[1]) == squeeze(variant) for r in names_of(home)):
        if kind != "box" or any(r[0] == name and r[2] == "box" for r in names_of(home)): return False
        rows = [l for l in f.read_text(encoding="utf-8").splitlines() if l.startswith("#") or [c.strip() for c in l.split("\t")][:1] != [name]]   # a name becomes a box
        f.write_text("\n".join(rows + [f"{name}\t{name}\tbox"]) + "\n", encoding="utf-8"); return True
    if not f.exists(): f.write_text("# name\tspelling\tkind (name | stt | renamed)\n", encoding="utf-8")
    with open(f, "a", encoding="utf-8") as h: h.write(f"{name}\t{variant}\t{kind}\n")
    return True


def gather(home, name):
    """A name given after the fact: records still under no name whose words carry it move under it."""
    moved = 0
    for r in records(home):
        if r["reach"] or name not in names_in(home, r["head"] + " " + " ".join(x[3] for x in r["said"]))[0]: continue
        old = r["file"]; write_file(old, [x for x in parse(old) if x["no"] != r["no"]])
        r["reach"] = [name]; r["file"] = home / "brain" / theme_dir(name) / old.name; put(home, r); moved += 1
    return moved


# ---------------------------------------------------------------- index and recall

def signature(home):
    b = home / "brain"; fs = record_files(home) + sorted((b / "log").glob("*.md")) + sorted((b / "answers").glob("*.md")) + [b / "names.tsv"]
    return "|".join(f"{p.name}:{p.stat().st_mtime_ns}:{p.stat().st_size}" for p in fs if p.exists())


def build_index(home):
    db = home / "brain" / "brain.fts5.db"; db.parent.mkdir(parents=True, exist_ok=True)
    for x in (db, db.with_name(db.name + "-journal")): x.unlink(missing_ok=True)
    c = sqlite3.connect(db)
    c.execute("create virtual table rows using fts5(tier unindexed, ref unindexed, stamp unindexed, heading, reaches, said, flat, tokenize='trigram')")
    c.execute("create table meta(k text primary key, v text)")
    recs = records(home); kept = set(); taken = set()
    for r in recs:
        text = " ".join(t for _, _, _, t in r["said"]); keys = " ".join(x for x in (r["kind"], r["status"]) if x)
        for st, sid, turn, _ in r["said"]: kept.add((sid, turn))
        c.execute("insert into rows values('record',?,?,?,?,?,?)", (str(r["no"]), r["said"][0][0] if r["said"] else "", r["head"] + " " + keys,
                  ", ".join(r["reach"]), text, squeeze(r["head"] + text)))
        for key, lines in r["taken"]:
            taken.add(tuple(key)); body = " ".join(lines)
            c.execute("insert into rows values('taken',?,?,?,?,?,?)", (str(r["no"]), f"s:{key[0]} t:{key[1]}", "", ", ".join(r["reach"]), body[:4000], squeeze(body[:4000])))
    for day, hm, sid, turn, text in log_lines(home):
        if (sid, turn) in kept: continue
        c.execute("insert into rows values('said',?,?,?,?,?,?)", (f"{day} {hm}", f"{day} {hm}", "", "", text, squeeze(text)))
    for (sid, turn), (stamp, body) in answers(home).items():
        if (sid, turn) in taken or not body: continue
        c.execute("insert into rows values('answer',?,?,?,?,?,?)", (f"s:{sid} t:{turn}", stamp, "", "", body[:4000], squeeze(body[:4000])))
    c.execute("insert into meta values('sig', ?)", (signature(home),))
    c.commit(); c.close()
    return len(recs)


def index(home):
    db = home / "brain" / "brain.fts5.db"
    if db.exists():
        try:
            c = sqlite3.connect(db); sig = c.execute("select v from meta where k='sig'").fetchone(); c.close()
            if sig and sig[0] == signature(home): return db
        except Exception: pass
    build_index(home)
    return db


def terms_of(text):
    out = []; part, suf, stop = L["particles"], tuple(L["suffixes"]), {x.lower() for x in L["stopwords"]}
    for w in re.findall(r"\w+", unicodedata.normalize("NFC", text)):
        for v in {w, w.rstrip(part) if part else w} | {w[:-len(x)] for x in suf if len(w) > len(x) + 1 and w.endswith(x)}:
            if len(v) >= 2 and v not in out and v.lower() not in stop: out.append(v)
    return out


def recall(home, text):
    """{tier: [(ref, stamp, heading, snippet, hits, strong)]}, at most slots[tier] each: owner's words, taken answers, unreacted answers."""
    c = sqlite3.connect(index(home)); n = c.execute("select count(*) from rows").fetchone()[0] or 1
    found, lineage = names_in(home, text); expanded = set(found + lineage)
    terms = terms_of(text + " " + " ".join(found + lineage))
    def scan(cutoff):
        score, why, strong = {}, {}, set()
        for t in terms:
            if len(t) >= 3:
                q = '"' + t.replace('"', '""') + '"'
                hits = c.execute("select rowid, -bm25(rows, 0, 0, 0, 6.0, 5.0, 2.0, 1.0) from rows where rows match ?", (q,)).fetchall()
            else:
                hits = [(r, 1.0) for (r,) in c.execute("select rowid from rows where instr(heading||' '||reaches||' '||said, ?) > 0", (t,))]
            named = {r for (r,) in c.execute("select rowid from rows where instr(', '||reaches||',', ?) > 0", (", " + t + ",",))} if t in expanded else set()
            for r in named:
                score[r] = score.get(r, 0) + 8; why.setdefault(r, []).append(t); strong.add(r)
            hits = [(r, b) for r, b in hits if r not in named]
            if not hits or (cutoff and len(hits) > max(3, n * 0.5)): continue
            idf = math.log(1 + n / len(hits))
            for r, b in hits:
                score[r] = score.get(r, 0) + idf * (1 + min(b, 3)); why.setdefault(r, []).append(t)
                if c.execute("select instr(heading||' '||reaches, ?) from rows where rowid=?", (t, r)).fetchone()[0]: strong.add(r)
        return score, why, strong
    score, why, strong = scan(True)
    if not score: score, why, strong = scan(False)        # every word is everywhere: a vault about one thing still answers
    def stems(ws):
        out = []
        for w in sorted(ws, key=len):
            if not any(w.startswith(o) for o in out): out.append(w)
        return out
    ok = {r: s for r, s in score.items() if r in strong or len(stems(why[r])) >= 2}
    slots = dict(zip(("owner", "taken", "answer"), list(L["slots"]) + [4, 2, 1][len(L["slots"]):]))
    out = {"owner": [], "taken": [], "answer": [], "also": {}}; seen = {}; me = squeeze(text)
    for r, _ in sorted(ok.items(), key=lambda x: -x[1]):
        tier, ref, stamp, head, said = c.execute("select tier, ref, stamp, heading, said from rows where rowid=?", (r,)).fetchone()
        t = "owner" if tier in ("record", "said") else tier
        k = squeeze(said)
        if tier == "record" and k in seen: out["also"].setdefault(seen[k], []).append(ref); continue   # another point of an utterance already shown
        if len(out[t]) >= slots[t]: continue
        if k == me or k in seen: continue
        seen[k] = ref if tier == "record" else ""
        at = min([said.find(w) for w in why[r] if said.find(w) >= 0] or [0])
        snip = ("…" if at > 50 else "") + said[max(0, at - 50):at + 110].replace("\n", " ") + ("…" if len(said) > at + 110 else "")
        out[t].append((tier, ref, stamp, head, snip, why[r], r in strong))
    c.close()
    return out


def print_recall(home, text, sid=None):
    got = recall(home, text); also = got.pop("also"); recs = {str(r["no"]): r for r in records(home)} if got["owner"] or got["taken"] else {}
    if got["owner"]:
        print("Earlier words of the owner that this utterance touches (their own, with when they said them):")
        for tier, ref, stamp, head, snip, why, _ in got["owner"]:
            if tier == "record":
                r = recs.get(ref); at = when(stamp, sid, [x[1] for x in r["said"]] if r else ())
                tag = " · ".join(x for x in (at, r["status"] if r else "", r["kind"] if r else "") if x)
                print(f"- record {ref} ({tag}) 「{r['head'] if r else head}」 — {snip}  [hit: {', '.join(why)}]")
                for n in also.get(ref, []):
                    o = recs.get(n)
                    if o: print(f"  another point of the same utterance: record {n} ({' · '.join(x for x in (o['status'], o['kind']) if x)}) 「{o['head']}」")
            else: print(f"- said {when(stamp)}, not a record — {snip}  [hit: {', '.join(why)}]")
    if got["taken"]:
        print("Answers the owner took up (the assistant's words, accepted by the owner):")
        for _, ref, stamp, _, snip, why, _ in got["taken"]: print(f"- taken answer on record {ref} ({stamp}) — {snip}  [hit: {', '.join(why)}]")
    if got["answer"]:
        print("What the assistant said then (an account of that turn, never evidence about the subject):")
        for _, ref, stamp, _, snip, why, _ in got["answer"]: print(f"- unreacted answer ({when(stamp, sid, [ref.split()[0][2:]])} · {ref}) — {snip}  [hit: {', '.join(why)}]")
    if any(got.values()): print("(Numbers and statuses above are for commands. To the owner: their own words, and a date only for another day — "
                                "what was said in this conversation or today is \"a moment ago\" or \"earlier\", never a date. A tentative line is still open: do not build on it as settled.)")
    if not any(got.values()) and len(squeeze(text)) >= int(L["min_chars"]):
        print("brain: no earlier record touches these words. If the owner asks what they said before, say none was found; do not guess.")
    got["also"] = also
    return got


# ---------------------------------------------------------------- titles and signals

def strip_plea(x, tails):
    helpers = "|".join(re.escape(h) for h in L["request_helpers"]) or "(?!)"
    for w in sorted(tails, key=len, reverse=True):
        m = re.search(r"\s*\S*" + re.escape(w) + r"\S*(?:\s+(?:" + helpers + r"))?[?.!\s]*$", x)
        if m: return x[:m.start()].rstrip(" ,")
    return x


def title_of(text):
    """A record's title from the owner's words: a sentence said twice, else the last claim, else the first question,
    else a request without its request tail. A long unpunctuated run gives its tail."""
    n = int(L["title_chars"]); t = text.strip()
    drop = [re.escape(w) for w in L["title_drop_leading"]]
    def clean(x):
        x = x.strip()
        if drop: x = re.sub(r"^(?:(?:" + "|".join(drop) + r")[\s,.]+)+", "", x + " ").strip() or x
        return x
    sents = [clean(x) for x in re.split(r"(?<=[.?!。？])\s+", t) if x.strip()]
    if len(sents) > 1:
        seen = {}
        for x in sents: seen[squeeze(x)] = seen.get(squeeze(x), 0) + 1
        rep = [x for x in sents if seen[squeeze(x)] > 1]
        req = [squeeze(w) for w in L["request_tail"]]; rea = [squeeze(w) for w in L["reaction_phrases"]]
        ask = lambda x: x.rstrip().endswith(("?", "？"))
        plea = lambda x: any(w in squeeze(x)[-(len(w) + 8):] for w in req)
        feel = lambda x: any(w in squeeze(x) for w in rea) and len(squeeze(x)) <= 20
        stm = [x for x in sents if not ask(x) and not plea(x) and not feel(x)]
        qs = [x for x in sents if ask(x) and not feel(x)]
        pick = rep[0] if rep else stm[-1] if stm else qs[0] if qs else strip_plea(sents[0], L["request_tail"]) or sents[0]
    else:
        pick = sents[0] if sents else t
        cut = strip_plea(pick, L["request_tail"])
        if len(squeeze(cut)) > 8: pick = cut
        if len(pick) > n * 2: return "… " + pick[-n:].split(" ", 1)[-1]
    return pick if len(pick) <= n else pick[:n].rsplit(" ", 1)[0] + " …"


def has(text, phrases):
    flat = squeeze(text)
    return any(squeeze(p) and squeeze(p) in flat for p in phrases)


def adopts(words):
    """The owner takes up the last answer: a word of theirs for yes opens the turn, with no reservation right after it."""
    w = " " + re.sub(r"[.,!?。？]", " ", re.sub(r"\s+", " ", unicodedata.normalize("NFC", words))).strip().lower() + " "
    drop = sorted((x.lower() for x in L["title_drop_leading"]), key=len, reverse=True)
    while True:
        k = next((d for d in drop if w.startswith(" " + d + " ")), None)
        if not k: break
        w = w[len(k) + 1:]
    head = " " + " ".join(w.split()[:int(L["adopt_max_words"]) + 2]) + " "
    for x in sorted(L["adopt_phrases"], key=len, reverse=True):
        m = re.search(r" " + re.escape(x.lower()) + r" ", head)
        if m and len(head[:m.start()].split()) < int(L["adopt_max_words"]):
            near = squeeze(w[m.end() - 1: m.end() + 14])
            return not any(squeeze(t) and near.startswith(squeeze(t)) for t in list(L["reserve_words"]) + list(L["tentative_signals"]))
    return False


def last_question(ans):
    q = [l.strip().lstrip("*- ").strip() for l in ans.strip().splitlines() if not l.lstrip().startswith(">") and l.strip().rstrip("*").endswith(("?", "？"))]
    return re.split(r"(?<=[.!?。？])\s+", re.sub(r"[*_`]", "", q[-1]))[-1][:300] if q and q[-1] else ""


# ---------------------------------------------------------------- hooks

def distance(a, b, cap):
    """Edit distance between two strings, given up once it passes cap."""
    if abs(len(a) - len(b)) > cap: return cap + 1
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        for j, y in enumerate(b, 1): cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y))
        if min(cur) > cap: return cap + 1
        prev = cur
    return prev[-1]


def near_names(home, text):
    """[(heard, name)]: a word of the utterance one or two sounds away from one of the owner's names, and not yet a known
    spelling of it. Compared sound by sound (NFD), so one mistaken vowel or consonant of a syllable counts as one."""
    rows = names_of(home); known = {squeeze(r[1]) for r in rows} | {squeeze(r[0]) for r in rows}; out = []
    words = re.findall(r"\w+", unicodedata.normalize("NFC", text)); part = L["particles"]
    cands = {w for w in words} | {w.rstrip(part) for w in words if part} | {a + b for a, b in zip(words, words[1:])}
    for nm in dict.fromkeys(r[0] for r in rows):
        k = unicodedata.normalize("NFD", squeeze(nm))
        if len(squeeze(nm)) < 2 or len(k) < 4: continue
        cap = 1 if len(k) < 7 else 2
        for w in sorted(cands, key=len, reverse=True):
            f = squeeze(w)
            if f in known or (part and squeeze(w.rstrip(part)) in known) or len(f) < 2 or abs(len(f) - len(squeeze(nm))) > 1: continue
            if distance(unicodedata.normalize("NFD", f), k, cap) <= cap:
                out.append((w, nm)); break
    return out


def rules_of(home):
    f = home / "desk.md"
    if not f.exists(): return []
    body = f.read_text(encoding="utf-8").split("## Rules", 1)[-1].split("\n## ", 1)[0]
    return [m for m in re.findall(r"^- \(.*?\) \u300c(.*)\u300d$", body, flags=re.M)]


def tasks_of(home):
    """[(where, day or "", words)] of the open tasks on the desk."""
    f = home / "desk.md"
    return re.findall(r"^- \[ \] \((.*?)\)(?: \[on (\d{4}-\d{2}-\d{2})\])? \u300c(.*)\u300d$", f.read_text(encoding="utf-8"), flags=re.M) if f.exists() else []


def brief_of(r, sid=None):
    said = " ".join(x[3] for x in r["said"])
    return f"- record {r['no']} ({when(r['said'][0][0], sid, [x[1] for x in r['said']]) if r['said'] else ''} · {r['status']}) \u300c{r['head']}\u300d — {said[:160]}{'…' if len(said) > 160 else ''}"


def coined_in(words):
    out = []
    for rx in L["naming_regex"]:
        try: found = list(re.finditer(rx, words, flags=re.I))
        except re.error: continue
        for m in found:
            w = (m.group(1) if m.groups() else m.group(0)).split()
            while w and w[0].lower() in [x.lower() for x in L["naming_drop"]]: w = w[1:]
            nm = " ".join(w).strip(" ,.?!")
            if 1 < len(nm) <= 30 and nm not in out: out.append(nm)
    return out


def clean_prompt(text):
    text = re.sub(r"\s*\n\s*", " ", unicodedata.normalize("NFC", text or "")).replace("「", "『").replace("」", "』").strip()
    return re.sub(r"^/[\w:.\-]+\s*", "", text)          # "/command words": the command is for the tool, the words are the owner's


def hook(home, raw):
    try: inp = json.loads(raw or "{}")
    except Exception: inp = {}
    text = clean_prompt(inp.get("prompt")); sid = sid_of(inp)
    if not text: return
    st = state(home); s = st.setdefault("sessions", {}).setdefault(sid, {"turn": 0}); s["turn"] += 1; st["now"] = [sid, s["turn"]]
    if has(text, L["forget_phrases"]):
        gone = forget_last(home, sid, st)
        s["off"] = s["turn"]; save_state(home, st)
        print("brain: " + ("the last turn is out of the current files. Tell the owner so in one sentence, and that earlier history still holds it. "
                           "Name no commit, number or file, and do not offer to rewrite history." if gone else "there was no earlier turn of this session to take out."))
        return
    if has(text, L["off_record_phrases"]):
        s["off"] = s["turn"]; save_state(home, st)
        print("brain: this turn is off the record — nothing of it is written, the answer included. Say so in one sentence; do not repeat their words back.")
        return
    st.pop("touched", None); st.pop("pass", None)
    print("brain: answer the person, in the owner's language, not the filing — no record numbers, statuses, files or commands, and nothing about when a turn is written.")
    if len(squeeze(text)) >= int(L["min_chars"]) and not (len(text) <= int(L["chat_max_chars"]) and has(text, L["chat_phrases"])):
        print("brain: before answering, keep what this turn holds — brain.py title <home> \"<a stretch of their words>\" [--kind decision|fact|insight|todo] "
              "[--status settled|tentative]. The stretch is the one sentence that carries the thought, a line short enough to head a note; its reasons and its details need no title of their own. "
              "A second title only for a separate subject or a different firmness — several sentences about one subject are one title. "
              "Add --reach \"<one of their names>\" when the point belongs under a name its own words do not carry. "
              "It is written at once and prints the line it kept: show the owner that line, and report nothing a command did not print. "
              "Or brain.py pass <home> when they only ask what they said before.")
    for nm in coined_in(text):
        print(f"brain: the owner is naming something — the pattern caught \u300c{nm}\u300d. Use that name from this answer on. If an ending is glued to it or "
              f"cut from it, give the bare name before answering: brain.py title <home> \"<their words>\" --name \"<bare name>\"")
    rules = rules_of(home)[-int(L["rules_max"]):]
    if rules: print("The owner's standing rules — follow them in this answer too:\n" + "\n".join(f"- \u300c{x}\u300d" for x in rules) + "\n")
    tasks = tasks_of(home)[-8:]
    if tasks: print("The owner's open tasks — when this turn meets one, do what it asks (the stamp is the turn it came from):\n"
                    + "\n".join(f"- ({w}{' · for ' + d if d else ''}) \u300c{x}\u300d" for w, d, x in tasks) + "\n")
    near = near_names(home, text)
    for heard, nm in near:
        print(f"brain: \u300c{heard}\u300d sounds close to the owner's name \u300c{nm}\u300d. If they meant it, answer as if they said \u300c{nm}\u300d and keep the spelling: "
              f"brain.py name <home> \"{nm}\" \"{heard}\" stt")
    got = print_recall(home, text + " " + " ".join(nm for _, nm in near), sid)
    s["recalled"] = [int(ref) for tier, ref, *_, strong in got["owner"] if tier == "record" and strong]
    if has(text, L["deictic_words"]) or (not got["owner"] and len(squeeze(text)) < int(L["min_chars"]) * 2):
        recs = records(home); shown = {int(ref) for tier, ref, *_ in got["owner"] if tier == "record"} | {int(n) for v in got["also"].values() for n in v}
        on = next((r for r in recs if r["no"] == s.get("last")), None) or (sorted(recs, key=lambda r: r["said"][-1][0] if r["said"] else "")[-1] if recs else None)
        if on and on["no"] not in shown:
            print(("The record this session was on" if s.get("last") else "Where the last session stopped") + " — \"that\" most likely points here:\n" + brief_of(on, sid))
    stamp = now(); day, hm = stamp.split(" ")
    d = home / "brain" / "log"; d.mkdir(parents=True, exist_ok=True)
    with open(d / f"{day}.md", "a", encoding="utf-8") as f: f.write(f"- ({hm}) [s:{sid} t:{s['turn']}] 「{text}」\n")
    save_state(home, st)


def forget_last(home, sid, st=None):
    """Take the last turn of a session out of the log, the answers and the records. Git history is not rewritten."""
    lines = [x for x in log_lines(home) if x[2] == sid]
    if not lines: return False
    day, hm, _, turn, _ = lines[-1]
    f = home / "brain" / "log" / f"{day}.md"
    keep = [l for l in f.read_text(encoding="utf-8").splitlines() if not ((m := LOGLINE.match(l)) and m[2] == sid and int(m[3]) == turn)]
    f.write_text("\n".join(keep) + ("\n" if keep else ""), encoding="utf-8") if keep else f.unlink()
    drop_answer(home, sid, turn)
    for p in record_files(home):
        recs = parse(p); out = []; changed = False
        for r in recs:
            n = len(r["said"]); r["said"] = [x for x in r["said"] if not (x[1] == sid and x[2] == turn)]
            k = len(r["taken"]); r["taken"] = [x for x in r["taken"] if tuple(x[0]) != (sid, turn)]
            changed |= n != len(r["said"]) or k != len(r["taken"])
            if r["said"]: out.append(r)
        if changed: write_file(p, out)
    if st is not None:
        s = st.get("sessions", {}).get(sid, {})
        if s.get("last") and not any(r["no"] == s["last"] for r in records(home)): s.pop("last", None)
    build_index(home)
    return True


def drop_answer(home, sid, turn):
    d = home / "brain" / "answers"
    for f in (sorted(d.glob("*.md")) if d.is_dir() else []):
        out = []; skip = False; hit = False
        for l in f.read_text(encoding="utf-8").splitlines():
            m = ANSHEAD.match(l)
            if m: skip = m[2] == sid and int(m[3]) == turn; hit |= skip
            if not skip: out.append(l)
        if hit: f.write_text("\n".join(out).rstrip() + "\n", encoding="utf-8") if any(x.strip() for x in out) else f.unlink()


def land(home, raw):
    """Stop: this turn's utterance becomes a record (no model), the answer is kept beside it, a yes takes the last answer."""
    try: inp = json.loads(raw or "{}")
    except Exception: inp = {}
    sid = sid_of(inp); st = state(home); s = st.setdefault("sessions", {}).setdefault(sid, {"turn": 0}); turn = s["turn"]
    if not turn or s.get("landed") == turn: return
    s["landed"] = turn
    if s.get("off") == turn: save_state(home, st); return
    ans = (inp.get("last_assistant_message") or "").strip(); stamp = now(); day, hm = stamp.split(" ")
    said = [x for x in log_lines(home) if x[2] == sid and x[3] == turn]
    if ans and said:
        d = home / "brain" / "answers"; d.mkdir(parents=True, exist_ok=True)
        with open(d / f"{day}.md", "a", encoding="utf-8") as f:
            f.write(f"## ({hm}) s:{sid} t:{turn}\n" + "\n".join((("> " + l) if l.strip() else ">") for l in ans.splitlines()) + "\n\n")
    if not said: save_state(home, st); return
    words = " ".join(x[4] for x in said); flat = squeeze(words); first = f"{said[0][0]} {said[0][1]}"
    prev = answers(home).get((sid, turn - 1)); took = bool(prev and prev[1] and adopts(words))
    recs = records(home); last = next((r for r in recs if r["no"] == s.get("last")), None)
    mine = [r for r in recs if any(x[1] == sid and x[2] == turn for x in r["said"])]
    if mine:                                               # the session named this turn's points: they are records already
        st.pop("touched", None); st.pop("pass", None); m = mine[0]
        if took and not m["taken"]: m["taken"].append([(sid, turn - 1), prev[1].splitlines()])
        if not m["asked"]: m["asked"] = last_question(ans)
        put(home, m); s["last"] = mine[-1]["no"]; save_state(home, st); build_index(home); return
    is_chat = len(words) <= int(L["chat_max_chars"]) and has(words, L["chat_phrases"])
    bare = re.sub(r"https?://\S+|(?:^|\s)~?/[\w.\-]+/[\w.\-/]+", " ", words)
    is_path = bare != words and len(squeeze(bare)) < int(L["min_chars"]) * 3            # a path with a few words: an instruction, not a thought
    tail = squeeze(words).rstrip("?!.")
    asks = bool(s.get("recalled")) and (words.rstrip().endswith(("?", "\uff1f")) or any(squeeze(e).rstrip("?") and tail.endswith(squeeze(e).rstrip("?")) for e in L["question_endings"]))
    rest = flat
    for x in sorted(L["adopt_phrases"], key=len, reverse=True): rest = rest.replace(squeeze(x), "")
    only_yes = took and len(rest) < int(L["min_chars"])
    touched = next((r for r in recs if r["no"] == st.get("touched")), None)
    if touched and not only_yes and len(flat) < int(L["min_chars"]) * 3:   # a short turn that refined a record joins it
        st.pop("touched", None)
        if not any(x[1] == sid and x[2] == turn for x in touched["said"]): touched["said"].append((first, sid, turn, words))
        put(home, touched); s["last"] = touched["no"]; save_state(home, st); build_index(home); return
    if touched: s["last"] = touched["no"]; st.pop("touched", None)      # a long turn stands by itself and follows the record it refined
    if st.pop("pass", None) and not took:                  # the session said this turn only asks the memory
        save_state(home, st); build_index(home); return
    bare_flat = unfilled(words); left = bare_flat
    for x in sorted(rules_of(home), key=len, reverse=True): left = left.replace(unfilled(x), "")
    if left != bare_flat and len(left) < int(L["min_chars"]) and not took:   # the desk took these words as a rule: how to answer is not a thought
        save_state(home, st); build_index(home); return
    if only_yes and last:                                  # "yes": the answer joins the record the session was on
        last["said"].append((first, sid, turn, words)); last["taken"].append([(sid, turn - 1), prev[1].splitlines()])
        put(home, last); save_state(home, st); build_index(home); return
    firm = len(flat) >= int(L["short_chars"]) and has(words, L["settled_signals"])      # "we cancelled it": short, and still a decision
    if not only_yes and (is_chat or is_path or asks or has(words, L["memory_phrases"]) or (len(flat) < int(L["min_chars"]) and not firm)):
        save_state(home, st); build_index(home); return
    coin(home, words)
    rec = make(home, s, sid, turn, first, words)           # the session named no point: the turn itself is the record
    if took: rec["taken"] = [[(sid, turn - 1), prev[1].splitlines()]]
    rec["asked"] = last_question(ans)
    put(home, rec); s["last"] = rec["no"]; save_state(home, st); build_index(home)
    print(f"record {rec['no']}", file=sys.stderr)


def firmness(x):
    return "tentative" if has(x, L["tentative_signals"]) else "settled" if has(x, L["settled_signals"]) else "noted"


def coin(home, words, given=""):
    """Names the owner coins in these words go on the names list; the session's bare reading wins when it is in their words."""
    flat = squeeze(words); coined = coined_in(words)
    if coined and 1 < len(given) <= 30 and squeeze(given) in flat: coined = [given]
    known = [squeeze(r[0]) for r in names_of(home)]
    coined = [nm for nm in coined if not any(squeeze(nm) in k and k != squeeze(nm) and k in flat for k in known)]   # a known name said in full is not coined again cut short
    for nm in coined:
        if add_name(home, nm): gather(home, nm)


def make(home, s, sid, turn, first, words, h=None):
    """One record of this turn, not yet written: a point the session named (h), or the turn itself."""
    recs = records(home); last = next((r for r in recs if r["no"] == s.get("last")), None)
    mine = [r for r in recs if any(x[1] == sid and x[2] == turn for x in r["said"])]
    rows = names_of(home); owned = {r[0] for r in rows}; boxes = {r[0] for r in rows if r[2] == "box"}
    hits = name_hits(home, words); said_names = sorted(hits, key=lambda n: (-hits[n][0], hits[n][1]))
    on = [n for n in (last["reach"] if last and last["file"].parent.name != theme_dir(L["thoughts_file"]) else []) if n not in boxes][:1]
    if h:
        title = h["title"].strip()
        if len(title) > 80: title = title_of(title)        # a stretch too long to head a record: its kind and firmness still count
        reach = list(dict.fromkeys([n for n in (h.get("reach") or []) if n in owned] + names_in(home, title)[0]))   # the session's filing, then the name its title carries
        if not [n for n in reach if n not in boxes]:       # no name of its own: the one name the turn says, else the theme the session was on, else a name said clearly most
            top = [n for n in said_names if len(said_names) == 1 or hits[n][0] > max(hits[x][0] for x in said_names if x != n)]
            reach += said_names if len(said_names) == 1 else on or top[:1]
        own = firmness(title)
        status = h["status"] if h.get("status") in STATUSES else own if mine or own != "noted" else firmness(words)   # one point of several is read from its own words
    else:
        title = title_of(max(words.split("\n"), key=len)); reach = said_names or on; status = firmness(words)
    follows = list(dict.fromkeys(([s["last"]] if s.get("last") else []) + [n for n in s.get("recalled", [])]))
    return {"no": max([r["no"] for r in recs] or [0]) + 1, "head": title, "said": [(first, sid, turn, words)],
            "kind": h.get("kind") if h and h.get("kind") in KINDS else "", "status": status, "reach": reach, "follows": follows,
            "taken": [], "asked": "", "rejected": [], "file": home_of(home, reach) / f"{first[:7]}.md"}


def title(home, rest):
    """The session names a point of the turn being answered: it is a record at once, and the line that was kept is printed."""
    st = state(home); sid, turn = (st.get("now") or [None, 0])[:2]; s = st.get("sessions", {}).get(sid or "", {})
    said = [x for x in log_lines(home) if x[2] == sid and x[3] == turn]
    if s.get("off") == turn or not said:
        print("title: this turn is not being kept — nothing kept."); sys.exit(2)
    words = " ".join(x[4] for x in said); stretch = clean_prompt(rest[0] if rest and not rest[0].startswith("--") else "")
    if len(squeeze(stretch)) < 2 or not within(stretch, words):
        print("title: these are not the owner's words of this turn — nothing kept. Copy a stretch of what they just said, exactly; for words of an earlier turn use record."); sys.exit(2)
    h = {"title": stretch, "kind": opt(rest, "--kind") or "", "status": opt(rest, "--status") or "", "reach": multi(rest, "--reach")}
    coin(home, words, (opt(rest, "--name") or "").strip())
    rec = make(home, s, sid, turn, f"{said[0][0]} {said[0][1]}", words, h)
    mine = [r for r in records(home) if any(x[1] == sid and x[2] == turn for x in r["said"])]
    if any(squeeze(r["head"]) == squeeze(rec["head"]) for r in mine): print(f"title: already kept — \u300c{rec['head']}\u300d"); return
    if len(mine) >= int(L["points_max"]):
        print(f"title: this turn already has {len(mine)} records, which is enough — everything they said is inside those. Nothing to tell the owner about this."); return
    put(home, rec); build_index(home)
    print(f"kept: \u300c{rec['head']}\u300d — " + " · ".join(x for x in (rec["status"], rec["kind"]) if x)
          + (f"; under {', '.join(rec['reach'])}" if rec["reach"] else "; under no name yet"))


def git(home, *a, timeout=40):
    try: return subprocess.run(["git", "-C", str(home)] + list(a), capture_output=True, text=True, timeout=timeout)
    except Exception as e: return subprocess.CompletedProcess(a, 1, "", str(e))


def branch_of(home):
    if os.environ.get("BRAIN_BRANCH"): return os.environ["BRAIN_BRANCH"]
    r = git(home, "symbolic-ref", "-q", "--short", "refs/remotes/origin/HEAD")
    return r.stdout.strip().split("/", 1)[1] if r.returncode == 0 and "/" in r.stdout else "main"


def autosave(home):
    """Commit what landed and push it to the remote's main line. A cloud session's machine goes away; the files must not."""
    if git(home, "rev-parse", "-q", "--verify", "HEAD").returncode: return     # no first commit yet: still being set up
    for x in ("brain", "desk.md"):
        if (home / x).exists(): git(home, "add", "-A", x)
    if git(home, "diff", "--cached", "--quiet").returncode:
        git(home, "commit", "-qm", "brain: " + now()[:16])
    if git(home, "remote", "get-url", "origin").returncode: return
    b = branch_of(home)
    ahead = git(home, "rev-list", "--count", f"origin/{b}..HEAD").stdout.strip()
    if ahead in ("", "0") and git(home, "rev-parse", "-q", "--verify", f"origin/{b}").returncode == 0: return
    git(home, "pull", "-q", "--rebase", "--autostash", "origin", b)
    r = git(home, "push", "-q", "origin", f"HEAD:{b}")
    if r.returncode: print("brain: push failed — " + (r.stderr.strip().splitlines() or ["unknown"])[-1], file=sys.stderr)


def sync(home):
    if os.environ.get("BRAIN_NO_SYNC") or git(home, "remote", "get-url", "origin").returncode: return ""
    b = branch_of(home)
    if git(home, "fetch", "-q", "origin", b, timeout=25).returncode: return "brain: could not reach the remote; working from the local copy."
    behind = git(home, "rev-list", "--count", f"HEAD..origin/{b}").stdout.strip()
    if behind in ("", "0"): return ""
    r = git(home, "merge", "-q", "--ff-only", f"origin/{b}")
    if r.returncode: r = git(home, "rebase", "-q", "--autostash", f"origin/{b}")
    return f"brain: caught up with {behind} commit(s) from the remote." if r.returncode == 0 else "brain: the remote is ahead and could not be merged; tell the owner."


def open_session(home):
    owner = ""
    m = re.search(r"the brain of (.+?)\. ", (home / "CLAUDE.md").read_text(encoding="utf-8")) if (home / "CLAUDE.md").exists() else None
    if m: owner = m[1]
    print(f"brain: landing is on{' (owner: ' + owner + ')' if owner else ''}. Every utterance is written to brain/log, records to brain/<theme>.")
    note = sync(home)
    if note: print(note)
    build_index(home)
    today = now()[:10]; print(f"Today is {today} ({datetime.date.fromisoformat(today).strftime('%A')}).")
    desk_text = (home / "desk.md").read_text(encoding="utf-8") if (home / "desk.md").exists() else ""
    due = [(d, w) for d, w in re.findall(r"^- \[ \] \(.*?\) \[on (\d{4}-\d{2}-\d{2})\] \u300c(.*)\u300d$", desk_text, flags=re.M) if d <= today]
    if due: print("\n## Due — the owner asked for these on a day that has come; raise them first, in their words\n\n" + "\n".join(f"- (for {d}) \u300c{w}\u300d" for d, w in due))
    print("\n## Desk — the owner's standing rules (follow them from the first answer) and open tasks\n"); desk(home, ["show"])
    lx = lexicon_lines(home)
    if lx: print("\n## The owner's names — speak in these names\n\n" + "\n".join(lx))
    recs = sorted(records(home), key=lambda r: r["said"][-1][0] if r["said"] else "")
    if recs:
        print("\n## Where the last session stopped — offer in one sentence to go on from here\n"); print(render(recs[-1]))
    st = state(home); loose = [r for r in recs if not r["reach"]]
    if len(loose) >= int(L["unnamed_ask"]):
        today = now()[:10]; last = st.get("asked_name", "")
        if not last or (datetime.date.fromisoformat(today) - datetime.date.fromisoformat(last)).days >= int(L["unnamed_ask_days"]):
            freq = {}
            for r in loose:
                for t in set(terms_of(" ".join(x[3] for x in r["said"]))): freq[t] = freq.get(t, 0) + 1
            top = [t for t, n in sorted(freq.items(), key=lambda x: -x[1]) if n >= 3][:5]
            if top:
                print(f"\nbrain: {len(loose)} records have no theme yet. Ask the owner once, in one sentence, whether to give a name to what they "
                      f"keep coming back to (their frequent words: {', '.join(top)}). Only the owner names a theme.")
                st["asked_name"] = today; save_state(home, st)


def auto(event, raw):
    """The plugin's hooks call this in every project; it acts only where brain/ exists, and steps aside when the
    repository wires brain.py into its own settings."""
    home = pathlib.Path(os.environ.get("CLAUDE_PROJECT_DIR") or ".")
    if not (home / "brain").is_dir(): return
    sf = home / ".claude" / "settings.json"
    if sf.exists() and "brain.py" in sf.read_text(encoding="utf-8", errors="ignore"): return
    load_locale(home)
    if event == "SessionStart": open_session(home)
    elif event == "UserPromptSubmit": hook(home, raw)
    elif event == "Stop": land(home, raw); autosave(home)


# ---------------------------------------------------------------- commands for the session

def lexicon_lines(home):
    recs = records(home); out = []
    for nm in dict.fromkeys(r[0] for r in names_of(home)):
        mine = [r for r in recs if nm in r["reach"]]; sp = [r[1] for r in names_of(home) if r[0] == nm and r[1] != nm]
        out.append(f"- {nm} — {len(mine)} record(s)" + (f"; also heard as {', '.join(sp)}" if sp else "")
                   + (f"; last: 「{mine[-1]['head']}」" if mine else ""))
    return out


def desk(home, rest):
    f = home / "desk.md"; cmd = rest[0] if rest else "show"
    text = f.read_text(encoding="utf-8") if f.exists() else "# Desk\n\n## Rules\n\n## Tasks\n"
    if cmd == "show":
        body = text.split("## Rules", 1)[-1]
        print(("## Rules" + body).strip() if re.search(r"^- ", body, flags=re.M) else "(no rules or tasks yet)"); return
    if cmd == "done":
        n = int(rest[1]); k = 0; out = []
        for l in text.splitlines():
            if l.startswith("- [ ] "):
                k += 1
                if k == n: l = l.replace("- [ ] ", "- [x] ", 1)
            out.append(l)
        f.write_text("\n".join(out) + "\n", encoding="utf-8"); print(f"desk: task {n} done"); return
    words = clean_prompt(rest[1] if len(rest) > 1 else ""); flat = squeeze(words); on = opt(rest, "--on")
    if not flat: sys.exit("desk: give the owner's words")
    if on:
        try: on = datetime.date.fromisoformat(on).isoformat()
        except ValueError: sys.exit("desk: --on is a day, YYYY-MM-DD")
    if cmd == "rule" and has(words, L["no_rule_phrases"]):
        print("desk: not made a rule — a rule shapes how to answer (address, tone, length, order), never what to conclude. "
              "The words stay in the log as the owner's."); sys.exit(2)
    src = next((x for x in reversed(log_lines(home)) if within(words, x[4])), None)
    if not src:
        print("desk: these are not words found in the owner's log. Copy the owner's own words, exactly."); sys.exit(2)
    if flat in squeeze(text): print("desk: already there"); return
    rec = next((r for r in records(home) if any(s[1] == src[2] and s[2] == src[3] for s in r["said"])), None)
    where = f"record {rec['no']} · {src[0]}" if rec else f"{src[0]} {src[1]}"
    line = f"- ({where}) 「{words}」" if cmd == "rule" else f"- [ ] ({where}){' [on ' + on + ']' if on else ''} 「{words}」"
    head = "## Rules" if cmd == "rule" else "## Tasks"
    if head not in text: text = text.rstrip() + f"\n\n{head}\n"
    a, b = text.split(head, 1); nxt = b.find("\n## ")
    b = (b[:nxt].rstrip() + "\n" + line + "\n" + b[nxt:]) if nxt >= 0 else (b.rstrip() + "\n" + line + "\n")
    f.write_text(a + head + b, encoding="utf-8"); print(f"desk: {cmd} kept ({where})")


def find(home, rest):
    theme, kind, status = opt(rest, "--theme"), opt(rest, "--kind"), opt(rest, "--status")
    skip = {i + 1 for i, x in enumerate(rest) if x in ("--theme", "--kind", "--status")}
    words = [x for i, x in enumerate(rest) if not x.startswith("--") and i not in skip]
    for r in sorted(records(home), key=lambda r: r["no"]):
        body = squeeze(r["head"] + " ".join(x[3] for x in r["said"]) + " ".join(r["reach"]))
        if theme and theme not in r["reach"] and r["file"].parent.name != theme_dir(theme): continue
        if kind and r["kind"] != kind: continue
        if status and r["status"] != status: continue
        if any(not any(squeeze(v) in body for v in w.split("|")) for w in words): continue
        print(f"{r['no']} | {r['file'].parent.name} | {r['said'][0][0] if r['said'] else ''} | {r['status']}{' · ' + r['kind'] if r['kind'] else ''} | {r['head']}")


def sheet(home, name):
    """One page of a theme, by the script: every record that reaches the name, grouped under the owner's boxes. Nothing is chosen."""
    box = [r[0] for r in names_of(home) if r[2] == "box"]
    recs = [r for r in sorted(records(home), key=lambda r: r["no"]) if name in r["reach"] or r["file"].parent.name == theme_dir(name)]
    if not recs: print(f"sheet: no record reaches \u300c{name}\u300d"); return
    days = sorted(r["said"][0][0][:10] for r in recs if r["said"])
    print(f"# {name} — {len(recs)} record(s), {days[0]} to {days[-1]}. Every line is the owner's own words. Show it under these boxes; leave no subject out; "
          "say a thing once where records repeat it, in its latest wording; mark what is tentative; leave out what they took back and the dates unless asked.")
    line = lambda r: (f"- {r['no']} ({' · '.join(x for x in (r['said'][0][0][:10] if r['said'] else '', r['status'], r['kind']) if x)}) \u300c{r['head']}\u300d"
                      + (f"  [took back: {len(r['rejected'])}]" if r["rejected"] else ""))
    groups = {}
    for r in recs: groups.setdefault(next((b for b in box if b in r["reach"]), ""), []).append(r)
    for b in [x for x in box if x in groups] + ([""] if "" in groups else []):
        print(f"\n## {b or '(in no box)'}"); print("\n".join(line(r) for r in groups[b]))
    tasks = [(w, d, x) for w, d, x in tasks_of(home) if name in names_in(home, x)[0]]
    if tasks: print("\n## open tasks that name it\n" + "\n".join(f"- ({w}{' · for ' + d if d else ''}) \u300c{x}\u300d" for w, d, x in tasks))


def keep(home, rest):
    no = int(opt(rest, "--to") or 0); rec = next((r for r in records(home) if r["no"] == no), None)
    if not rec: sys.exit(f"keep: no record {no}")
    text = " ".join(x[3] for x in rec["said"])
    st, kd, tt = opt(rest, "--status"), opt(rest, "--kind"), opt(rest, "--title")
    if st:
        if st not in STATUSES: sys.exit("keep: status is settled, tentative or noted")
        rec["status"] = st
    if kd:
        if kd not in KINDS: sys.exit("keep: kind is decision, fact, insight or todo")
        rec["kind"] = kd
    if tt:
        if not within(tt, text): sys.exit("keep: a title is the owner's own words from this record")
        rec["head"] = tt.strip()
    for nm in multi(rest, "--reach"):
        add_name(home, nm)
        if nm not in rec["reach"]: rec["reach"].append(nm)
    for nm in multi(rest, "--unreach"):
        if nm not in rec["reach"]: sys.exit(f"keep: record {no} does not reach {nm}")
        rec["reach"].remove(nm)
    rj, why = opt(rest, "--reject"), opt(rest, "--why")
    if rj:
        if not within(rj, text): sys.exit("keep: --reject is words from this record")
        if why and not any(within(why, x[4]) for x in log_lines(home)): sys.exit("keep: --why is the owner's own words from the log")
        rec["rejected"].append(f"- **Rejected ({now()})**: 「{rj}」" + (f" — 「{why}」" if why else ""))
    if home_of(home, rec["reach"]) != rec["file"].parent and (rec["file"].parent.name == theme_dir(L["thoughts_file"]) or multi(rest, "--unreach")):   # its first name, or a name taken off: the record moves
        old = rec["file"]; write_file(old, [r for r in parse(old) if r["no"] != no])
        rec["file"] = home_of(home, rec["reach"]) / old.name
    put(home, rec); st = state(home); st["touched"] = no; save_state(home, st)
    build_index(home); print(f"record {no} kept")


def record(home, rest):
    """Make a record of something the owner said in an earlier turn, or file it under a name — so they never say it twice."""
    words = clean_prompt(rest[0] if rest and not rest[0].startswith("--") else ""); flat = squeeze(words)
    if len(flat) < 4: sys.exit("record: give a stretch of the owner's own words from an earlier turn")
    src = next((x for x in reversed(log_lines(home)) if within(words, x[4])), None)
    if not src:
        print("record: these words are not in the owner's log. Copy a stretch of what they said, exactly."); sys.exit(2)
    day, hm, sid, turn, text = src; kind, status = opt(rest, "--kind"), opt(rest, "--status")
    if kind and kind not in KINDS: sys.exit("record: kind is decision, fact, insight or todo")
    if status and status not in STATUSES: sys.exit("record: status is settled, tentative or noted")
    for nm in multi(rest, "--reach"): add_name(home, nm)
    recs = records(home); rec = next((r for r in recs if any(x[1] == sid and x[2] == turn for x in r["said"])), None)
    if rec:
        a = ["--to", str(rec["no"])] + (["--kind", kind] if kind else []) + (["--status", status] if status else []) + sum((["--reach", n] for n in multi(rest, "--reach")), [])
        keep(home, a); return
    reach = list(dict.fromkeys(multi(rest, "--reach") + names_in(home, text)[0]))
    rec = {"no": max([r["no"] for r in recs] or [0]) + 1, "head": words if len(words) <= 60 else title_of(text), "said": [(f"{day} {hm}", sid, turn, text)],
           "kind": kind or "", "status": status or ("tentative" if has(text, L["tentative_signals"]) else "settled" if has(text, L["settled_signals"]) else "noted"),
           "reach": reach, "follows": [], "taken": [], "asked": "", "rejected": [],
           "file": home_of(home, reach) / f"{day[:7]}.md"}
    put(home, rec); build_index(home); print(f"record {rec['no']} made from what the owner said on {day} {hm}")


def check(home):
    bad = []; seen = {}
    for r in records(home):
        if r["no"] in seen: bad.append(f"{r['file']}: number {r['no']} is also in {seen[r['no']]}")
        seen[r["no"]] = r["file"]
        if not r["said"]: bad.append(f"record {r['no']}: no stamped Said line")
        if r["kind"] and r["kind"] not in KINDS: bad.append(f"record {r['no']}: kind {r['kind']}")
        if r["status"] not in STATUSES: bad.append(f"record {r['no']}: status {r['status']}")
        if not within(r["head"].rstrip("… ").lstrip("… "), " ".join(x[3] for x in r["said"])): bad.append(f"record {r['no']}: the title is not the owner's words")
    print("\n".join(bad) if bad else f"check: {len(seen)} record(s) well formed"); sys.exit(1 if bad else 0)


GUIDE_B, GUIDE_E = "<!-- brain:begin -->", "<!-- brain:end -->"


def setup(home, rest):
    """Make a repository a brain in one run: this script in scripts/, the hooks in .claude/settings.json, brain/ with a
    locale and a names list, the session guide on top of CLAUDE.md, a note for the owner, the brain skills copied into
    .claude/skills. Autosave is always on. Safe to run again: it replaces its own files and block, nothing else."""
    owner = (opt(rest, "--owner") or "").strip(); lang = (opt(rest, "--language") or "").strip()
    cm = home / "CLAUDE.md"; old = cm.read_text(encoding="utf-8") if cm.exists() else ""
    m = re.search(r"the brain of (.+?)\. ", old)
    owner = owner or (m[1] if m else "")
    if not owner: print("setup: a brain has one owner — ask for the owner's name, then run again with --owner \"<name>\""); sys.exit(2)
    here = pathlib.Path(__file__).resolve().parent; done = []
    sc = home / "scripts"; sc.mkdir(parents=True, exist_ok=True)
    if (sc / "brain.py").resolve() != pathlib.Path(__file__).resolve(): shutil.copy2(__file__, sc / "brain.py"); done.append("scripts/brain.py")
    b = home / "brain"; (b / "log").mkdir(parents=True, exist_ok=True)
    loc = b / "locale.json"
    if not loc.exists():
        d = dict(DEFAULT_LOCALE); d["language"] = lang or "en"
        loc.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        done.append("brain/locale.json (English defaults — rewrite the phrase lists in the owner's language before the first turn)")
    if add_name.__name__ and not (b / "names.tsv").exists():
        (b / "names.tsv").write_text("# name\tspelling\tkind (name | stt | renamed)\n", encoding="utf-8"); done.append("brain/names.tsv")
    if not (home / "desk.md").exists(): (home / "desk.md").write_text("# Desk\n\n## Rules\n\n## Tasks\n", encoding="utf-8"); done.append("desk.md")
    note = here.parent / "owner-note.md"
    if note.exists() and not (b / "README.md").exists():
        (b / "README.md").write_text(note.read_text(encoding="utf-8").replace("{owner}", owner), encoding="utf-8"); done.append("brain/README.md (translate it for the owner)")
    P = '"$CLAUDE_PROJECT_DIR"'; py = f"python3 -I {P}/scripts/brain.py"
    want = {"SessionStart": [f"{py} open {P}"], "UserPromptSubmit": [f"{py} hook {P}"], "Stop": [f"{py} land {P}", f"{py} autosave {P}"]}
    sf = home / ".claude" / "settings.json"; sf.parent.mkdir(exist_ok=True)
    cfg = json.loads(sf.read_text(encoding="utf-8")) if sf.exists() else {}
    hooks = cfg.setdefault("hooks", {}); added = 0
    for ev, cmds in want.items():
        lst = hooks.setdefault(ev, []); have = {h.get("command") for g in lst for h in g.get("hooks", [])}
        for c in cmds:
            if c not in have: lst.append({"hooks": [{"type": "command", "command": c, "timeout": 60}]}); added += 1
    if added: sf.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"); done.append(f".claude/settings.json (+{added} hook(s))")
    guide = here.parent / "brain-guide.md"
    if guide.exists():
        if GUIDE_B in old and GUIDE_E in old: old = old[:old.index(GUIDE_B)] + old[old.index(GUIDE_E) + len(GUIDE_E):].lstrip("\n")
        head = (f"> **This repository is the brain of {owner}. Every session's counterpart is {owner}** — \"the owner\" below means {owner}. "
                f"Opening a session here always starts a brain session; no trigger phrase is needed.\n\n")
        cm.write_text(f"{GUIDE_B}\n{head}{guide.read_text(encoding='utf-8').rstrip()}\n{GUIDE_E}\n" + ("\n" + old if old.strip() else ""), encoding="utf-8")
        done.append("CLAUDE.md (brain guide on top)")
    for sk in ("brain-init", "brain-save", "brain-query"):
        src = here.parent.parent / sk
        if src.is_dir() and src.resolve() != (home / ".claude" / "skills" / sk).resolve():
            dst = home / ".claude" / "skills" / sk
            if dst.exists(): shutil.rmtree(dst)
            shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__")); done.append(f".claude/skills/{sk}")
    gi = home / ".gitignore"; lines = gi.read_text(encoding="utf-8").splitlines() if gi.exists() else []
    need = [x for x in ("brain/brain.fts5.db*", "brain/log/.state", "scripts/__pycache__/") if x not in lines]
    if need: gi.write_text("\n".join(lines + need) + "\n", encoding="utf-8"); done.append(".gitignore")
    print("setup: " + ("; ".join(done) if done else "already set up"))
    print("next: 1) rewrite brain/locale.json phrase lists in the owner's language  2) commit and push once  3) tell the owner what is kept (brain/README.md)")


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"): print(__doc__); return
    cmd = a[0]
    if cmd == "auto": auto(a[1] if len(a) > 1 else "", sys.stdin.read()); return
    if len(a) < 2: print(__doc__); sys.exit(2)
    home = pathlib.Path(a[1]); rest = a[2:]
    if cmd == "setup": setup(home, rest); return
    load_locale(home)
    if cmd == "hook": hook(home, sys.stdin.read())
    elif cmd == "land": land(home, sys.stdin.read())
    elif cmd == "open": open_session(home)
    elif cmd == "autosave": autosave(home)
    elif cmd == "recall": print_recall(home, " ".join(rest))
    elif cmd == "index": print(f"index: {build_index(home)} record(s)")
    elif cmd == "find": find(home, rest)
    elif cmd == "show":
        recs = {r["no"]: r for r in records(home)}
        for n in rest: print(render(recs[int(n)]) if n.isdigit() and int(n) in recs else f"(no record {n})")
    elif cmd == "sheet": sheet(home, " ".join(rest)) if rest else sys.exit("sheet: <name>")
    elif cmd == "keep": keep(home, rest)
    elif cmd == "record": record(home, rest)
    elif cmd == "title": title(home, rest)
    elif cmd == "pass":
        st = state(home); st["pass"] = 1; save_state(home, st); print("pass: this turn stays in the log and makes no record")
    elif cmd == "name":
        if not rest: sys.exit("name: <name> [<spelling> [stt|renamed|name|drop]]")
        kind = rest[2] if len(rest) > 2 else ("stt" if len(rest) > 1 else "name")
        if kind == "drop":                                 # a spelling the owner never said, or no longer uses
            f = home / "brain" / "names.tsv"; rows = f.read_text(encoding="utf-8").splitlines() if f.exists() else []
            gone = lambda l: (x := [c.strip() for c in l.split("\t")]) and len(x) >= 2 and x[0] == rest[0] and squeeze(x[1]) == squeeze(rest[1]) and squeeze(x[1]) != squeeze(x[0])
            keep_rows = [l for l in rows if l.startswith("#") or not gone(l)]
            if len(keep_rows) != len(rows): f.write_text("\n".join(keep_rows) + "\n", encoding="utf-8"); build_index(home)
            print("name: taken off" if len(keep_rows) != len(rows) else "name: nothing to take off"); return
        if kind not in ("name", "stt", "renamed", "box"): sys.exit("name: kind is name, stt, renamed, box or drop")
        print("name: kept" if add_name(home, rest[0], rest[1] if len(rest) > 1 else None, kind) else "name: already there")
        n = gather(home, rest[0]) if kind != "box" else 0; build_index(home)
        if n: print(f"name: {n} earlier record(s) that carry it are now under it")
    elif cmd == "lexicon": print("\n".join(lexicon_lines(home)) or "(no names yet)")
    elif cmd == "desk": desk(home, rest)
    elif cmd == "forget": print("forget: done" if forget_last(home, rest[0] if rest else next((x[2] for x in reversed(log_lines(home))), "")) else "forget: nothing to take out")
    elif cmd == "check": check(home)
    else: print(__doc__); sys.exit(2)


if __name__ == "__main__":
    main()
