"""The look of every slideshow: whole app windows, the steps written on the screen itself. (Ali, 25 Dec 2026: "you are cropping the tool
too much and just so much text, but less visual", then about this look: "omg i love this. awesome, save this".)

  ~/.local/share/onetake/.venv/bin/python screens.py FOLDER ...      each holds carousel.json, caption.txt and img/ (kit/slides.py writes the json)

Writes slides/01.jpg ... (2160x2700) and contact.jpg, and checks them. carousel.json slides:
  cover   {"type": "cover", "title": [lines], "wall": [{"src", "icon", "zoom", "icon_bg"}, ...], "cols": 3 or 2} (icon can be left out), or "windows" + "lens" as on a screen slide
  screen  {"type": "screen", "step": "Tool 3 of 6", "title", "what": one line, "icon", "zoom", "was": "Postman Solo, $9 a month" or "says": "We made this one.",
           "link": the address beside the badge when no window shows it, "prompt": the exact words to paste, on a card under the title,
           "side": true = two windows side by side, before and after at the same moment (kit/slides.py: pair), "chip": who does this, beside the badge,
           "tint": "#cdeedd", "windows": [{"src", "url" or "label", "x", "y", "w", "crop"}], "tags": [...], "lens": [...], "pages": [...], "follow": line}
  tags    {"n", "do": type|click|get|check, "say", "at": [x, y] of the tag on the slide, "win": window number, "box": [x,y,w,h] in picture pixels,
           "cur": [across, down] pointer inside the box, "mark": false = no box, "bend": curve of the line}
  lens    a magnifier: {"src", "from": [x, y] middle in picture pixels, "px": picture pixels across, "at": [x, y] middle on the slide, "d": size, "h": height, "do", "win"}
"""
import base64, html, io, json, math, re, shutil, sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
import carousel as C

L, R = 96, 984
INK = {"type": "#1d5fe0", "click": "#d0161d", "get": "#0f7a38", "check": "#1d1d1f"}
CSS = C.CSS + """
.band{position:absolute;left:0;right:0;bottom:0;mix-blend-mode:multiply}
.a{position:absolute}
.ico{width:var(--s);height:var(--s);border-radius:24%;overflow:hidden;background:#fff;box-shadow:0 0 0 1.5px rgba(60,45,25,.10),0 16px 30px -10px rgba(60,45,25,.42);display:flex;align-items:center;justify-content:center;flex:none}
.ico img{width:calc(100%*var(--z,1));flex:none}
.hd{display:flex;gap:28px;align-items:center}
.nm{display:flex;flex-direction:column;align-items:flex-start;gap:12px}
.nm .step,.col .step{margin:0;font-size:34px;padding:7px 22px 9px}
.nm h1{font-size:88px;line-height:1}
.col{display:flex;flex-direction:column;align-items:flex-start}
.col h1{line-height:1;margin-top:18px}
.what2{font-size:42px;line-height:1.24;font-weight:600;color:#1d1d1f;letter-spacing:-.008em}
.price{font-size:38px;line-height:1.3;font-weight:600;color:#665d52}
.price s{text-decoration-color:#d0161d;text-decoration-thickness:5px}
.free{display:inline-block;font-weight:850;color:#1d1d1f;background:#ffe14a;border-radius:10px;padding:0 .3em .04em;margin-left:.1em}
.win{position:absolute;background:#fff;border-radius:24px;overflow:hidden;box-shadow:0 0 0 1.5px rgba(40,30,20,.13),0 3px 6px rgba(60,45,25,.12),0 40px 70px -22px rgba(45,30,15,.50)}
.bar{display:flex;align-items:center;gap:22px;padding:0 24px;height:var(--b);background:#f4f1ec;border-bottom:1.5px solid rgba(40,30,20,.12)}
.dots{display:flex;gap:10px;flex:none}.dots i{width:16px;height:16px;border-radius:50%}
.url{flex:1;background:#fff;border-radius:14px;height:calc(var(--b) - 18px);display:flex;align-items:center;gap:12px;padding:0 18px;font-weight:750;letter-spacing:-.01em;font-size:var(--u);box-shadow:0 0 0 1.5px rgba(40,30,20,.12);white-space:nowrap}
.win img.sh{display:block;width:100%}
.pill{position:absolute;display:flex;align-items:center;gap:14px;height:70px;border-radius:99px;padding:0 28px 0 9px;color:#fff;font-weight:750;font-size:37px;letter-spacing:-.008em;white-space:nowrap;box-shadow:0 0 0 5px #fff,0 16px 26px -8px rgba(20,15,10,.45)}
.pill i{font-style:normal;width:52px;height:52px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;font-weight:850;font-size:35px}
.spot{position:absolute;border:6px solid;border-radius:16px;box-shadow:0 0 0 3px rgba(255,255,255,.9),inset 0 0 0 3px rgba(255,255,255,.55)}
.lens{position:absolute;overflow:hidden;background:#fff;box-shadow:0 0 0 9px #fff,0 0 0 15px var(--c),0 34px 54px -8px rgba(20,15,10,.55)}
.lens img{display:block;width:100%;height:100%}
.page{position:absolute;background:#fff;border-radius:8px;box-shadow:0 0 0 1.5px rgba(40,30,20,.16),0 18px 30px -8px rgba(20,15,10,.45)}
svg.lines{position:absolute;left:0;top:0;overflow:visible;pointer-events:none}
.wrap2 svg.cur{position:absolute;overflow:visible;filter:drop-shadow(0 5px 7px rgba(0,0,0,.4))}
.adr{display:inline-flex;align-items:center;height:56px;padding:0 20px;border-radius:14px;background:#fff;font-weight:750;font-size:34px;letter-spacing:-.01em;box-shadow:0 0 0 1.5px rgba(40,30,20,.14),0 6px 14px -6px rgba(60,45,25,.3)}
.ask{position:absolute;background:#fffefb;border:6px solid #1d5fe0;border-radius:28px;padding:42px 32px 22px;box-shadow:0 0 0 3px rgba(255,255,255,.9),0 26px 44px -20px rgba(45,30,15,.45)}
.ask p{margin:0;font-size:30px;line-height:1.32;font-weight:600;color:#1d1d1f;letter-spacing:-.006em;text-wrap:pretty}
.screen .foot{color:#3f382f}
.follow{font-size:42px;font-weight:800;letter-spacing:-.012em;color:#1d1d1f;white-space:nowrap}
"""


def uri(im, w):
    """Never bigger than the slide can show, so the browser does not shrink a 4x shot badly."""
    if im.width > w * 2: im = im.resize((round(w * 2), round(im.height * w * 2 / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "PNG"); return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def icon(folder, src, size, zoom=1, bg="#fff"):
    return f'<div class="ico" style="--s:{size}px;--z:{zoom};background:{bg}"><img src="{uri(Image.open(folder / "img" / src).convert("RGBA"), size)}"></div>'


def window(folder, w, notes):
    im = Image.open(folder / "img" / w["src"]).convert("RGB"); w["full"] = im
    c = w["crop"] = w.get("crop") or [0, 0, *im.size]; im = im.crop(c); big = w["w"] > 600
    if (c[2] - c[0]) * (c[3] - c[1]) < .8 * w["full"].width * w["full"].height: notes.append(("FAIL", f"{w['src']}: under 80% of the screen is left, show the whole window"))
    w["bar"] = b = w.get("bar", 74 if big else 48); w["k"] = w["w"] / im.width; w["h"] = b + im.height * w["k"]
    if im.width < w["w"]: notes.append(("FAIL", f"{w['src']} is soft: {im.width}px of picture over {w['w']}px of slide"))
    d = "".join(f'<i style="background:{x}"></i>' for x in ("#ff5f57", "#febc2e", "#28c840")) if big else ""
    lock = '<svg width="22" height="26" viewBox="0 0 22 26" style="flex:none"><rect x="1" y="11" width="20" height="14" rx="4" fill="#665d52"/><path d="M6 12V8a5 5 0 0 1 10 0v4" fill="none" stroke="#665d52" stroke-width="3"/></svg>' if big else ""
    return (f'<div class="win" style="left:{w["x"]}px;top:{w["y"]}px;width:{w["w"]}px;{"" if big else "border-radius:18px"}"><div class="bar" style="--b:{b}px;--u:{w.get("u", 38 if big else 26)}px;{"" if big else "padding:0 8px"}">'
            f'{f"<div class=dots>{d}</div>" if d else ""}<div class="url" style="{"" if big else "border-radius:11px;padding:0 14px;height:calc(var(--b) - 14px)"}">{lock if w.get("url") else ""}<span>{html.escape(w.get("url") or w["label"])}</span></div></div><img class="sh" src="{uri(im, w["w"])}"></div>')


def spot(w, box):
    x, y, bw, bh = box; k = w["k"]
    return w["x"] + (x - w["crop"][0]) * k, w["y"] + w["bar"] + (y - w["crop"][1]) * k, bw * k, bh * k


def edge(cx, cy, hw, hh, tx, ty, gap):
    """Where a line from the middle of a box to (tx, ty) leaves the box."""
    dx, dy = tx - cx, ty - cy; t = min(hw / abs(dx) if dx else 9e9, hh / abs(dy) if dy else 9e9); n = math.hypot(dx, dy) or 1
    return cx + dx * t + dx / n * gap, cy + dy * t + dy / n * gap


def line(a, b, ink, bend=.16, head=True):
    (x0, y0), (x1, y1) = a, b; dx, dy = x1 - x0, y1 - y0; n = math.hypot(dx, dy)
    if n < 26: return ""
    cx, cy = (x0 + x1) / 2 - dy * bend, (y0 + y1) / 2 + dx * bend; t = math.atan2(y1 - cy, x1 - cx)
    d = f"M{x0:.1f} {y0:.1f}Q{cx:.1f} {cy:.1f} {x1:.1f} {y1:.1f}"
    if head: d += "".join(f"M{x1:.1f} {y1:.1f}L{x1 - 24 * math.cos(t + s):.1f} {y1 - 24 * math.sin(t + s):.1f}" for s in (.55, -.55))
    return "".join(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>' for c, w in (("#fff", 15), (ink, 7)))


def extras(folder, s, notes):
    """Paper pages and magnifiers."""
    over = spots = lines = ""; W0 = s["windows"]
    for p in s.get("pages", []):
        im = Image.open(folder / "img" / p["src"]).convert("RGB"); over += f'<img class="page" style="left:{p["x"]}px;top:{p["y"]}px;width:{p["w"]}px" src="{uri(im, p["w"])}">'
    for z in s.get("lens", []):
        w = W0[z.get("win", -1)]; im = Image.open(folder / "img" / z.get("src", w["src"])).convert("RGB"); d, h = z["d"], z.get("h", z["d"]); half, hh = z["px"] / 2, z["px"] / 2 * h / d; (fx, fy), (ax, ay) = z["from"], z["at"]
        crop = im.crop((round(fx - half), round(fy - hh), round(fx + half), round(fy + hh)))
        if z["px"] < d * .8: notes.append(("WARN", f"the magnifier is soft: {z['px']}px over {d}px"))
        over += f'<div class="lens" style="--c:{INK[z["do"]]};left:{ax - d / 2}px;top:{ay - h / 2}px;width:{d}px;height:{h}px;border-radius:{"50%" if d == h else "28px"}"><img src="{uri(crop, d)}"></div>'
        if z.get("box"):  # without a box it enlarges its own spot in place
            x, y, bw, bh = spot(w, z["box"]); m = (x + bw / 2, y + bh / 2); spots += f'<div class="spot" style="border-color:{INK[z["do"]]};left:{x - 8:.1f}px;top:{y - 8:.1f}px;width:{bw + 16:.1f}px;height:{bh + 16:.1f}px"></div>'
            lines += line(edge(*m, bw / 2 + 8, bh / 2 + 8, ax, ay, 2), edge(ax, ay, d / 2 * .82, h / 2 * .82, *m, 0), INK[z["do"]], z.get("bend", .12), False)
    return over, spots, lines


def screen(s, n, total, folder, handle):
    notes, two, tags = [], len(s["windows"]) > 1 and not s.get("side"), s["tags"]
    if [t["n"] for t in tags] != list(range(1, len(tags) + 1)) or len(tags) > 4: notes.append(("FAIL", "the steps must count 1, 2, 3 (4 at most)"))
    price = (f'<s>{html.escape(s["was"]).replace("|", "<br>")}</s> ' if s.get("was") else html.escape(s.get("says", "")) + " ") + '<span class="free">Free</span>' if s.get("was") or s.get("says") else ""
    ask, size = s.get("prompt"), 112 if two or s.get("prompt") else 150; ic = icon(folder, s["icon"], size, s.get("zoom", 1), s.get("icon_bg", "#fff")) if s.get("icon") else ""
    step = f'<div class="step">{s["step"]}</div>'; name = html.escape(s["title"]); what = f'<p class="what2">{C.rich(s["what"])}</p>' if s.get("what") else ""; price = f'<p class="price">{price}</p>' if price else ""
    if s.get("chip"): step = f'<div style="display:flex;gap:14px;align-items:center">{step}<span class="adr">{html.escape(s["chip"])}</span></div>'
    if s.get("link"): step = f'<div style="display:flex;gap:14px;align-items:center">{step}<span class="adr">{html.escape(s["link"])}</span>{"<span class='free' style='font-size:34px;padding:4px 14px 6px'>Free</span>" if s.get("free") else ""}</div>'
    if two:
        head = f'<div class="a col" style="left:{L}px;top:78px;width:440px"><div class="hd" style="gap:22px">{ic}{step}</div><h1 style="font-size:{s.get("max", 74)}px">{name}</h1><div style="height:14px"></div>{what}<div style="height:10px"></div>{price}</div>'
    else:
        head = f'<div class="a hd" style="left:{L}px;top:78px">{ic}<div class="nm">{step}<h1 style="font-size:{s.get("max", 72 if ask else 88)}px;white-space:nowrap">{name}</h1></div></div><div class="a" style="left:{L}px;top:252px">{what}<div style="height:4px"></div>{price}</div>'
    if ask:
        head += f'<div class="ask" style="left:{L}px;top:{s.get("ask_y", 280)}px;width:{R - L}px"><p>{html.escape(ask)}</p></div>'
        if len(ask.split()) > 42: notes.append(("FAIL", f"the prompt has {len(ask.split())} words, 42 at most"))
    wins = "".join(window(folder, w, notes) for w in s["windows"]); big = s["windows"][-1]
    band = f'<div class="band" style="top:{s.get("band", big["y"] + 150)}px;background:{s["tint"]}"></div>'
    pills = ""; W0 = s["windows"]; over, spots, lines = extras(folder, s, notes)
    for t in tags:
        ink = INK[t["do"]]; x, y = t["at"]; pw = t["pw"] = 9 + 52 + 14 + len(t["say"]) * 18.6 + 28
        if t.get("box"):
            bx, by, bw, bh = spot(W0[t.get("win", -1)], t["box"]); bx, by, bw, bh = bx - 8, by - 8, bw + 16, bh + 16; m = (bx + bw / 2, by + bh / 2); pc = (x + pw / 2, y + 35)
            if t.get("mark", True): spots += f'<div class="spot" style="border-color:{ink};left:{bx:.1f}px;top:{by:.1f}px;width:{bw:.1f}px;height:{bh:.1f}px"></div>'
            aim = t.get("aim", m); lines += "" if t.get("line") is False else line(edge(*pc, pw / 2, 35, *aim, 4), edge(*m, bw / 2, bh / 2, *pc, 9), ink, t.get("bend", .16))
            if t.get("cur"): over += C.pointer(bx + bw * t["cur"][0], by + bh * t["cur"][1], 86)
        pills += f'<div class="pill" data-n="{t["n"]}" style="background:{ink};left:{x}px;top:{y}px"><i style="color:{ink}">{t["n"]}</i><span>{C.rich(t["say"])}</span></div>'
    words = len(" ".join([s["title"], s.get("what", ""), s.get("was", s.get("says", "")), s.get("follow", "")] + [t["say"] for t in tags]).split())
    if words > 32: notes.append(("FAIL", f"{words} words, 32 at most: let the picture say it"))
    if m := re.search(C.BANNED, json.dumps({k: v for k, v in s.items() if k != "windows"}, ensure_ascii=False), re.I): notes.append(("FAIL", f"banned word: {m.group(0)}"))
    fol = f'<div class="a follow" style="left:{L}px;top:{s.get("follow_y", 1178)}px">{C.rich(s["follow"])}</div>' if s.get("follow") else ""
    return f'<body class="screen">{band}{head}{wins}{fol}<div class="wrap2">{spots}<svg class="lines" width="1080" height="1350">{lines}</svg>{over}{pills}</div>{foot(handle, n < total)}', notes


def foot(handle, more):
    a = '<svg width="104" height="40" viewBox="0 0 104 40"><g fill="none" stroke="#d0161d" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"><path d="M5 22C34 14 62 26 96 20"/><path d="M78 6C84 12 90 16 97 20C89 25 83 30 79 35"/></g></svg>' if more else ""
    return f'<div class="foot" style="left:{L}px;right:{1080 - R}px;bottom:46px"><span>{handle}</span>{a}</div>'


def cover(s, n, total, folder, handle):
    notes, title = [], "<br>".join(C.rich(t) for t in s["title"])
    if len(re.sub(r"[*=_]", "", " ".join(s["title"])).split()) > 14: notes.append(("FAIL", "the cover has more than 14 words"))
    g, cols, b = 24, s.get("cols", 3), ""; w, sh = (R - L - g * (cols - 1)) // cols, .8 if cols == 3 else .62; y0 = s.get("y", 560)
    if s.get("windows"):
        b = "".join(window(folder, x, notes) for x in s["windows"]); over, spots, lines = extras(folder, s, notes); b += f'<div class="wrap2">{spots}<svg class="lines" width="1080" height="1350">{lines}</svg>{over}</div>'
    for i, t in enumerate(s.get("wall", [])):
        x, y = L + i % cols * (w + g), y0 + i // cols * (round(w * sh) + 28 + (78 if t.get("icon") else 26)); im = Image.open(folder / "img" / t["src"]).convert("RGB"); im = im.crop(t.get("crop") or (0, 0, *im.size)); h = round(im.width * sh)
        im = im.crop((0, 0, im.width, min(h, im.height))) if im.height >= h else im.crop(((im.width - round(im.height / sh)) // 2, 0, (im.width + round(im.height / sh)) // 2, im.height))
        b += f'<div class="win" style="left:{x}px;top:{y}px;width:{w}px;border-radius:20px"><div class="bar" style="--b:28px;padding:0 12px"><div class="dots" style="gap:6px">' + "".join(f'<i style="width:10px;height:10px;background:{c}"></i>' for c in ("#ff5f57", "#febc2e", "#28c840")) + f'</div></div><img class="sh" src="{uri(im, w)}"></div>' + (f'<div class="a" style="left:{x + w / 2 - 48}px;top:{y + 206}px">{icon(folder, t["icon"], 96, t.get("zoom", 1), t.get("icon_bg", "#fff"))}</div>' if t.get("icon") else "")
    return f'<body class="cover"><div class="a" style="left:{L}px;top:84px"><h1 style="font-size:{s.get("max", 126)}px;line-height:1.06">{title}</h1></div>{b}{foot(handle, True)}', notes


CHECK = """()=>{const o=[],bad=(k,m)=>o.push([k,m]),P=[...document.querySelectorAll('.pill')],r=e=>e.getBoundingClientRect(),hit=(a,b,g=0)=>a.left<b.right-g&&b.left<a.right-g&&a.top<b.bottom-g&&b.top<a.bottom-g;
for(const e of document.querySelectorAll('h1,.what2,.price,.pill,.follow,.foot span,.step,.adr,.win,.ask,.lens')){const b=r(e);if(b.left<40||b.right>1040||b.top<56||b.bottom>1312)bad('FAIL','too close to the edge: '+(e.innerText||e.className).slice(0,40))}
for(const e of document.querySelectorAll('.what2,.price,.pill span,.step,.adr'))if(parseFloat(getComputedStyle(e).fontSize)<34)bad('FAIL','text under 34px: '+e.innerText);
P.forEach((a,i)=>{P.slice(i+1).forEach(b=>hit(r(a),r(b))&&bad('FAIL','two tags overlap: '+a.innerText+' / '+b.innerText));
 document.querySelectorAll('.lens').forEach(l=>hit(r(a),r(l),14)&&bad('WARN','a tag covers the magnifier: '+a.innerText));
 document.querySelectorAll('.what2,.price,.screen h1,.adr,.ask p').forEach(t=>hit(r(a),r(t),t.closest('.ask')?4:0)&&bad('FAIL','a tag covers the heading: '+a.innerText))});
const c=[...document.querySelectorAll('.col,.nm')].pop();document.querySelectorAll('.win').forEach(w=>document.querySelectorAll('.price,.what2,h1,.follow,.ask p,.adr').forEach(t=>{const g=document.createRange();g.selectNodeContents(t);for(const q of g.getClientRects())if(hit(q,r(w),2))return bad('FAIL','a window covers text: '+t.innerText.slice(0,40))}));
document.querySelectorAll('.url').forEach(u=>r(u.querySelector('span')).right>r(u).right-8&&bad('FAIL','the address is cut: '+u.innerText));return o}"""


def build(folder):
    folder = Path(folder).resolve(); c = json.loads((folder / "carousel.json").read_text(encoding="utf8")); S, out, notes, thumbs = c["slides"], folder / "slides", [], []
    shutil.rmtree(out, ignore_errors=True); out.mkdir(); page = folder / ".slide.html"
    with sync_playwright() as p:
        b = p.chromium.launch(); g = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
        for n, s in enumerate(S, 1):
            doc, ns = (cover if s["type"] == "cover" else screen)(s, n, len(S), folder, c.get("handle", "@build_andlift"))
            page.write_text(f"<!doctype html><meta charset=utf8><style>{CSS}</style>".replace("PAPER", (C.HERE / "assets" / "paper.jpg").as_uri()) + doc, encoding="utf8"); g.goto(page.as_uri(), wait_until="load")
            if not g.evaluate("document.fonts.load('800 90px Apple').then(f=>f.length>0)"): ns.append(("FAIL", "Apple's font did not load"))
            ns += [tuple(x) for x in g.evaluate(CHECK)]; im = Image.open(io.BytesIO(g.screenshot())).convert("RGB"); im.save(out / f"{n:02d}.jpg", quality=92, subsampling=0)
            thumbs.append(im.resize((540, 675), Image.LANCZOS)); notes += [(n, *x) for x in ns]
        b.close()
    page.unlink(missing_ok=True); notes += [(0, *x) for x in C.caption_notes(folder)]
    cols = min(4, len(thumbs)); sheet = Image.new("RGB", (cols * 556 + 16, -(-len(thumbs) // cols) * 691 + 16), "#8b8b8b")
    for i, t in enumerate(thumbs): sheet.paste(t, (16 + i % cols * 556, 16 + i // cols * 691))
    sheet.save(folder / "contact.jpg", quality=88)
    print("\n".join([f"{folder.name}: {len(S)} slides"] + [f"  {k}  {'slide ' + str(n) if n else 'post'}: {m}" for n, k, m in notes]))
    return any(k == "FAIL" for _, k, _ in notes)


if __name__ == "__main__":
    sys.exit(__doc__) if len(sys.argv) < 2 else sys.exit(max(build(f) for f in sys.argv[1:]))
