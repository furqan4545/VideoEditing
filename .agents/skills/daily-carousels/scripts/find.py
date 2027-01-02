#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["yt-dlp[default,curl-cffi]"]
# ///
"""Find today's carousel ideas: posts that beat their own creator's normal numbers.

  uv run --script find.py            -> downloads/carousels/<today>/finds.md + finds.json
  uv run --script find.py --use ID   -> mark an idea as used, so it never comes back

Links Ali pasted come first:
  downloads/carousels/inbox.txt      links Ali pasted, one per line (Instagram, TikTok, X, YouTube)
His own videos are never a source (his rule, 24 Dec 2026). Slideshows to recreate come from viral.py.

Public pages only. No login, no key, nothing is posted and no account of Ali's is touched.
"""
import argparse, concurrent.futures as cf, datetime as dt, json, math, re, statistics, sys, time, urllib.parse, urllib.request
from pathlib import Path
import yt_dlp

SKILL = Path(__file__).resolve().parents[1]
REPO = SKILL.parents[2]
OUT = REPO / "downloads" / "carousels"
USED, INBOX = OUT / "used.json", OUT / "inbox.txt"
W = json.loads((SKILL / "watchlist.json").read_text())
NOW = time.time()


class Quiet:
    def debug(self, m): pass
    info = warning = error = debug


def flat(url, n):
    o = {"extract_flat": True, "playlistend": n, "quiet": True, "no_warnings": True, "socket_timeout": 25, "logger": Quiet()}
    with yt_dlp.YoutubeDL(o) as y:
        return [e for e in (y.extract_info(url, download=False).get("entries") or []) if e]


def topic(text):
    t = " " + text.lower() + " "
    if any(w in t for w in W["skip_words"]):
        return 0, ""
    for weight in ("3", "2", "1"):
        for w in W["topics"][weight]:
            if re.search(r"(?<![a-z])" + re.escape(w.strip()) + r"s?(?![a-z])", t):
                return int(weight), w.strip()
    return 0, ""


def english(t):
    words = re.findall(r"[a-z']+", t.lower())
    hits = sum(w in {"the", "to", "and", "your", "you", "is", "this", "of", "a", "for", "in", "with", "how", "my", "it"} for w in words)
    return bool(words) and hits / len(words) > 0.12 and sum(ord(c) > 0x2FF and ord(c) < 0x1F000 and not 0x2000 <= ord(c) <= 0x2BFF for c in t) < 6


def tiktok(handle):
    err = ""
    for wait in (0, 6, 15):
        time.sleep(wait + 0.8)
        try:
            es = flat("https://www.tiktok.com/@" + handle, 25)
            break
        except Exception as x:
            err = str(x)
            if "429" not in err:
                return handle, None, err[:120]
    else:
        return handle, None, err[:120]
    old = [e.get("view_count") or 0 for e in es if NOW - (e.get("timestamp") or 0) > 2 * 86400]
    normal = statistics.median(old or [e.get("view_count") or 0 for e in es]) if es else 0
    rows = []
    for e in es:
        rows.append(dict(id=str(e["id"]), source="tiktok", who="@" + handle, url=e.get("url") or f"https://www.tiktok.com/@{handle}/video/{e['id']}",
                         title=(e.get("description") or e.get("title") or "").strip(), views=e.get("view_count") or 0, normal=round(normal),
                         likes=e.get("like_count") or 0, comments=e.get("comment_count") or 0, shares=e.get("repost_count") or 0,
                         saves=e.get("save_count") or 0, age=round((NOW - (e.get("timestamp") or NOW)) / 86400, 1), secs=e.get("duration")))
    return handle, rows, ""


def youtube(q):
    try:
        es = flat("https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(q) + "&sp=CAMSAggD", 12)
    except Exception as x:
        return "yt: " + q, None, str(x)[:120]
    # no channel median here, so the other videos on the same search this week are the yardstick
    v = [e.get("view_count") or 0 for e in es]
    normal = statistics.median(v) if v else 0
    return "yt: " + q, [dict(id=e["id"], source="youtube", who=e.get("channel") or "", url="https://youtu.be/" + e["id"], title=e.get("title") or "",
                             views=e.get("view_count") or 0, normal=round(normal), likes=0, comments=0, shares=0, saves=0, age=7, secs=e.get("duration")) for e in es], ""


def github(q):
    since = (dt.date.today() - dt.timedelta(days=21)).isoformat()
    u = "https://api.github.com/search/repositories?" + urllib.parse.urlencode(dict(q=f"{q} created:>{since}", sort="stars", per_page=8))
    try:
        items = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "carousel-finder"}), timeout=25))["items"]
    except Exception as x:
        return "github: " + q, None, str(x)[:120]
    return "github: " + q, [dict(id="gh-" + str(i["id"]), source="github", who=i["full_name"], url=i["html_url"], title=(i["description"] or i["name"]), stars=i["stargazers_count"],
                                 views=0, normal=0, likes=0, comments=0, shares=0, saves=0, secs=None,
                                 age=round((NOW - dt.datetime.fromisoformat(i["created_at"].replace("Z", "+00:00")).timestamp()) / 86400, 1)) for i in items if i["stargazers_count"] >= 200], ""


def inbox(url):
    """A link Ali pasted. Instagram photo posts can't be read here, so those are opened in Chrome instead."""
    try:
        with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True, "socket_timeout": 20, "logger": Quiet(), "playlistend": 1}) as y:
            e = y.extract_info(url, download=False)
        t = " ".join((e.get("description") or e.get("title") or "").split())[:170]
        v = e.get("view_count")
        return url, (f"{v:,} views. " if v else "") + t
    except Exception:
        return url, "not readable from here (a photo post or it needs a login): open it in Chrome"


def score(r):
    w, why = topic(r["title"])
    r["topic"], r["times"] = why, round(r["views"] / r["normal"], 1) if r["normal"] else 0
    if not w or not english(r["title"]) or r["age"] > W["max_age_days"]:
        return 0
    if r["source"] == "github":
        return round(w * math.log10(r["stars"]) * 0.8, 2) if r["age"] <= 21 else 0
    if r["views"] < W["min_views"] or r["times"] < 1.5:
        return 0
    keep = (r["saves"] + r["shares"]) / r["views"] if r["views"] else 0     # people keep what teaches: the best sign for a carousel
    r["keep"] = round(100 * keep, 1)
    return round(w * (math.log2(r["times"]) + math.log10(r["views"]) - 3) * (1 + min(keep * 10, 1)) * (1 - 0.04 * min(r["age"], 10)), 2)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--use", nargs="*", help="ids to mark as used")
    a.add_argument("--top", type=int, default=15)
    a = a.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    used = json.loads(USED.read_text()) if USED.exists() else {}
    if a.use:
        used.update({i: dt.date.today().isoformat() for i in a.use})
        USED.write_text(json.dumps(used, indent=1))
        return print("marked as used:", ", ".join(a.use))
    rows, dead = [], []
    with cf.ThreadPoolExecutor(3) as p:
        jobs = [p.submit(tiktok, h) for h in W["tiktok"]] + [p.submit(youtube, q) for q in W["youtube_this_week"]] + [p.submit(github, q) for q in W["github_new"]]
        for j in cf.as_completed(jobs):
            name, r, err = j.result()
            if r is None:
                dead.append((name, err))
            else:
                rows += r
    seen, picks = set(), []
    for r in rows:
        if r["id"] in seen or r["id"] in used:
            continue
        seen.add(r["id"])
        r["score"] = score(r)
        if r["score"] > 0:
            picks.append(r)
    picks.sort(key=lambda r: -r["score"])
    day = OUT / dt.date.today().isoformat()
    day.mkdir(exist_ok=True)
    (day / "finds.json").write_text(json.dumps(picks, indent=1, ensure_ascii=False))
    links = [l.split()[0] for l in INBOX.read_text().splitlines() if l.startswith("http")] if INBOX.exists() else []
    links = [l for l in dict.fromkeys(links) if l not in used]
    with cf.ThreadPoolExecutor(3) as p:
        pasted = list(p.map(inbox, links))
    L = [f"# Finds, {dt.date.today()}", ""]
    if pasted:
        L += ["## Pasted by Ali (do these first)", ""] + [f"- {u}\n   {t}" for u, t in pasted] + [""]
    L += ["## Other people's posts", "", f"{len(rows)} posts read, {len(picks)} beat their creator's normal numbers on our topics.", ""]
    for n, r in enumerate(picks[:a.top], 1):
        big = f"{r['stars']:,} stars" if r["source"] == "github" else f"{r['views']:,} views, {r['times']}x normal, {r.get('keep', 0)}% saved or shared"
        L += [f"{n}. **{r['who']}** ({r['source']}, {r['age']:g} days): {big}", f"   {'(photo post) ' if r['source'] == 'tiktok' and not r['secs'] else ''}{' '.join(r['title'].split())[:170]}", f"   {r['url']}  id `{r['id']}`  score {r['score']}"]
    if dead:
        L += ["", "Could not read today: " + "; ".join(f"{n} ({e})" for n, e in dead)]
    (day / "finds.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    if len(dead) > len(W["tiktok"]) / 2:
        sys.exit("More than half of the sources failed. Check the network or TikTok's rate limit before trusting this list.")


main()
