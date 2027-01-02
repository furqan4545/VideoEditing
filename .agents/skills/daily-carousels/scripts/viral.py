"""Viral slideshows and pictures by other people, found with Monid on TikTok and Instagram (daily.py look prints the day's searches).

  PY=~/.local/share/onetake/.venv/bin/python
  $PY viral.py pull TRANSCRIPT.jsonl   save the outputs of this session's Monid runs (their links are in the session transcript)
  $PY viral.py pull                    the same, from the newest session transcript of this project
  $PY viral.py ideas [N] [LANE]        posts for one slot (tools, trade, work, motion or single), not used or queued yet, most viral first
  $PY viral.py rank                    slideshows about website SEO, most views first
  $PY viral.py sheet ID [ID ...]       every slide of a post on one sheet, to read before recreating it

Reels and other videos are never an idea: we make slideshows and pictures, so we start from slideshows and pictures.
Instagram shows no views. For an account we read, "12x" means: 12 times the likes its pictures usually get. That is the best sign of a viral post.
Everything lands in downloads/carousels/viral/ (not in git).
"""
import io, json, pathlib, re, statistics, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

D = pathlib.Path(__file__).resolve().parents[4] / "downloads" / "carousels" / "viral"
D.mkdir(parents=True, exist_ok=True)


def pull(T):
    s=open(T).read().replace('\\"','"').replace('\\\\"','"')
    for m in re.finditer(r'(https://monid-outputs-store[^"\\ ]+/(01[A-Z0-9]{24})\.json\?[^"\\ ]+)',s):
        f=D/(m.group(2)+'.json')
        if f.exists(): continue
        try: f.write_bytes(urllib.request.urlopen(m.group(1),timeout=40).read()); print('saved',f.name,f.stat().st_size)
        except Exception as x: print('failed',m.group(2),str(x)[:90])


def rank():
    def find(o):
        if isinstance(o,dict):
            if isinstance(o.get('posts'),list): return o['posts']
            for v in o.values():
                r=find(v)
                if r: return r
    seen={}
    for f in D.glob('01*.json'):
        for p in find(json.load(open(f))) or []: p['_ig']='shortcode' in p; seen[p.get('id') or p['shortcode']]=p
    json.dump(seen,open(D/'all.json','w'))
    def ok(p):
        t=((p.get('title') or '')+' '+(p.get('caption') or '')).lower()
        return re.search(r'\bgoogle|website|search console|keyword|backlink|\branking|ahrefs|semrush|chatgpt|on.?page',t) and re.search(r'\bseo\b|#seo|search engine|search console|rank on google|keyword',t)
    rows=[p for p in seen.values() if ok(p)]
    tt=[p for p in rows if not p['_ig'] and len(p.get('images') or [])>=3]; ig=[p for p in rows if p['_ig'] and len(p.get('media') or [])>=3]
    print('TIKTOK',len(tt))
    for p in sorted(tt,key=lambda p:-(p.get('views') or 0))[:45]:
        v=p.get('views') or 0
        print(f"{v:>8,}v {p.get('saves') or 0:>6,}sv {100*(p.get('saves') or 0)/max(v,1):4.1f}% {len(p['images']):>2}i {time.strftime('%b%y',time.gmtime(p.get('createdUtc') or 0))} @{p['author']} ({p.get('authorFollowers') or 0:,}) {p['id']} | {(p.get('title') or '')[:70]} | {' '.join((p.get('caption') or '').split())[:80]}")
    print('IG',len(ig))
    for p in sorted(ig,key=lambda p:-(p.get('likes') or 0))[:30]:
        print(f"{p.get('likes') or 0:>7,}lk {p.get('comments') or 0:>5,}c {len(p['media']):>2}i {time.strftime('%b%y',time.gmtime(p.get('createdUtc') or 0))} @{p['username']} {p['shortcode']} | {' '.join((p.get('caption') or '').split())[:120]}")


def newest():
    """This session's own transcript: the one written to last."""
    root = pathlib.Path(__file__).resolve().parents[4]
    d = pathlib.Path.home() / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(root))
    return str(max(d.glob("*.jsonl"), key=lambda f: f.stat().st_mtime))


NICHE = r"google|\bseo\b|chrome|gmail|\bmac(?:book|os)?\b|iphone|\bclaude\b|chatgpt|gemini|\bai\b|website|web ?design|\bui\b|\bux\b|marketing|small business|excel|sheets|powerpoint|presentation"
WANT = {  # what a post must talk about to be an idea for this slot
    "tools": r"open.?source|github|\brepos?\b|self.?host|free (?:\w+ )?(?:tools?|apps?|software|alternatives?)|replaces? (?:paid|your|\$)",
    "trade": r"\bseo\b|search console|(?:rank|found|customers|business) (?:\w+ ){0,3}(?:on|from|in) google|google (?:maps|business)|small.?business|(?:marketing|website) (?:tips|ideas|concepts|mistakes)",
    "work": r"\bclaude\b|core update|spam update|google (?:just|update|changed|now)|ai overview|chatgpt|\bprompts?\b",
    "motion": NICHE,
    "single": NICHE,
}
SHAPE = {"motion": ("carousel",), "single": ("single",)}  # slot 4 starts from a slideshow, slot 5 from a single picture or a cheat sheet of up to 3


def posts():
    """Every saved post in one shape: TikTok slideshows, Instagram hashtags, and the accounts we read."""
    out = {}
    day = lambda u: time.strftime("%Y-%m-%d", time.gmtime(u)) if u else None
    def walk(o):
        if isinstance(o, dict):
            if o.get("handle") and isinstance(o.get("posts"), list):  # one Instagram account, newest first
                still = [p["likes"] for p in o["posts"] if p.get("mediaType") != "video" and p.get("likes")]; usual = statistics.median(still) if len(still) >= 4 else 0
                for p in o["posts"]:
                    m = re.search(r"/(?:p|reel)/([\w-]+)", p.get("url") or "")
                    if m: out[m[1]] = {"id": m[1], "by": o["handle"].lstrip("@"), "url": p["url"], "text": p.get("text") or "", "shape": {"image": "single", "carousel": "carousel"}.get(p.get("mediaType"), "video"), "likes": p.get("likes"), "views": 20 * (p.get("likes") or 0), "times": round(p["likes"] / usual, 1) if usual and p.get("likes") else None, "date": (p.get("postedAt") or "")[:10] or None, "pics": [p["thumbnailUrl"]] if p.get("thumbnailUrl") else []}
                return
            i = o.get("shortcode") or o.get("id")
            if i and (o.get("caption") or o.get("title")) and ("views" in o or "likes" in o):
                pics = [x["image"] if isinstance(x, dict) else x for x in o.get("images") or []] or [x if isinstance(x, str) else x.get("url") for x in o.get("media") or []]
                shape = "video" if o.get("productType") == "clips" or (not pics and "shortcode" in o) or any(isinstance(x, dict) and x.get("type") == "video" for x in (o.get("media") or [])[:1]) and len(pics) < 2 else "single" if len(pics) <= 3 else "carousel"
                old = out.get(str(i), {}); new = {"id": str(i), "by": o.get("author") or o.get("username") or "", "url": o.get("url"), "text": " ".join(x for x in (o.get("title"), o.get("caption")) if x), "shape": shape, "likes": o.get("likes") if "shortcode" in o else None, "views": o.get("views") or 20 * (o.get("likes") or 0), "followers": o.get("authorFollowers"), "saves": o.get("saves"), "date": day(o.get("createdUtc")), "pics": pics}
                out[str(i)] = {**new, **({"times": old["times"]} if old.get("times") else {})}
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    for f in sorted(D.glob("01*.json")): walk(json.load(open(f)))
    return out


def ideas(n, lane="trade"):
    """Other people's posts for one slot, not used and not queued yet, most viral first."""
    sys.dont_write_bytecode = True; sys.path.insert(0, str(pathlib.Path(__file__).parent)); from daily import heat, WINS
    C = D.parent; gone = set(json.loads((C / "used.json").read_text())) if (C / "used.json").exists() else set()
    if (C / "topics.json").exists(): gone |= {t["source"]["id"] for t in json.loads((C / "topics.json").read_text())}
    rows = []
    for i, p in posts().items():
        t = " ".join(p["text"].split())
        if i in gone or p["by"] == "build_andlift" or p["shape"] == "video" or p["shape"] not in SHAPE.get(lane, ("single", "carousel")) or not re.search(WANT[lane], t, re.I): continue
        if sum(ord(c) < 0x250 or ord(c) > 0x2000 for c in t) < .95 * len(t): continue
        rows.append((heat(p) + (.5 if lane in SHAPE and re.search(WINS, t, re.I) else 0), p, t))
    rows.sort(key=lambda r: -r[0]); print(len(rows), f"posts for {lane}, not used yet (heat = views, views against followers or likes against its usual, saves, how new)")
    for h, p, t in rows[:n]:
        size = f"{p['likes'] or 0:>7,} likes {p.get('times') or '?':>5}x its usual" if p.get("likes") is not None else f"{p['views']:>9,}v {p.get('followers') or 0:>7,}fol {p.get('saves') or 0:>6,}sv"
        print(f"{h:5.2f} {size} {len(p['pics'])}i {p['date']} {p['id']} @{p['by']} {p['url']} | {t[:170]}")


def sheet(ids):
    A=posts()
    def get(a):
        u,f=a
        if f.exists(): return
        try:
            r=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'})
            Image.open(io.BytesIO(urllib.request.urlopen(r,timeout=40).read())).convert('RGB').save(f,quality=92)
        except Exception as x: print('fail',f.name,str(x)[:80])
    jobs=[]; keys=[]
    for k in ids:
        p=A.get(k)
        if not p: print('no',k); continue
        d=D/k; d.mkdir(exist_ok=True); keys.append((k,p))
        jobs+=[(u,d/f'{n:02d}.jpg') for n,u in enumerate(p['pics'],1) if u]
    with ThreadPoolExecutor(16) as e: list(e.map(get,jobs))
    for k,p in keys:
        fs=sorted((D/k).glob('??.jpg')); 
        if not fs: continue
        h=620; ims=[Image.open(f) for f in fs]; ims=[i.resize((int(i.width*h/i.height),h)) for i in ims]
        per=5; rows=[ims[i:i+per] for i in range(0,len(ims),per)]
        W=max(sum(i.width+8 for i in r) for r in rows); S=Image.new('RGB',(W,(h+8)*len(rows)),'white')
        for y,r in enumerate(rows):
            x=0
            for i in r: S.paste(i,(x,y*(h+8))); x+=i.width+8
        S.save(D/f'sheet_{k}.jpg',quality=85); print(k,len(fs),S.size)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["pull"] and len(a) < 3: pull(a[1] if len(a) == 2 else newest())
    elif a[:1] == ["ideas"] and (len(a) < 3 or a[2] in WANT): ideas(int(a[1]) if len(a) > 1 else 40, *a[2:3])
    elif a[:1] == ["rank"]: rank()
    elif a[:1] == ["sheet"] and a[1:]: sheet(a[1:])
    else: sys.exit(__doc__)
