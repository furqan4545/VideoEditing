"""Slides file -> finished carousel, checked.

  PY=~/.local/share/onetake/.venv/bin/python
  $PY carousel.py FOLDER [FOLDER ...]      each FOLDER holds carousel.json, caption.txt and img/

Writes FOLDER/slides/01.jpg ... (2160x2700, ready to upload) and FOLDER/contact.jpg (all slides on one sheet).
The checks print FAIL or WARN per slide; a FAIL ends with exit code 1. carousel.json is described in SKILL.md.
"""
import base64, html, io, json, re, shutil, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parents[1]
W, H, L, R = 1080, 1350, 100, 980
BANNED = r"unfair|freefall|skydiv|game.?chang|unlock|supercharge|elevate|seamless|leverage|delve|save this"

CSS = """
@font-face{font-family:Apple;src:url(file:///System/Library/Fonts/SFNS.ttf);font-weight:100 1000}
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1350px;overflow:hidden;font-family:Apple,sans-serif;color:#1d1d1f;-webkit-font-smoothing:antialiased;background:url(PAPER) 0 0/1080px auto}
.in{position:absolute;left:100px;top:92px;width:880px;height:1130px;display:flex;flex-direction:column;justify-content:center;gap:var(--g,44px)}
h1{font-weight:800;letter-spacing:-.022em;word-spacing:.07em;line-height:1.03;text-wrap:balance;font-size:var(--h,84px)}
.cover h1{color:#d0161d;text-wrap:initial;white-space:nowrap;letter-spacing:-.026em}
h1 em,p em{font-style:normal;color:#d0161d}
p{font-size:43px;line-height:1.34;font-weight:500;color:#37332e;text-wrap:pretty}
p b,li b{font-weight:750;color:#1d1d1f}
mark{color:inherit;background:linear-gradient(#ffe14a,#ffe14a) 0 62%/100% 66% no-repeat;padding:0 .08em;margin:0 -.08em;box-decoration-break:clone;-webkit-box-decoration-break:clone;border-radius:6px}
.cover mark{margin:0;padding:0 .07em 0 .03em}
.txt{display:flex;flex-direction:column;gap:26px}
.pic{position:relative;border-radius:26px;overflow:hidden;box-shadow:0 2px 4px rgba(60,45,25,.10),0 26px 54px -14px rgba(60,45,25,.34);flex:none}
.pic img{display:block;width:100%}
.pic+.pic{margin-top:-14px}
.wrap{position:relative;align-self:center;flex:none}
.wrap svg.ring{position:absolute;overflow:visible;pointer-events:none}
.hl{position:absolute;background:rgba(255,222,50,.62);mix-blend-mode:multiply;border-radius:8px}
.tag{align-self:flex-start;font-size:34px;font-weight:750;letter-spacing:-.005em;color:#fff;background:#1d1d1f;border-radius:14px;padding:9px 20px 11px;margin-bottom:-22px}
.tag.old{background:#d0161d}
.arrow{align-self:center;margin:-12px 0 -20px;height:104px;flex:none}
.sheet{background:#fffefb;border-radius:26px;padding:50px 52px 54px;box-shadow:0 2px 4px rgba(60,45,25,.10),0 26px 54px -14px rgba(60,45,25,.34)}
.sheet p{font-size:var(--p,42px);line-height:1.42;color:#1d1d1f;font-weight:500}
.sheet p+p{margin-top:.62em}
ul{list-style:none;display:flex;flex-direction:column}
li{font-size:41px;line-height:1.32;font-weight:500;color:#37332e;padding:32px 0;border-top:3px solid rgba(70,55,35,.20)}
li:first-child{border-top:0;padding-top:4px}
li b{display:block;font-size:54px;letter-spacing:-.014em;word-spacing:.08em;line-height:1.12;margin-bottom:8px}
.key{font-size:210px;font-weight:850;letter-spacing:-.04em;line-height:.98;color:#d0161d;white-space:nowrap}
.step{align-self:flex-start;font-size:37px;font-weight:800;letter-spacing:-.004em;color:#fff;background:#d0161d;border-radius:99px;padding:9px 26px 11px;margin-bottom:-20px}
kbd{font:inherit;font-weight:750;color:#1d1d1f;background:#fffefb;border-radius:13px;padding:.02em .36em .06em;box-shadow:0 0 0 2px rgba(60,45,25,.16),0 5px 0 -1px rgba(60,45,25,.20);white-space:nowrap}
.chip{font-weight:700;color:#1d1d1f;background:#fffefb;border-radius:11px;padding:.02em .3em .06em;box-shadow:0 0 0 3.5px #2f6fed;white-space:nowrap}
.chip:after{content:"";display:inline-block;width:3.5px;height:.86em;background:#2f6fed;margin-left:.1em;vertical-align:-.1em}
.wrap svg.cur{position:absolute;overflow:visible;pointer-events:none;filter:drop-shadow(0 5px 7px rgba(0,0,0,.34))}
.link{background:#fffefb;border-radius:24px;padding:16px 30px 19px;box-shadow:0 0 0 2px rgba(60,45,25,.16),0 14px 30px -14px rgba(60,45,25,.34)}
.link small{display:block;font-size:34px;font-weight:600;color:#665d52;line-height:1.2}
.link b{display:block;font-size:var(--u,42px);font-weight:750;letter-spacing:-.012em;line-height:1.25}
.link span{white-space:nowrap}
.what{margin-top:-10px}
.blk{display:flex;flex-direction:column;gap:20px}
.blk .wrap{margin-top:20px}
.row{display:flex;gap:20px;align-items:flex-start}
.row i,.num{font-style:normal;font-weight:800;color:#fff;border-radius:50%;display:flex;align-items:center;justify-content:center;flex:none;width:58px;height:58px;font-size:38px;line-height:1}
.row p{line-height:1.25;padding-top:2px}
.row p>b:first-child{font-weight:800}
.row.type p>b:first-child{color:#1d5fe0}.row.click p>b:first-child{color:#d0161d}.row.get p>b:first-child{color:#0f7a38}
.type>i,.num.type{background:#1d5fe0}.click>i,.num.click{background:#d0161d}.get>i,.num.get{background:#0f7a38}
.num{position:absolute;width:62px;height:62px;font-size:41px;box-shadow:0 0 0 5px #fff,0 6px 12px rgba(0,0,0,.28);padding:0}
.box{position:absolute;border:6px solid;border-radius:16px}
.box.type{border-color:#1d5fe0}.box.click{border-color:#d0161d}.box.get{border-color:#0f7a38}
.veil{position:absolute;left:0;top:0;width:100%;height:100%}
.card{background:#fffefb;border-radius:22px;box-shadow:0 0 0 6px #0f7a38;padding:24px 32px 28px;margin:6px}
.card p{color:#1d1d1f;font-weight:700}
.foot{position:absolute;left:100px;right:100px;bottom:58px;display:flex;justify-content:space-between;align-items:center;font-size:31px;font-weight:650;color:#665d52}
"""

FIT = """
([min,max])=>{const i=document.querySelector('.in'),h=i.querySelector('h1'),c=document.body.classList.contains('cover');
 const kids=()=>[...i.children].reduce((s,e)=>{const m=getComputedStyle(e);return s+e.offsetHeight+parseFloat(m.marginTop)+parseFloat(m.marginBottom)},0)+44*(i.children.length-1);
 let s=max;for(;s>min;s-=2){i.style.setProperty('--h',s+'px');if(kids()<=1130&&h.scrollWidth<=880)break}
 i.style.setProperty('--h',s+'px');
 const free=1130-kids();if(free>0)i.style.setProperty('--g',44+Math.min(30,free/Math.max(1,i.children.length-1)/2)+'px');
 return {h:s,free:Math.round(free),over:kids()>1132}}
"""

MEASURE = """
()=>{const out=[];const bad=(k,m)=>out.push([k,m]);
 for(const e of document.querySelectorAll('h1,p,li,.key,.tag,.step,.link b,.link small,.foot span')){const r=document.createRange();r.selectNodeContents(e);
  for(const b of r.getClientRects()){if(b.width<2)continue;if(b.left<94||b.right>986)bad('FAIL',`text leaves the side margin (${Math.round(b.left)}-${Math.round(b.right)}): ${e.innerText.slice(0,40)}`);
   if(b.top<56||b.bottom>1306)bad('FAIL','text too close to the top or bottom: '+e.innerText.slice(0,40))}
  const f=parseFloat(getComputedStyle(e).fontSize);if(f<34&&!e.closest('.foot'))bad('FAIL',`text is ${f}px, the smallest allowed is 34: `+e.innerText.slice(0,40))}
 const box=[...document.querySelectorAll('.txt,.wrap,.sheet,ul,.foot,.key,.tag,.step')].filter(e=>!(e.parentElement.closest('.txt'))).map(e=>[e,e.getBoundingClientRect()]);
 for(let a=0;a<box.length;a++)for(let b=a+1;b<box.length;b++){const p=box[a][1],q=box[b][1];if(p.left<q.right-2&&q.left<p.right-2&&p.top<q.bottom-2&&q.top<p.bottom-2&&!box[a][0].contains(box[b][0]))bad('FAIL','two parts overlap: '+box[a][0].className+' and '+box[b][0].className)}
 return out}
"""


def rich(t):
    t = html.escape(t, quote=False).replace("'", "’")
    t = re.sub(r"\[\[(.+?)\]\]", r"<kbd>\1</kbd>", t)
    t = re.sub(r"\{\{(.+?)\}\}", r'<span class="chip">\1</span>', t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"==(.+?)==", r"<mark>\1</mark>", t)
    return re.sub(r"__(.+?)__", r"<em>\1</em>", t).replace("\n", "<br>")


def ring(x, y, w, h, seed):
    """One loose pen loop round a box, slightly open, the way a hand draws it."""
    rng = np.random.default_rng(seed)
    a = np.radians(np.linspace(-205, 172, 90))
    grow = np.linspace(1.0, 1.045, 90) + .006 * np.sin(a * 2 + rng.uniform(0, 6))
    pw, ph = w / 2 + 20, h / 2 + 17
    n = 2 / 3.2
    px = w / 2 + np.sign(np.cos(a)) * np.abs(np.cos(a)) ** n * pw * grow
    py = h / 2 + np.sign(np.sin(a)) * np.abs(np.sin(a)) ** n * ph * grow
    d = "M" + " L".join(f"{i:.1f} {j:.1f}" for i, j in zip(px, py))
    return f'<svg class="ring" style="left:{x}px;top:{y}px" width="{w}" height="{h}"><path d="{d}" fill="none" stroke="#d0161d" stroke-width="7.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def pointer(x, y, size=92):
    """The mouse pointer, its tip exactly on the spot to click."""
    return f'<svg class="cur" style="left:{x:.1f}px;top:{y:.1f}px" width="{size*.68:.0f}" height="{size}" viewBox="0 0 68 100"><path d="M3 2V77L21 60L33 90L47 84L35 55H61Z" fill="#111" stroke="#fff" stroke-width="6" stroke-linejoin="round"/></svg>'


ARROW = '<svg class="arrow" viewBox="0 0 90 120"><g fill="none" stroke="#d0161d" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"><path d="M48 6C36 34 56 62 45 108"/><path d="M20 84C30 92 38 100 45 111C52 98 60 90 72 82"/></g></svg>'


def marked(p, x0, y0, k, width, height):
    """Guide the eyes: fade the screen, keep the marked spots bright, put the row's own number on each one."""
    M = [(m, (m["box"][0] - x0) * k - 8, (m["box"][1] - y0) * k - 8, m["box"][2] * k + 16, m["box"][3] * k + 16) for m in p.get("marks", [])]
    if not M:
        return "", ""
    veil = ""
    if p.get("dim", True):
        holes = "".join(f"M{x+16:.1f} {y:.1f}h{w-32:.1f}a16 16 0 0 1 16 16v{h-32:.1f}a16 16 0 0 1 -16 16h{32-w:.1f}a16 16 0 0 1 -16 -16v{32-h:.1f}a16 16 0 0 1 16 -16z" for _, x, y, w, h in M)
        veil = f'<svg class="veil" viewBox="0 0 {width} {height:.1f}"><path fill="#efeadd" fill-opacity=".66" fill-rule="evenodd" d="M0 0H{width}V{height:.1f}H0z{holes}"/></svg>'
    over, side = "", (880 - width) / 2
    for m, x, y, w, h in M:
        x, y, r, b = max(x, 0), max(y, 0), min(x + w, width), min(y + h, height)
        over += f'<div class="box {m["do"]}" style="left:{x:.1f}px;top:{y:.1f}px;width:{r-x:.1f}px;height:{b-y:.1f}px"></div>'
    for m, x, y, w, h in M:
        if m["do"] == "click" and m.get("cursor", True):
            u, v = m.get("cur", (min(.86, 1 - 26 / w), .62))
            over += pointer(x + w * u, y + h * v, 84)
        if m.get("n"):
            # at = [across, down] of the box. A typed field gets it inside its empty right end, never on the label
            u, v = m.get("at") or {"type": (1 - 48 / w, .5), "click": (0, 0), "get": (1, 0)}[m["do"]]
            cx, cy = min(max(x + w * u, 31 - side), width + side - 31), max(y + h * v, 0)
            over += f'<div class="num {m["do"]}" style="left:{cx-31:.1f}px;top:{cy-31:.1f}px">{m["n"]}</div>'
    return veil, over


def picture(p, folder, notes, seed, scale=1):
    im = Image.open(folder / p["src"]).convert("RGB")
    x0, y0, x1, y1 = p.get("crop") or (0, 0, *im.size)
    if x0 < 0 or y0 < 0 or x1 > im.width or y1 > im.height:
        notes.append(("FAIL", f"{p['src']}: the crop goes past the edge of the picture ({im.width}x{im.height}), that part turns black"))
    im = im.crop((x0, y0, x1, y1))
    if p.get("pad"):  # breathing room in the picture's own edge colour: [left, top, right, bottom]
        l, t, r, b = p["pad"]
        e = np.asarray(im)
        tone = tuple(int(v) for v in np.median(np.concatenate([e[0], e[-1], e[:, 0], e[:, -1]]), axis=0))
        big = Image.new("RGB", (im.width + l + r, im.height + t + b), tone)
        big.paste(im, (l, t))
        im, x0, y0 = big, x0 - l, y0 - t
    width = round(p.get("width", 880) * scale)
    if width > 880:
        notes.append(("FAIL", f"{p['src']} is {width}px wide, the most is 880"))
    sharp = im.width / width
    if sharp < 1:
        notes.append(("FAIL" if sharp < .8 else "WARN", f"{p['src']} is soft: {im.width}px of picture over {width}px of slide. Capture it bigger or crop wider"))
    a = np.asarray(Image.open(folder / p["src"]).convert("L").crop(tuple(p.get("crop") or (0, 0, *Image.open(folder / p["src"]).size))), dtype=float)
    for side, strip in (("left", a[:, :3]), ("right", a[:, -3:]), ("top", a[:3, :].T), ("bottom", a[-3:, :].T)):
        jump = np.abs(np.diff(strip.mean(1))) > 45
        if jump.sum() >= 4 and side not in p.get("cut_ok", []):
            notes.append(("FAIL", f"{p['src']}: something is cut at the {side} edge of the crop (list the side in cut_ok only if it is a photo or a background)"))
    buf = io.BytesIO()
    im.save(buf, "PNG")
    k = width / im.width
    out = f'<div class="wrap" style="width:{width}px"><div class="pic"><img src="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}">'
    for m in p.get("hl", []):
        out += f'<i class="hl" style="left:{(m[0]-x0)*k:.1f}px;top:{(m[1]-y0)*k:.1f}px;width:{m[2]*k:.1f}px;height:{m[3]*k:.1f}px"></i>'
    veil, over = marked(p, x0, y0, k, width, im.height * k)
    out += veil + "</div>" + over
    for n, m in enumerate(p.get("ring", [])):
        out += ring((m[0] - x0) * k, (m[1] - y0) * k, m[2] * k, m[3] * k, seed + n)
    for m in p.get("click", []):
        out += pointer((m[0] - x0) * k, (m[1] - y0) * k)
    return out + "</div>"


KINDS = {"type": ("Type", "type"), "press": ("Press", "type"), "paste": ("Paste", "type"), "click": ("Click", "click"), "get": ("You get", "get")}


def teaches(s):
    """Ali, 25 Dec 2026: guide the eyes. Numbered actions, blue = you type, red = you click, green = you get,
    and the same number in the same colour on the exact spot of the screenshot."""
    out, flow = [], s.get("flow", [])
    rows = [r for b in flow for r in b["rows"]]
    spots = {(m.get("n"), m["do"]) for b in flow for m in (b.get("pic") or {}).get("marks", [])}
    if not s.get("step"):
        out.append(("FAIL", "no step or tool number on the slide"))
    if not rows:
        return out + [("FAIL", "no numbered actions (flow): the reader can't see what is step 1 and what is step 2")]
    if len(rows) > 4:
        out.append(("FAIL", f"{len(rows)} actions on one slide, split it (4 at most)"))
    if [r[0] for r in rows] != list(range(rows[0][0], rows[0][0] + len(rows))):
        out.append(("FAIL", "the numbers don't count up"))
    for n, kind, _ in rows:
        if kind != "get" and (n, KINDS[kind][1]) not in spots:
            out.append(("FAIL", f"action {n} ({kind}) has no mark with its number on a screenshot"))
    return out


def slide(s, n, total, folder, handle, scale=1):
    notes, kind, b = [], s.get("type", "show"), ""
    if kind != "cover":
        notes += teaches(s)
    if s.get("step"):
        b += f'<div class="step">{rich(str(s["step"]) if not isinstance(s["step"], int) else "Step " + str(s["step"]))}</div>'
    title = "<br>".join(rich(t) for t in s["title"]) if isinstance(s.get("title"), list) else rich(s.get("title", ""))
    text = "".join(f"<p>{rich(t)}</p>" for t in ([s["text"]] if isinstance(s.get("text"), str) else s.get("text", [])))
    if kind == "ask":
        b += f'<div class="txt"><h1>{title}</h1></div><div class="key">{rich(s["key"])}</div>{f"<div class=txt>{text}</div>" if text else ""}'
    else:
        what = f'<p class="what">{rich(s["what"])}</p>' if s.get("what") else ""
        b += f'<div class="txt"><h1>{title}</h1>{what}{text}</div>'
    if s.get("link"):
        b += f'<div class="link"><small>{rich(s.get("link_says", "Open this link"))}</small><b style="--u:{min(42, 1480 / len(s["link"])) if len(s["link"]) < 44 else 42:.1f}px">{"<wbr>".join(f"<span>{html.escape(x)}</span>" for x in re.findall(r"[^/]+/?", s["link"]))}</b></div>'
    for i, k in enumerate(s.get("flow", [])):
        b += '<div class="blk">' + "".join(f'<div class="row {KINDS[d][1]}"><i>{q}</i><p><b>{KINDS[d][0]}</b> {rich(w)}</p></div>' for q, d, w in k["rows"])
        if k.get("card"):
            b += f'<div class="card"><p>{rich(k["card"])}</p></div>'
        if k.get("pic"):
            b += picture(k["pic"], folder, notes, n * 10 + i, scale)
        b += "</div>"
    if s.get("prompt"):
        b += '<div class="sheet">' + "".join(f"<p>{rich(t)}</p>" for t in s["prompt"]) + "</div>"
    if s.get("list"):
        b += "<ul>" + "".join(f"<li><b>{rich(t)}</b>{rich(d)}</li>" for t, d in s["list"]) + "</ul>"
    for i, p in enumerate(s.get("pics", [])):
        if i and s.get("arrow"):
            b += ARROW
        if p.get("tag"):
            b += f'<div class="tag {"old" if p.get("old") else ""}">{rich(p["tag"])}</div>'
        b += picture(p, folder, notes, n * 10 + i, scale)
    if s.get("after"):
        b += '<div class="txt">' + "".join(f"<p>{rich(t)}</p>" for t in ([s["after"]] if isinstance(s["after"], str) else s["after"])) + "</div>"
    words = len(re.sub(r"[*=_\[\]{}]", "", " ".join([" ".join(s["title"]) if isinstance(s.get("title"), list) else s.get("title", ""), " ".join([s["text"]] if isinstance(s.get("text"), str) else s.get("text", [])), " ".join([s["after"]] if isinstance(s.get("after"), str) else s.get("after", [])), " ".join(a + " " + c for a, c in s.get("list", [])), s.get("what", ""), " ".join(r[2] for k in s.get("flow", []) for r in k["rows"])])).split())
    if words > 48:
        notes.append(("WARN", f"{words} words, aim for 48 or fewer"))
    if kind == "cover" and words > 14:
        notes.append(("FAIL", f"the cover has {words} words, the most is 14"))
    if len(" ".join(s.get("prompt", [])).split()) > 85:
        notes.append(("WARN", "the prompt is over 85 words, nobody can read it on a phone"))
    if m := re.search(BANNED, json.dumps(s, ensure_ascii=False), re.I):
        notes.append(("FAIL", f"banned word: {m.group(0)}"))
    foot = f'<div class="foot"><span>{handle}</span>' + ('<svg width="104" height="40" viewBox="0 0 104 40"><g fill="none" stroke="#d0161d" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"><path d="M5 22C34 14 62 26 96 20"/><path d="M78 6C84 12 90 16 97 20C89 25 83 30 79 35"/></g></svg>' if n < total else "") + "</div>"
    return f'<!doctype html><meta charset=utf8><style>{CSS}</style><body class="{kind}"><div class="in">{b}</div>{foot}', notes


def caption_notes(folder):
    f, out = folder / "caption.txt", []
    if not f.exists():
        return [("FAIL", "caption.txt is missing")]
    t = f.read_text().strip()
    if len(t) > 2200:
        out.append(("FAIL", f"caption is {len(t)} characters, Instagram stops at 2,200"))
    elif len(t) < 1650:
        out.append(("WARN", f"caption is {len(t)} characters, Ali's are 1,700 to 2,000"))
    if (n := len(re.findall(r"#\w+", t))) > 7:
        out.append(("WARN", f"{n} hashtags, use 7"))
    if m := re.search(BANNED, t, re.I):
        out.append(("FAIL", f"banned word in the caption: {m.group(0)}"))
    return out


def build(folder):
    folder = Path(folder).resolve()
    c = json.loads((folder / "carousel.json").read_text())
    S, out, notes = c["slides"], folder / "slides", []
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir()
    if not 5 <= len(S) <= 20:
        notes.append((0, "FAIL", f"{len(S)} slides, Instagram takes 20 at most"))
    seen = set()
    for n, s in enumerate(S, 1):
        if str(s.get("step", "")).startswith("Tool") and s["step"] not in seen and not s.get("link"):
            notes.append((n, "FAIL", "a new tool without its link: people can't find it"))
        seen.add(s.get("step"))
    thumbs, page = [], folder / ".slide.html"
    with sync_playwright() as p:
        b = p.chromium.launch()
        g = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
        for n, s in enumerate(S, 1):
            cover = s.get("type") == "cover"
            for scale in (1, .94, .88, .82, .76, .7, .64, .58):  # smaller pictures until the slide fits
                doc, ns = slide(s, n, len(S), folder, c.get("handle", "@build_andlift"), scale)
                page.write_text(doc.replace("PAPER", (HERE / "assets" / "paper.jpg").as_uri()), encoding="utf8")
                g.goto(page.as_uri(), wait_until="load")
                font = g.evaluate("document.fonts.load('800 90px Apple').then(f=>f.length>0)")
                fit = g.evaluate(FIT, [92 if cover else 72, 156 if cover else s.get("max", 92)])
                if not fit["over"]:
                    break
            if not font:
                ns.append(("FAIL", "Apple's font did not load, the slide is in a fallback font"))
            ns += [tuple(x) for x in g.evaluate(MEASURE)]
            if fit["over"]:
                ns.append(("FAIL", "too much on this slide, it does not fit"))
            elif scale < .7:
                ns.append(("WARN", f"the pictures shrank to {scale:.0%} to fit, split the slide"))
            if fit["free"] > 330:
                ns.append(("WARN", f"{fit['free']}px of empty paper, make the picture taller or say more"))
            im = Image.open(io.BytesIO(g.screenshot())).convert("RGB")
            im.save(out / f"{n:02d}.jpg", quality=92, subsampling=0)
            thumbs.append(im.resize((540, 675), Image.LANCZOS))
            notes += [(n, *x) for x in ns]
        b.close()
    page.unlink(missing_ok=True)
    notes += [(0, *x) for x in caption_notes(folder)]
    cols = min(4, len(thumbs))
    sheet = Image.new("RGB", (cols * 556 + 16, -(-len(thumbs) // cols) * 691 + 16), "#8b8b8b")
    for i, t in enumerate(thumbs):
        sheet.paste(t, (16 + i % cols * 556, 16 + i // cols * 691))
    sheet.save(folder / "contact.jpg", quality=88)
    head = f"{folder.name}: {len(S)} slides"
    return "\n".join([head] + [f"  {k}  {'slide ' + str(n) if n else 'post'}: {m}" for n, k, m in notes] or [head]), any(k == "FAIL" for _, k, _ in notes)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(build, sys.argv[1:]))
    print("\n".join(r[0] for r in res))
    sys.exit(1 if any(r[1] for r in res) else 0)
