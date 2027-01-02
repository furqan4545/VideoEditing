"""Slot 5: one single picture with the whole pack inside. (Ali, 2 Jan 2027: "5th carousel should be single picture with detail pack inside it")

  ~/.local/share/onetake/.venv/bin/python pack.py FOLDER      writes slides/01.jpg (2160x2700) and contact.jpg (the picture beside its size in the
                                                               profile grid), and checks it

carousel.json holds one slide (kit/pack.py writes it). Same white tech paper as slot 4. Every picture has "title": [1 to 3 short lines], "sub": one line,
"source": what stands in the black bar, and maybe "hero": "magnifier" or {"src": a cut-out in img/ (kit/object.py), "x", "y", "w"}, the big real object.
Three shapes, so the feed never looks the same two days in a row:
  pack     a list of 20 to 36 things in two columns: "left": [groups], "right": [groups], "box": {"icon": "google", "text": "..."} = a search box on top.
           group = {"name", "rows": [["what to type", "what it does"], ...], "long": true (the meaning on its own line), "kind": "code" | "keys" | "text"}
           [square brackets] = the words people change, shown in blue. Keys are written with spaces: "⌘ ⇧ 4"
  rank     a ranking: "rows": [["name", number, "label on the right", "icon.png"], ...] (10 to 30), "unit": what the number is, "top": how many are red
  screens  do this, get that: "windows": [{"src", "url", "crop", "boxes": [{"box": [x, y, w, h] in picture pixels, "do": type|click|get, "say"}]}] (2, one under the other)
"""
import html, io, json, re, shutil, sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
import carousel as C

A = C.HERE / "assets"; L, R = 54, 1026; TOP, END = 352, 1226
INK = {"type": "#1d5fe0", "click": "#d0161d", "get": "#0f7a38", "check": "#1d1d1f"}
GLASS = {"src": A / "objects" / "magnifier.png", "x": 628, "y": 1224, "r": 329, "size": 1800}  # where the glass is in that picture
CSS = """@font-face{font-family:Apple;src:url(file:///System/Library/Fonts/SFNS.ttf);font-weight:100 1000}@font-face{font-family:Code;src:url(file:///System/Library/Fonts/SFNSMono.ttf);font-weight:100 1000}
*{box-sizing:border-box;margin:0;padding:0}body{width:1080px;height:1350px;overflow:hidden;position:relative;font-family:Apple,sans-serif;color:#1d1d1f;-webkit-font-smoothing:antialiased;background:#fbfaf8 url(GRID) 0 0/1080px 1350px}
.a{position:absolute}em{font-style:normal;color:#d0161d}h1{font-weight:800;letter-spacing:-.038em;word-spacing:.05em;line-height:1;white-space:nowrap}
mark{color:inherit;background:linear-gradient(#ffe14a,#ffe14a) 0 60%/100% 66% no-repeat;padding:0 .08em 0 .04em;margin-left:-.04em;border-radius:6px}
.sub{font-size:33px;line-height:1.22;font-weight:600;color:#3c4048;letter-spacing:-.012em}.sub b{color:#1d5fe0;font-weight:750}
.corner{position:absolute;right:-90px;top:-90px;width:380px;height:380px;opacity:.13;object-fit:contain}
.panel{position:absolute;left:54px;width:972px;background:#fff;border-radius:34px;box-shadow:0 0 0 1.5px rgba(30,45,75,.14),0 3px 6px rgba(30,45,75,.07),0 40px 70px -28px rgba(20,35,65,.40)}
.box{height:88px;display:flex;align-items:center;gap:22px;padding:0 28px;border-bottom:1.5px solid rgba(30,45,75,.12);font-family:Code;font-weight:650;letter-spacing:-.02em;white-space:pre}.box img{width:42px;height:42px;flex:none}.box i{font-style:normal;color:#1d5fe0}
.caret{display:inline-block;width:4px;height:1.1em;background:#1d5fe0;vertical-align:-.18em;margin-left:5px;border-radius:2px}
.col{position:absolute;width:446px}.g+.g{margin-top:16px}.g h2{font-size:28px;font-weight:800;letter-spacing:-.022em;line-height:34px;margin-bottom:5px}
.r{display:flex;justify-content:space-between;align-items:center;gap:12px;border-top:1.5px solid rgba(30,45,75,.10);white-space:nowrap}.r.l{flex-direction:column;align-items:flex-start;justify-content:center;gap:2px;line-height:1.12}
.k{font-family:Code;font-weight:700;letter-spacing:-.035em;white-space:pre;color:#1d1d1f}.k i{font-style:normal;color:#1d5fe0;font-weight:650}.t .k{font-family:Apple;letter-spacing:-.012em}
.m{color:#4a4f59;font-weight:550;letter-spacing:-.012em}.key{display:inline-flex;align-items:center;justify-content:center;min-width:1.72em;height:1.62em;padding:0 .42em;margin-right:.26em;border-radius:.34em;background:#fff;font-family:Apple;font-weight:700;letter-spacing:0;box-shadow:0 0 0 1.5px rgba(30,45,75,.24),0 3px 0 0 #cfd4de,0 3px 0 1.5px rgba(30,45,75,.24)}
.bar{position:absolute;left:54px;width:972px;top:1246px;height:74px;border-radius:24px;background:#1d1d1f;color:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 14px 0 16px;font-size:25px;font-weight:600;letter-spacing:-.01em}
.bar .me{display:flex;align-items:center;gap:15px}.bar img{width:48px;height:48px;border-radius:50%}.bar .f{background:#fff;color:#1d1d1f;border-radius:14px;padding:10px 20px 11px;font-weight:750}
.n{display:flex;align-items:center;gap:14px;border-top:1.5px solid rgba(30,45,75,.10)}.n:first-child{border-top:0}.n u{text-decoration:none;width:38px;text-align:right;color:#6d7380;font-weight:600;font-variant-numeric:tabular-nums}.n img{border-radius:24%;object-fit:cover}.n b{font-weight:720;letter-spacing:-.015em;white-space:nowrap}
.n .line{flex:1;position:relative;height:62%}.n .line i{position:absolute;left:0;top:0;bottom:0;border-radius:7px}.n .v{white-space:nowrap;font-weight:700;color:#3c4048;letter-spacing:-.01em}
.win{position:absolute;left:54px;width:972px;background:#fff;border-radius:22px;overflow:hidden;box-shadow:0 0 0 1.5px rgba(30,45,75,.16),0 30px 50px -24px rgba(20,35,65,.45)}.wb{height:46px;background:#f3f4f6;border-bottom:1.5px solid rgba(30,45,75,.12);display:flex;align-items:center;gap:8px;padding:0 18px;font-weight:650;font-size:24px;color:#3c4048}.wb i{width:13px;height:13px;border-radius:50%}.wb span{margin-left:14px}.win img{display:block;width:100%}
.spot{position:absolute;border:7px solid;border-radius:16px;box-shadow:0 0 0 3px rgba(255,255,255,.9)}.pill{position:absolute;display:flex;align-items:center;gap:12px;height:58px;border-radius:99px;padding:0 24px 0 7px;color:#fff;font-weight:750;font-size:31px;letter-spacing:-.008em;white-space:nowrap;box-shadow:0 0 0 5px #fff,0 14px 24px -8px rgba(15,25,45,.42)}.pill i{font-style:normal;width:44px;height:44px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;font-weight:850;font-size:29px}
"""


def uri(p): return Path(p).resolve().as_uri()
def blue(t): return re.sub(r"\[(.+?)\]", r"<i>\1</i>", html.escape(t, quote=False))
def keys(t): return "".join(f'<span class="key">{html.escape(k)}</span>' for k in t.split())
def icon(folder, n): return next((uri(f) for f in (folder / "img" / str(n), A / "marks" / f"{n}.svg") if n and f.is_file()), "")


def group(g, px, h):
    kind = g.get("kind", "code"); out = f'<div class="g {"t" if kind == "text" else ""}"><h2>{C.rich(g["name"])}</h2>'
    for what, does in g["rows"]: out += f'<div class="r {"l" if g.get("long") else ""}" style="height:{h * (1.42 if g.get("long") else 1):.1f}px;font-size:{px}px"><span class="k">{keys(what) if kind == "keys" else blue(what)}</span><span class="m">{html.escape(does)}</span></div>'
    return out + "</div>"


def body(s, folder, notes):
    """The part under the title, for each of the three shapes."""
    if s["type"] == "pack":
        box = s.get("box"); b = f'<div class="panel" style="top:{TOP}px;height:{END - TOP}px">'; y0 = 88 if box else 0
        if box: row = f'<div class="box" style="font-size:{box.get("size", 44)}px">{f"<img src={icon(folder, box["icon"])}>" if box.get("icon") else ""}<span>{blue(box["text"])}</span><span class="caret"></span></div>'; b += row
        cols = [(24, y0 + 18, s["left"]), (502, y0 + (s.get("drop", 112) if s.get("hero") else 18), s["right"])]; hs = []
        for _, y, gs in cols:  # rows as tall as the room allows, the same in both columns
            units = sum(len(g["rows"]) * (1.42 if g.get("long") else 1) for g in gs); hs.append((END - TOP - y - 20 - 39 * len(gs) - 16 * (len(gs) - 1)) / units)
        h = min(hs + [s.get("row", 46)]); px = s.get("size", min(23, h * .57))
        if h < 33: notes.append(("FAIL", f"rows of {h:.0f} px, people can't read that: take lines out"))
        for (x, y, gs), own in zip(cols, hs): b += f'<div class="col" style="left:{x}px;top:{y}px">' + "".join(group(g, px, min(own, h * 1.12)) for g in gs) + "</div>"
        n = sum(len(g["rows"]) for g in s["left"] + s["right"]); notes += [("FAIL", f"{n} lines, a pack has at least 20")] if n < 20 else []
        said = re.search(r"\d+", " ".join(s["title"] + [s.get("sub", "")]))
        if said and int(said[0]) != n: notes.append(("FAIL", f"the picture says {said[0]}, but there are {n} lines"))
        b += "</div>"
        if s.get("hero") == "magnifier" and box:  # a real magnifier: the words under it are really enlarged
            z = s.get("lens", {}); x, y, r, k = z.get("x", 806), z.get("y", TOP + 44), z.get("r", 118), z.get("k", 1.75); f = r / GLASS["r"]; size = GLASS["size"] * f
            big = f'<div style="position:absolute;left:{L}px;top:{TOP}px;width:{R - L}px;background:#fff">{row.replace("border-bottom", "x")}</div>'
            b += f'<div class="a lens" style="inset:0;clip-path:circle({r + 6}px at {x}px {y}px);background:#fff"><div style="position:absolute;inset:0;transform:scale({k});transform-origin:{x}px {y}px">{big}</div></div><div class="a" style="left:{x - r - 6}px;top:{y - r - 6}px;width:{2 * r + 12}px;height:{2 * r + 12}px;border-radius:50%;box-shadow:inset 0 10px 26px rgba(20,30,50,.30)"></div>'
            b += f'<img class="a" src="{uri(GLASS["src"])}" style="width:{size:.1f}px;left:{x - GLASS["x"] * f:.1f}px;top:{y - GLASS["y"] * f:.1f}px;filter:drop-shadow(0 18px 16px rgba(25,20,10,.34)) drop-shadow(0 3px 3px rgba(25,20,10,.25))">'
        return b
    if s["type"] == "rank":
        rows = s["rows"]; h = (END - TOP - 36) / len(rows); px = min(27, h * .62); most = max(r[1] for r in rows); b = f'<div class="panel" style="top:{TOP}px;height:{END - TOP}px;padding:18px 26px">'
        if not 10 <= len(rows) <= 30: notes.append(("FAIL", f"{len(rows)} rows, a ranking has 10 to 30"))
        w = s.get("names", 330)
        for i, r in enumerate(rows, 1):
            ic = icon(folder, r[3]) if len(r) > 3 else ""; b += f'<div class="n" style="height:{h:.1f}px;font-size:{px:.1f}px"><u>{i}</u>{f"<img src={ic} width={h * .76:.0f} height={h * .76:.0f}>" if ic else ""}<b style="width:{w}px;overflow:hidden">{html.escape(r[0])}</b><div class="line"><i style="width:{max(1.5, 100 * r[1] / most):.1f}%;background:{"#d0161d" if i <= s.get("top", 3) else "#1d1d1f" if i <= 10 else "#9aa1ad"}"></i></div><span class="v" style="min-width:{s.get("values", 110)}px;text-align:right">{html.escape(r[2])}</span></div>'
        return b + "</div>"
    b, n = "", 0; W = s["windows"]; y = TOP - (0 if s.get("sub") else 40); ims = []
    for w in W: im = Image.open(folder / "img" / w["src"]).convert("RGB"); im = im.crop(w["crop"]) if w.get("crop") else im; ims.append(im)
    gap = 20; full = sum(im.height * 972 / im.width for im in ims); k = min(1, (END - y - gap * (len(W) - 1) - 46 * len(W)) / full)
    if k < .85: notes.append(("WARN", f"the windows are only {k:.0%} wide: photograph them flatter, two windows at about 1280x520 each fill the picture"))
    for w, im in zip(W, ims):
        wd = 972 * k; x0 = L + (972 - wd) / 2; h = im.height * wd / im.width; q = wd / im.width; f = folder / "img" / f".pack-{w['src']}"; im.save(f); cx, cy = (w.get("crop") or (0, 0))[:2]
        if im.width < wd * 1.5: notes.append(("WARN", f"{w['src']} is {im.width}px wide, it will look soft"))
        b += f'<div class="win" style="left:{x0:.0f}px;width:{wd:.0f}px;top:{y:.0f}px"><div class="wb"><i style="background:#ff5f57"></i><i style="background:#febc2e"></i><i style="background:#28c840"></i><span>{html.escape(w.get("url", ""))}</span></div><img src="{uri(f)}?{im.width}"></div>'
        for z in w.get("boxes", []):
            n += 1; bx, by, bw, bh = z["box"]; X, Y = x0 + (bx - cx) * q - 9, y + 46 + (by - cy) * q - 9; b += f'<div class="spot" style="border-color:{INK[z["do"]]};left:{X:.0f}px;top:{Y:.0f}px;width:{bw * q + 18:.0f}px;height:{bh * q + 18:.0f}px"></div>'
            at = z.get("at") or [X + 14, Y - 44]; b += f'<div class="pill" style="background:{INK[z["do"]]};left:{at[0]:.0f}px;top:{at[1]:.0f}px"><i style="color:{INK[z["do"]]}">{n}</i><span>{html.escape(z["say"])}</span></div>'
        y += 46 + h + gap
    return b


CHECK = """()=>{const o=[],bad=(k,m)=>o.push([k,m]),r=e=>e.getBoundingClientRect(),hit=(a,b,g=0)=>a.left<b.right-g&&b.left<a.right-g&&a.top<b.bottom-g&&b.top<a.bottom-g;
for(const e of document.querySelectorAll('h1,.sub,.panel,.win,.bar,.pill')){const b=r(e);if(b.left<40||b.right>1040||b.top<40||b.bottom>1326)bad('FAIL','too close to the edge: '+(e.innerText||e.className).slice(0,40))}
for(const e of document.querySelectorAll('.k,.m,.n b,.v,.bar span,.sub,.wb span'))if(parseFloat(getComputedStyle(e).fontSize)<19.5)bad('FAIL','text under 20px: '+e.innerText.slice(0,40));
for(const e of document.querySelectorAll('.r')){const w=[...e.children].reduce((a,c)=>e.classList.contains('l')?Math.max(a,r(c).width):a+r(c).width+6,0);if(w>r(e).width+1)bad('FAIL','this line is too long: '+e.innerText.replace(/\\n/g,' | '))}
for(const e of document.querySelectorAll('.n b'))if(e.scrollWidth>e.clientWidth+1)bad('FAIL','this name is cut: '+e.innerText);
const p=document.querySelector('.panel');if(p)for(const c of document.querySelectorAll('.col'))if(r(c).bottom>r(p).bottom-8)bad('FAIL','a column runs out of the panel');
const g=document.querySelector('img.a');for(const t of document.querySelectorAll('h1,.sub')){const q=document.createRange();q.selectNodeContents(t);for(const b of q.getClientRects()){if(p&&hit(b,r(p),2))bad('FAIL','the title runs into the panel');if(window.GL&&b.right>GL[0]-GL[2]&&b.bottom>GL[1]-GL[2]){const x=Math.max(b.left,Math.min(GL[0],b.right)),y=Math.max(b.top,Math.min(GL[1],b.bottom));if(Math.hypot(x-GL[0],y-GL[1])<GL[2]-4)bad('FAIL','the magnifier covers the title: '+t.innerText.slice(0,30))}}}
return o}"""


def build(folder):
    folder = Path(folder).resolve(); c = json.loads((folder / "carousel.json").read_text(encoding="utf8")); notes = []; s = c["slides"][0]; out = folder / "slides"; shutil.rmtree(out, ignore_errors=True); out.mkdir()
    if len(c["slides"]) != 1: notes.append(("FAIL", "slot 5 is one single picture"))
    size = s.get("max", 108 if len(s["title"]) < 3 else 82); words = len(re.sub(r"[*=_]", "", " ".join(s["title"])).split())
    if words > 12: notes.append(("FAIL", f"the title has {words} words, 12 at most"))
    if m := re.search(C.BANNED, json.dumps(s, ensure_ascii=False), re.I): notes.append(("FAIL", f"banned word: {m.group(0)}"))
    hero = s.get("hero"); ic = icon(folder, c.get("icon")) if hero != "magnifier" else ""; b = f'<img class="corner" src="{ic}">' if ic else ""
    b += f'<div class="a" style="left:{L}px;top:50px"><h1 style="font-size:{size}px">{"<br>".join(C.rich(t) for t in s["title"])}</h1><p class="sub" style="margin-top:15px">{re.sub(r"\[(.+?)\]", r"<b>\1</b>", html.escape(s.get("sub", "")))}</p></div>'
    if isinstance(hero, dict): b += f'<img class="a" src="{uri(folder / "img" / hero["src"])}" style="left:{hero["x"]}px;top:{hero["y"]}px;width:{hero["w"]}px;filter:drop-shadow(0 18px 16px rgba(25,20,10,.30))">'
    b += body(s, folder, notes) + f'<div class="bar"><div class="me"><img src="{uri(A / "me.jpg")}"><span>{html.escape(s["source"])}</span></div><span class="f">Follow {c.get("handle", "@build_andlift")}</span></div>'
    f = folder / ".pack.html"; f.write_text(f'<!doctype html><meta charset=utf8><style>{CSS.replace("GRID", uri(A / "grid.jpg"))}</style><body>{b}</body>', encoding="utf8")
    with sync_playwright() as p:
        br = p.chromium.launch(); g = br.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2); g.goto(f.as_uri(), wait_until="load")
        if not g.evaluate("Promise.all([document.fonts.load('800 90px Apple'),document.fonts.load('700 20px Code')]).then(f=>f.every(x=>x.length>0))"): notes.append(("FAIL", "Apple's font did not load"))
        g.evaluate("document.fonts.ready"); z = s.get("lens", {})
        g.evaluate("w=>{const h=document.querySelector('h1');let s=parseFloat(getComputedStyle(h).fontSize);while(s>50&&Math.max(...[...h.childNodes].map(()=>h.scrollWidth),h.getBoundingClientRect().width)>w){s-=2;h.style.fontSize=s+'px'}}", 640 if hero else R - L)
        if hero == "magnifier": g.evaluate("v=>{window.GL=v}", [z.get("x", 806), z.get("y", TOP + 44), z.get("r", 118) * 1.216])
        notes += [tuple(x) for x in g.evaluate(CHECK)]; im = Image.open(io.BytesIO(g.screenshot())).convert("RGB"); br.close()
    f.unlink(); [x.unlink() for x in (folder / "img").glob(".pack-*")] if (folder / "img").is_dir() else None
    im.save(out / "01.jpg", quality=93, subsampling=0); sheet = Image.new("RGB", (1080 + 48 + 260, 1382), "#8b8b8b"); sheet.paste(im.resize((1080, 1350), Image.LANCZOS), (16, 16)); sheet.paste(im.resize((130 * 2, 325), Image.LANCZOS), (1112, 16)); sheet.paste(im.resize((130, 163), Image.LANCZOS), (1112, 360)); sheet.save(folder / "contact.jpg", quality=90)
    notes += C.caption_notes(folder); print("\n".join([f"{folder.name}: one picture"] + [f"  {k}  {m}" for k, m in notes])); return any(k == "FAIL" for k, _ in notes)


if __name__ == "__main__": sys.exit(__doc__) if len(sys.argv) < 2 else sys.exit(max(build(f) for f in sys.argv[1:]))
