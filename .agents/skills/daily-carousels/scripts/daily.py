"""The daily run: five posts a day, one for each slot, never the same twice, nothing leaves without passing every rule.

  slot 1  tools   free open source tools, for tech people and engineers (brings views)
  slot 2  trade   one trade, one problem, for business owners (brings customers)
  slot 3  work    Claude at work, or Google news, for designers and marketers
  slot 4  motion  every slide moves, white tech paper (motion.py), from a viral slideshow on TikTok or Instagram
  slot 5  single  one single picture with the whole pack inside (pack.py), from a viral picture or cheat sheet

  PY=~/.local/share/onetake/.venv/bin/python
  $PY daily.py look [DATE]           today's research: the TikTok and Instagram searches to run, GitHub's and Google's news (run this first, every day)
  $PY daily.py start [DATE]          today's five topics and folders (safe to run again: it carries on where it stopped)
  $PY daily.py skip ID "why"         this topic can't be done today: puts it aside and gives the next one
  $PY daily.py check [DATE]          draws and checks every folder + no repeats, no other people's tools, a viral source, credit, caption
  $PY daily.py deliver [DATE]        check, then copy to ~/Downloads/carousels_DATE, mark the topics done, write the log
  $PY daily.py add FILE.json         new topics for the queue: [{id, lane, title, kind, kit, source: {id}, steps, note}] (the source's numbers come from the saved search)
  $PY daily.py list                  the queue

It never posts. State: downloads/carousels/topics.json, used.json, log.md (not in git). CAROUSELS=/some/folder uses another state folder (tests).
"""
import datetime as dt, html, json, math, os, re, shutil, subprocess, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
C = Path(os.environ.get("CAROUSELS") or HERE.parents[3] / "downloads" / "carousels")
OUT = Path(os.environ.get("CAROUSELS_OUT") or Path.home() / "Downloads")
TOPICS, USED, LOG = C / "topics.json", C / "used.json", C / "log.md"
KITS = ("site", "wordpress", "google-home", "google-results", "web", "claude", "picture")
# Ali, 25 Dec 2026: "The 3 slideshows each day". 2 Jan 2027: two more, one that moves and one single picture, "also from viral search ... across Tiktok and IG ... not randomly".
LANES = {
    "tools": {"slot": 1, "says": "Free tools, for tech people and engineers. Brings views.", "follow": "Follow for more free tools like this."},
    "trade": {"slot": 2, "says": "One trade, one problem, for business owners. Brings customers.", "follow": "Follow for more SEO like this."},
    "work": {"slot": 3, "says": "Claude at work, or Google news, for designers and marketers.", "follow": "Follow for more like this."},
    "motion": {"slot": 4, "says": "Every slide moves (scripts/motion.py). From a viral slideshow on TikTok or Instagram.", "follow": "Follow for more like this."},
    "single": {"slot": 5, "says": "One single picture with the whole pack inside (scripts/pack.py). From a viral picture or cheat sheet.", "follow": "Follow for more like this."},
}
NEW = ("motion", "single")  # these two never start from a topic out of the air: only from a proven post found by the search
TYPES = {"motion": ("wall", "loop"), "single": ("pack", "rank", "screens")}
WINS = r"\bgoogle|\bseo\b|\bmac(?:book|os)?\b"  # these themes get a small push in slots 4 and 5
OURS = r"yummyseo\.com|yummyorange\.com|velodive\.com|github\.com/furqan4545"
OPEN = r"^(MIT|Apache-2\.0|BSD-[23]-Clause|ISC|MPL-2\.0|A?GPL-[23]\.0|LGPL-[23](\.[01])?|Unlicense|CC0-1\.0)"
WORK_HOSTS = r"(?:[\w-]+\.)*(?:claude\.ai|claude\.com|anthropic\.com)$"
OWN = {"build_andlift"}
# Ali, 25 Dec 2026: "we dont promote other people shit". The only tool we send people to is yummyseo.com.
TOOLS = r"\b(ahrefs|semrush|ubersuggest|moz(?:bar)?|surfer ?seo|similarweb|mangools|screaming frog|answer ?the ?public|yoast|rank ?math|keywords everywhere|se ranking|seranking|seobility|seoptimer|gtmetrix|spyfu|serpstat|majestic|neuronwriter|frase|jasper|copy\.ai|canva|buzzsumo|alsoasked|sitechecker|woorank|xml-sitemaps|technicalseo|httpstatus|wix|squarespace|shopify)\b"
HOSTS = r"(?:[\w-]+\.)*(?:google\.com|yummyseo\.com|yoursite\.com|theirsite\.com|example|example\.com|localhost)$"
STOP = set("a an and are at be by do for from get how in into is it its not now of on one or our page site that the their them then they this to up use we what where who will with you your click type paste website google seo".split())


def load(f, empty):
    return json.loads(f.read_text(encoding="utf8")) if f.exists() else empty


def save(f, o):
    f.parent.mkdir(parents=True, exist_ok=True)
    t = f.with_suffix(".tmp"); t.write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf8"); t.replace(f)


def words(t):
    return {w for w in re.findall(r"[a-z]{3,}", t.lower()) if w not in STOP}


def teaches(folder):
    """What a finished carousel teaches: its slide titles and its actions."""
    f = folder / "carousel.json"
    if not f.exists():
        return set()
    out = []; S = load(f, {}).get("slides", [])
    for s in S[1:] or S:  # slot 5 has one picture and no cover
        out += [" ".join(s["title"]) if isinstance(s.get("title"), list) else s.get("title", "")]
        out += [r[2] for b in s.get("flow", []) for r in b["rows"]] + [t["say"] for t in s.get("tags", [])] + [s.get("prompt", "") if s.get("type") == "loop" else ""]
        out += [" ".join(r[:2]) for g in s.get("left", []) + s.get("right", []) for r in g["rows"]] + [str(r[0]) for r in s.get("rows", [])]
    return words(" ".join(out))


def lane(t):
    return t.get("lane", "trade")


def heat(s):
    """How viral the source was: views, views against the account's own followers (Instagram: likes against what its pictures usually get), saves per view, and how fresh it is."""
    v = s.get("views") or 0; f = s.get("followers") or 0; x = s.get("times") or 0
    age = (dt.date.today() - dt.date.fromisoformat(s["date"])).days if s.get("date") else 120
    return round(math.log10(v + 1) + (min(2, max(0, 1.3 * math.log10(x))) if x else min(2, max(0, math.log10((v + 1) / max(f, 100)))) if f else .5) + min(2, 20 * (s.get("saves") or 0) / max(v, 1)) - (0 if age < 60 else .5 if age < 180 else 1), 2)


def size(s):
    """How big the source post was, in the numbers its app really shows."""
    if s.get("likes") is not None and s.get("times"): return f"{s['likes']:,} likes, {s['times']:g} times what that account usually gets"
    if s.get("likes") is not None: return f"{s['likes']:,} likes"
    return f"{s.get('views') or 0:,} views" + (f" on {s['followers']:,} followers" if s.get("followers") else "")


def not_viral(t):
    """Slots 4 and 5: why this source is not good enough, or nothing. A link Ali pasted ("first": true) always passes."""
    s = t["source"]; v, f, x = s.get("views") or 0, s.get("followers") or 0, s.get("times") or 0
    if lane(t) not in NEW or t.get("first"): return ""
    if not s.get("date"): return "the source has no date"
    if not any(f'"{s["id"]}"' in (g := p.read_text(encoding="utf8", errors="ignore")) or f'/{s["id"]}/' in g for p in (C / "viral").glob("01*.json")): return "the source is not in our saved searches: find it with the search, don't make it up"
    if not (v >= 50000 or (f and v >= 10000 and v >= 10 * f) or (x >= 5 and v >= 5000)): return f"the source is not viral enough: {size(s)}"
    return ""


def business(day):
    """The trade of the day for slot 2: another one every day (kit/businesses.json)."""
    B = load(HERE.parent / "kit" / "businesses.json", [])
    return B[(dt.date.fromisoformat(day) - dt.date(2026, 12, 25)).days % len(B)]


def looked():
    """Hours since the last Monid search was saved."""
    f = [x.stat().st_mtime for x in (C / "viral").glob("01*.json")]
    return (time.time() - max(f)) / 3600 if f else 999


def look(day):
    W = load(HERE.parent / "watchlist.json", {}); S = W["daily_searches"]; n = (dt.date.fromisoformat(day) - dt.date(2026, 12, 25)).days; I = W["instagram_accounts"]; k = 4
    print("1. TikTok slideshows. Run these five with monid_run, provider anyapi, endpoint /tiktok.search_photos (about $0.003 each, maxCost 0.006), wait 0:")
    for l in LANES: print(f'   {l}: {{"query": "{S[l][n % len(S[l])].replace("TRADE", business(day)["trade"])}", "pages": 2, "max_cost_usd": 0.004}}')
    print(f'\n2. Instagram, for slots 4 and 5 (wait 0, all at once):\n   free: provider sft, endpoint /free/instagram/posts, maxCost 0, one run per account: ' + ", ".join(f'{{"handle": "{I[(n * k + i) % len(I)]}", "limit": 36}}' for i in range(k)))
    print(f'   about $0.004: provider anyapi, endpoint /instagram.hashtag_top_posts, maxCost 0.006: {{"hashtag": "{W["instagram_tags"][n % len(W["instagram_tags"])]}", "pages": 2, "max_cost_usd": 0.004}}')
    print('   Then monid_get_run {runId, wait: 45, outputDelivery: "link"} for each, viral.py pull, and viral.py ideas 15 tools | trade | work | motion | single\n\n3. News of the day (free)')
    def get(u):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=15).read().decode("utf8", "ignore")
        except Exception as x: return f"ERROR {x}"
    since = (dt.date.fromisoformat(day) - dt.timedelta(14)).isoformat()
    U = ["https://github.com/trending?since=weekly", f"https://api.github.com/search/repositories?q=created:%3E{since}&sort=stars&order=desc&per_page=12", "https://status.search.google.com/en/feed.atom", "https://feeds.feedburner.com/blogspot/amDG", "https://www.seroundtable.com/index.xml"]
    with ThreadPoolExecutor(5) as ex: tr, new, st, gb, ser = ex.map(get, U)
    titles = lambda x, k: [html.unescape(re.sub(r"<!\[CDATA\[|\]\]>", "", t)).strip() for t in re.findall(r"<title[^>]*>(.*?)</title>", x, re.S)][1:k + 1]
    print("   GitHub, busiest this week:", ", ".join(re.findall(r'<h2 class="h3[^>]*>\s*<a[^>]*href="/([^"]+)"', tr)[:12]) or tr[:80])
    try: print("   GitHub, new:", *[f"\n     {r['stargazers_count']:,} stars {r['full_name']} | {(r['description'] or '')[:90]}" for r in json.loads(new)["items"]])
    except Exception: print("   GitHub, new:", new[:80])
    for name, x, k in (("Google Search status", st, 3), ("Google Search blog", gb, 4), ("Search Engine Roundtable", ser, 8)): print(f"   {name}:", *["\n     " + t for t in titles(x, k) or [x[:80]]])
    print("\n4. Add the best new ideas with daily.py add (any lane). The hottest topic in each lane is made first.\n   Slots 4 and 5: only posts the search found, at 50,000 views, 10 times the followers, or 5 times the usual likes. Copy id, url, views, likes, times, followers, saves and date from viral.py ideas.")
    return 0


def past(day):
    return [d for d in sorted(C.glob("20*/*")) if (d / "carousel.json").exists() and d.parent.name != day]


def theme(t):
    m = re.search(r"claude|google|seo|\bmac|github|open.source|excel", t["title"], re.I); return {"seo": "google", "open source": "github"}.get(m[0].lower(), m[0].lower()) if m else t["kind"]


def pick(T, day, l, today=()):
    """Next topic for this slot: half done first, then a link Ali pasted, then the most viral source, not the same kind twice in a row.
    Slots 4 and 5 also stay away from a theme another slot has today, so the day is never five posts about one thing."""
    taken = {theme(m) for m in today} if l in NEW else set()
    days = sorted({t["day"] for t in T if t.get("day") and t["day"] < day and lane(t) == l})
    recent = {t["kind"] for t in T if days and t.get("day") == days[-1] and lane(t) == l}
    ready = [t for t in T if t.get("state", "ready") == "ready" and lane(t) == l]
    ready.sort(key=lambda t: ("half" not in t, not t.get("first"), t["kit"] == "google-results", t["kind"] in recent, theme(t) in taken, -heat(t["source"]) - (.5 if l in NEW and re.search(WINS, t["title"], re.I) else 0)))
    return ready[0] if ready else None


def tidy(day):
    """Slot 4 leaves hundreds of film frames a day. After three days they go; capture.py makes them again in seconds, the clips and the answers stay."""
    for d in C.glob("20*/*/img/*/clip.json"):
        if (dt.date.fromisoformat(day) - dt.date.fromisoformat(d.parents[3].name[:10])).days > 3: [f.unlink() for f in d.parent.glob("[0-9][0-9][0-9][0-9].jpg")]


def start(day):
    tidy(day); T = load(TOPICS, [])
    for t in T:  # a day that stopped halfway: its topics go back to the front of the queue and keep their work
        if t["state"] == "doing" and t["day"] < day:
            t.update(state="ready", half=t["folder"]); [t.pop(k) for k in ("day", "slot", "folder")]
    mine, missing = [t for t in T if t.get("day") == day and t["state"] in ("doing", "done")], []
    for l, L in LANES.items():
        if any(lane(m) == l for m in mine): continue
        t = pick(T, day, l, mine)
        if not t: missing.append(l); continue
        t.update(state="doing", day=day, slot=L["slot"], folder=f"{day}/{L['slot']}-{t['id']}"); mine.append(t)
        old = C / t.pop("half", "-")
        if old.is_dir(): (C / day).mkdir(parents=True, exist_ok=True); shutil.move(str(old), str(C / t["folder"]))
        (C / t["folder"] / "img").mkdir(parents=True, exist_ok=True)
    save(TOPICS, T)
    if (h := looked()) > 20: print(f"NO RESEARCH TODAY (last search {h:.0f} hours ago): run daily.py look first, then start again.")
    for t in sorted(mine, key=lambda t: t["slot"]):
        d = C / t["folder"]; L = LANES[lane(t)]
        print(f"\nSLOT {t['slot']}. {L['says']}\n   {t['id']}  [{t['state']}{', slides exist' if (d/'slides').exists() else ''}]\n   {t['title']}\n   kit: {t['kit']}   folder: {d}\n   last line: {L['follow']}")
        if lane(t) == "trade": b = business(day); print(f"   today's trade: {b['trade']} ({b['name']}, {b['city']}). The cover names the trade and never says SEO.")
        s = t["source"]; print(f"   idea from @{s['by']} ({size(s)}, heat {heat(s)}) {s['url']}")
        for x in t.get("steps", []): print("   -", x)
        if t.get("note"): print("   note:", t["note"])
    covers = [" ".join(load(d / "carousel.json", {})["slides"][0]["title"]).replace("=", "") for d in past(day)[-15:]]
    print("\nCover lines already used, write new ones:", *["\n   - " + c for c in covers])
    left = {l: sum(t.get("state", "ready") == "ready" and lane(t) == l for t in T) for l in LANES}
    print("\nTopics left:", ", ".join(f"{l} {n}" for l, n in left.items()), "| REFILL " + " and ".join(l for l, n in left.items() if n < 4) if min(left.values()) < 4 else "")
    if missing: print("NO TOPIC for slot:", ", ".join(missing)); return 1
    return 0


def skip(i, why):
    T = load(TOPICS, []); t = next((t for t in T if t["id"] == i), None)
    if not t: sys.exit(f"no topic {i}")
    day = t.get("day")
    if t.get("state") == "done": sys.exit(f"{i} is already done")
    d = C / t["folder"] if t.get("folder") else None
    if d and d.exists() and not any(x.is_file() for x in d.rglob("*")): shutil.rmtree(d)
    elif d and d.exists(): (C / "not-used").mkdir(exist_ok=True); shutil.move(str(d), str(C / "not-used" / f"{day}-{i}"))
    t.update(state="skipped", why=why); [t.pop(k, None) for k in ("slot", "folder", "day")]
    save(TOPICS, T)
    return start(day) if day else 0


def pictures(d):
    """The finished files of one post: JPGs, or MP4 clips for slot 4."""
    return sorted(f for f in (d / "slides").glob("[0-9][0-9].*") if f.suffix in (".jpg", ".mp4"))


def sent(t):
    """Delivered already and not touched since: no need to draw it again."""
    d = C / t["folder"]; f = pictures(d)
    return t["state"] == "done" and bool(f) and min(x.stat().st_mtime for x in f) >= max(x.stat().st_mtime for x in (d / "carousel.json", d / "caption.txt") if x.exists())


def check(day):
    T = load(TOPICS, []); mine = sorted([t for t in T if t.get("day") == day and t["state"] in ("doing", "done")], key=lambda t: t["slot"])
    if not mine: print("nothing started for", day); return 1
    ready = [t for t in mine if (C / t["folder"] / "carousel.json").exists()]
    bad = {t["id"]: [] for t in mine}
    for t in mine:
        if t not in ready: bad[t["id"]].append("no carousel.json yet")
    old = [(d, teaches(d)) for d in past(day)]
    for t in ready:
        d = C / t["folder"]; c = load(d / "carousel.json", {}); raw = json.dumps(c.get("slides", []), ensure_ascii=False)
        cap = (d / "caption.txt").read_text(encoding="utf8") if (d / "caption.txt").exists() else ""
        why = bad[t["id"]]
        l = lane(t); fits = TYPES.get(l, ("cover", "screen"))
        if old_look := [n for n, s in enumerate(c.get("slides", []), 1) if s.get("type") not in fits]: why.append(f"slides {old_look} have the wrong look for slot {LANES[l]['slot']}: use {' or '.join(fits)} (kit/slides.py, kit/pack.py)"); continue
        if x := not_viral(t): why.append(x)
        if l == "motion" and not 5 <= len(c["slides"]) <= 12: why.append(f"{len(c['slides'])} slides, slot 4 has 5 to 12")
        slides = c.get("slides", []); cover = " ".join(slides[0]["title"]).replace("=", "") if slides else ""; last = json.dumps(slides[-1], ensure_ascii=False) if slides else ""
        if l != "tools" and (m := re.search(TOOLS, raw + " " + cap, re.I)): why.append(f"promotes a tool that is not ours: {m.group(0)}")
        official = [re.sub(r"^(https?://|www\\.)+", "", x.get("url", "-")).split("/")[0] for x in c.get("facts", [])]
        extra = WORK_HOSTS if l == "work" else "(?:" + WORK_HOSTS + "|" + "|".join(re.escape(h) + "$" for h in official) + ")" if l in NEW else r"$^"
        if l == "tools":  # free and open source only, ours in the list, and the last slide sends people to ours
            tools = c.get("tools", [])
            if len(tools) < 4: why.append("fewer than 4 tools in `tools`")
            for x in tools:
                if not x.get("ours") and not re.match(OPEN, x.get("license", "")): why.append(f"{x.get('name')} has no open source licence noted")
            if not any(x.get("ours") for x in tools): why.append("none of our own tools is in the list")
            if not re.search(OURS, last): why.append("the last slide does not send people to one of our own tools")
            extra = "(?:" + "|".join(re.escape(re.sub(r"^(https?://|www\\.)+", "", x.get("link", "-")).split("/")[0]) for x in tools) + ")$"
        if l == "trade":
            if business(day)["trade"].split()[0] not in cover.lower(): why.append(f"the cover does not name today's trade: {business(day)['trade']}")
            if re.search(r"\bseo\b", cover, re.I): why.append("the cover says SEO. Say what the owner gets instead")
        if l in ("tools", "work", *NEW):  # prices, stars, dates and Google news are looked up the same day
            facts = c.get("facts", [])
            if not facts: why.append("no `facts`: every price, number and news line needs {says, url, checked}")
            for x in facts:
                if x.get("checked") != day or not x.get("url"): why.append(f"not looked up today: {x.get('says', '')[:60]}")
        for u in [s[k] for s in c.get("slides", []) for k in ("link", "url") if s.get(k)] + [w["url"] for s in c.get("slides", []) for w in s.get("windows", []) if w.get("url")] + re.findall(r"(?:https?://|www\.)[^\s)]+", cap):
            h = re.sub(r"^(view-source:|https?://|www\.)+", "", u.strip()).split("/")[0].split("?")[0].lower()
            if not (re.fullmatch(HOSTS, h) or re.fullmatch(extra, h) or re.search(OURS, u)): why.append(f"sends people to {h}: that address is not allowed in this slot")
        if t["source"]["by"].lower() not in cap.lower(): why.append(f"the caption does not credit @{t['source']['by']}")
        if t["source"]["by"].lower() in OWN: why.append("made from Ali's own post")
        if not c.get("proof"): why.append("no proof line: say how each step was really done")
        if l != "single" and LANES[l]["follow"].lower() not in last.lower(): why.append(f"the last slide does not end with '{LANES[l]['follow']}'")
        w = teaches(d)
        for o, v in old + [(C / x["folder"], teaches(C / x["folder"])) for x in ready if x is not t]:
            same = len(w & v) / max(1, min(len(w), len(v)))
            if same > .6: why.append(f"{same:.0%} of what it teaches is already in {o.parent.name}/{o.name}")
        for o, _ in old:
            f = o / "caption.txt"
            if f.exists():
                lines = {x.strip() for x in f.read_text(encoding="utf8").splitlines() if len(x) > 45}
                if len(n := lines & {x.strip() for x in cap.splitlines()}) > 1: why.append(f"{len(n)} caption lines copied from {o.parent.name}/{o.name}")
    ready = [t for t in ready if not any("wrong look" in x for x in bad[t["id"]]) and not sent(t)]
    def draw(t):
        r = subprocess.run([sys.executable, str(HERE / {"motion": "motion.py", "single": "pack.py"}.get(lane(t), "screens.py")), str(C / t["folder"])], capture_output=True, text=True); return t, r
    with ThreadPoolExecutor(3) as ex:
        for t, r in ex.map(draw, ready):
            print(r.stdout.strip() or r.stderr[-1500:])
            if "  FAIL" in r.stdout: bad[t["id"]].append("the drawing has a FAIL (above)")
            elif r.returncode: bad[t["id"]].append("the drawing did not finish")
    shutil.rmtree(HERE / "__pycache__", ignore_errors=True)
    print()
    for t in mine: print(("PASS  " if not bad[t["id"]] else "FAIL  ") + t["id"], *["\n      " + x for x in bad[t["id"]]])
    check.good = [t["id"] for t in mine if not bad[t["id"]]]
    return 0 if len(check.good) == len(LANES) else 1


def deliver(day):
    r = check(day); T = load(TOPICS, []); used = load(USED, {}); good = [t for t in T if t["id"] in getattr(check, "good", [])]
    if not good: print("\nNothing passed, nothing copied."); return 1
    out = OUT / f"carousels_{day}"; print("\nFILES")
    for t in sorted(good, key=lambda t: t["slot"]):
        a, b = C / t["folder"], out / Path(t["folder"]).name
        b.mkdir(parents=True, exist_ok=True); new = {f.name for f in pictures(a)}
        for f in b.glob("[0-9][0-9].*"):  # a slide of ours from an earlier delivery that is not in this version
            if f.suffix in (".jpg", ".mp4") and f.name not in new: f.unlink()
        for f in [*pictures(a), a / "caption.txt"]: shutil.copy2(f, b / f.name); print(b / f.name)
        first = t["state"] != "done"; t["state"] = "done"; used[t["source"]["id"]] = day
        if first:
            with LOG.open("a", encoding="utf8") as l: l.write(f"- {day} {t['id']}: {t['title']} (idea @{t['source']['by']}, {size(t['source'])}, {len(pictures(a))} slides)\n")
    save(TOPICS, T); save(USED, used)
    print(f"\n{len(good)} of {len(LANES)} delivered to {out}")
    return r


def add(f):
    sys.dont_write_bytecode = True; sys.path.insert(0, str(HERE)); from viral import posts
    T, used, P = load(TOPICS, []), load(USED, {}), posts(); n = 0
    for t in load(Path(f), []):
        s = t.setdefault("source", {})
        if p := P.get(str(s.get("id"))): s.update({k: p[k] for k in ("by", "url", "views", "likes", "times", "followers", "saves", "date") if p.get(k) is not None})  # the real numbers, from the search
        miss = [k for k in ("id", "lane", "title", "kind", "kit", "source", "steps") if not t.get(k)] + [k for k in ("id", "by", "url") if not s.get(k)]
        near = next((x["id"] for x in T if lane(x) == t.get("lane") and len(words(x["title"] + " " + " ".join(x["steps"])) & words(t.get("title", "") + " " + " ".join(t.get("steps", [])))) / max(1, len(words(t.get("title", "") + " " + " ".join(t.get("steps", []))))) > .6), None)
        why = ("missing " + ", ".join(miss) if miss else "lane must be one of " + ", ".join(LANES) if t["lane"] not in LANES else "kit must be one of " + ", ".join(KITS) if t["kit"] not in KITS else "same id" if any(x["id"] == t["id"] for x in T)
               else "source already used" if s["id"] in used else "Ali's own post" if s["by"].lower() in OWN else f"too close to {near}" if near else "it is about a tool" if t["lane"] != "tools" and re.search(TOOLS, t["title"] + " ".join(t["steps"]), re.I) else not_viral(t))
        if why: print("no  ", t.get("id"), "-", why); continue
        T.append({**t, "state": "ready"}); n += 1; print("ok  ", t["id"])
    save(TOPICS, T); print(n, "added. Ready:", ", ".join(f"{l} {sum(t['state'] == 'ready' and lane(t) == l for t in T)}" for l in LANES)); return 0


if __name__ == "__main__":
    a = sys.argv[1:]; day = a[1] if len(a) > 1 else dt.date.today().isoformat()
    if a[:1] in (["look"], ["start"], ["check"], ["deliver"]) and re.fullmatch(r"\d{4}-\d\d-\d\d", day): sys.exit({"look": look, "start": start, "check": check, "deliver": deliver}[a[0]](day))
    if a[:1] == ["skip"] and len(a) == 3: sys.exit(skip(a[1], a[2]))
    if a[:1] == ["add"] and len(a) == 2: sys.exit(add(a[1]))
    if a == ["list"]:
        for t in sorted(load(TOPICS, []), key=lambda t: (LANES[lane(t)]["slot"], -heat(t["source"]))): print(f"{lane(t):6} {heat(t['source']):5} {t['state']:8} {t.get('day',''):10} {t['kind']:10} {t['kit']:14} {t['id']} | {t['title']}")
        sys.exit(0)
    sys.exit(__doc__)
