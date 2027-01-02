"""Slot 4: a carousel where every slide moves. (Ali, 2 Jan 2027: "gif format, like the animated pictures on every slide with white tech background")

  ~/.local/share/onetake/.venv/bin/python motion.py FOLDER            renders and checks all slides, about a minute
  ~/.local/share/onetake/.venv/bin/python motion.py FOLDER --look     only the finished picture of every slide (contact.jpg), a few seconds
  ~/.local/share/onetake/.venv/bin/python motion.py FOLDER 3 5        only these slides

Instagram takes no GIF files: every slide is a short silent clip that loops (MP4, 1080x1350, 30 pictures a second). Writes slides/01.mp4 ...,
contact.jpg (every slide finished) and motion.jpg (six moments of every slide, to see that it moves).
The first and the last picture of a clip are the same finished slide, so the loop has no jump and the post looks complete in the profile grid.

carousel.json slides (kit/slides.py writes them: wall, loop; the films come from kit/record.py):
  wall  {"type": "wall", "title": [2 or 3 lines], "tiles": [films], "cols": 2}              the cover: all films play at once. ==yellow==, __red__
  loop  {"type": "loop", "step": "Prompt 2 of 6", "title": "A number that __counts__", "play": film, "from": 0, "to": 5 (seconds of the film),
         "prompt": what to type or paste, [square brackets] = the words to change, shown in blue, "where": "Paste this in claude.ai",
         "get": "You get this slide", "key": "→" (a big key that goes down whenever the film presses a key), "url" or "label": the window's bar, "link": an address beside the badge, "what": one line under the title,
         "tags": [{"n", "do": type|click|get|check, "say", "t": second of the film, "mark": a box from the film, "at": [x, y] on the slide}],
         "follow": the last line of the last slide}
carousel.json itself: "icon": a picture in img/ (or claude, google, apple, chrome) that sits large and pale in the corner.
"""
import base64, html, io, json, re, shutil, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from PIL import Image, ImageChops, ImageStat
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
import carousel as C

A = C.HERE / "assets"; FPS = 30; L, R = 72, 1008; BOTTOM = 1190
INK = {"type": "#1d5fe0", "click": "#d0161d", "get": "#0f7a38", "check": "#1d1d1f"}
PLATES = ["#d0161d", "#1d5fe0", "#f2b705", "#0f7a38", "#1d1d1f"]  # real weight plates: red, blue, yellow, green, black
CSS = """@font-face{font-family:Apple;src:url(file:///System/Library/Fonts/SFNS.ttf);font-weight:100 1000}
*{box-sizing:border-box;margin:0;padding:0}body{width:1080px;height:1350px;overflow:hidden;position:relative;font-family:Apple,sans-serif;color:#1d1d1f;-webkit-font-smoothing:antialiased;background:#fbfaf8 url(GRID) 0 0/1080px 1350px}
.a{position:absolute}em{font-style:normal;color:#d0161d}b{font-weight:800}
.mark{position:absolute;right:-96px;top:-96px;width:400px;height:400px;opacity:.13;object-fit:contain}
h1{font-weight:800;letter-spacing:-.036em;word-spacing:.05em;line-height:1.04;white-space:nowrap}
mark{color:inherit;background:linear-gradient(#ffe14a,#ffe14a) 0 62%/100% 64% no-repeat;padding:0 .08em 0 .04em;margin-left:-.04em;border-radius:6px}
.step{display:inline-block;background:#d0161d;color:#fff;font-weight:800;font-size:31px;letter-spacing:-.004em;padding:8px 22px 10px;border-radius:99px}
.adr{display:inline-flex;align-items:center;height:53px;padding:0 20px;border-radius:14px;background:#fff;font-weight:750;font-size:31px;letter-spacing:-.01em;box-shadow:0 0 0 1.5px rgba(30,45,75,.14),0 6px 14px -6px rgba(30,45,75,.25)}
.what{font-size:36px;line-height:1.24;font-weight:550;color:#3c4048;letter-spacing:-.008em}
.card{position:absolute;left:LEFTpx;width:WIDEpx;background:#fff;border-radius:30px;box-shadow:0 0 0 1.5px rgba(30,45,75,.13),0 2px 5px rgba(30,45,75,.07),0 26px 48px -20px rgba(30,45,75,.30)}
.say{padding:48px 34px 0;font-weight:560;letter-spacing:-.008em;line-height:1.34;position:relative}.say i{font-style:normal;border-radius:0}
.say .s{color:#1d5fe0;font-weight:720}.say.all i{background:#b9d3ff}
.row{display:flex;justify-content:space-between;align-items:center;padding:8px 20px 18px 34px;font-size:27px;font-weight:600;color:#1d5fe0;min-height:74px}
.send{width:58px;height:58px;border-radius:50%;background:#d0161d;display:flex;align-items:center;justify-content:center;flex:none}
.caret{position:absolute;width:4px;border-radius:2px;background:#1d5fe0}
.win{position:absolute;background:#fff;border-radius:22px;overflow:hidden;box-shadow:0 0 0 1.5px rgba(30,45,75,.15),0 3px 6px rgba(30,45,75,.10),0 40px 66px -24px rgba(20,35,65,.46)}
.bar{display:flex;align-items:center;gap:20px;padding:0 20px;height:52px;background:#f3f4f6;border-bottom:1.5px solid rgba(30,45,75,.12);position:relative}
.dots{display:flex;gap:9px;flex:none}.dots i{width:14px;height:14px;border-radius:50%}
.url{flex:1;text-align:center;font-weight:650;font-size:26px;letter-spacing:-.008em;color:#3c4048;padding-right:60px;white-space:nowrap}
.load{position:absolute;left:0;bottom:-2px;height:4px;background:#d0161d;width:100%;transform-origin:0 50%}
.win canvas{display:block;width:100%}.wait{position:absolute;left:50%;width:96px;height:96px;margin-left:-48px;object-fit:contain}
.pill{position:absolute;display:flex;align-items:center;gap:13px;height:62px;border-radius:99px;padding:0 25px 0 8px;color:#fff;font-weight:750;font-size:33px;letter-spacing:-.008em;white-space:nowrap;box-shadow:0 0 0 5px #fff,0 14px 24px -8px rgba(15,25,45,.42);transform-origin:31px 31px}
.pill i{font-style:normal;width:46px;height:46px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;font-weight:850;font-size:31px}
.spot{position:absolute;border:6px solid;border-radius:16px;box-shadow:0 0 0 3px rgba(255,255,255,.9)}
.cur{position:absolute;left:0;top:0;filter:drop-shadow(0 5px 7px rgba(0,0,0,.38))}.cur svg{display:block}.ring{position:absolute;border-radius:50%;border:5px solid #d0161d}
.key{position:absolute;min-width:112px;height:104px;padding:0 26px;border-radius:24px;background:#fff;display:flex;align-items:center;justify-content:center;font-size:54px;font-weight:700;box-shadow:0 0 0 1.5px rgba(30,45,75,.20),0 9px 0 0 #cfd4de,0 9px 0 1.5px rgba(30,45,75,.22),0 30px 34px -12px rgba(15,25,45,.45)}
.foot{position:absolute;left:LEFTpx;width:WIDEpx;top:1244px;height:60px;display:flex;align-items:center;justify-content:space-between;font-size:30px;font-weight:700;letter-spacing:-.01em}
.me{display:flex;align-items:center;gap:15px}.me img{width:56px;height:56px;border-radius:50%}
.tile{position:absolute;border-radius:18px;overflow:hidden;background:#fff;box-shadow:0 0 0 1.5px rgba(30,45,75,.16),0 22px 36px -16px rgba(20,35,65,.45)}.tile canvas{display:block;width:100%;height:100%;object-fit:cover}
.follow{font-size:42px;font-weight:800;letter-spacing:-.016em}
""".replace("LEFT", str(L)).replace("WIDE", str(R - L))

JS = """const X=DATA,F=30,cl=v=>Math.min(1,Math.max(0,v)),seg=(t,a,b)=>b>a?cl((t-a)/(b-a)):+(t>=a),out=u=>1-Math.pow(1-u,4),io=u=>u<.5?8*u**4:1-Math.pow(-2*u+2,4)/2,mix=(a,b,k)=>a+(b-a)*k,$=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const pic=new Map();async function img(p,i){const s=p+String(i+1).padStart(4,'0')+'.jpg';if(pic.has(s))return pic.get(s);const m=new Image();m.src=s;await m.decode();pic.set(s,m);if(pic.size>24)pic.delete(pic.keys().next().value);return m}
async function show(c,p,a,b=null,k=0,op=1){const g=c.getContext('2d');g.globalAlpha=1;g.fillStyle='#fff';g.fillRect(0,0,c.width,c.height);if(op<=0)return;g.globalAlpha=op;g.drawImage(await img(p,a),0,0,c.width,c.height);if(b!==null&&k>0){g.globalAlpha=op*k;g.drawImage(await img(p,b),0,0,c.width,c.height)}}
/* the barbell: one more plate on every slide, and a real lift on the last one */
const P0=$$('.plate');function bell(t,on,lift){const k=out(seg(t,on,on+.45)),off=seg(t,X.reset,X.reset+.2),u=on===null?1:t<X.reset+.2?1-off:k;for(const e of P0)if(+e.dataset.k===X.k){e.style.opacity=u;e.style.transform=`translateX(${(1-u)*46*e.dataset.side}px)`}
 let y=0;if(lift!==null){const v=t-lift;if(v>0&&v<1.5)y=-15*Math.sin(Math.PI*cl(v/1.5))**2}$('.bell').style.transform=`translateY(${y}px)`;return u.toFixed(3)+y.toFixed(1)}
const chars=$$('.say i'),say=$('.say'),caret=$('.caret'),card=$('.card'),box=chars.map(e=>[e.offsetLeft,e.offsetTop,e.offsetWidth,e.offsetHeight]);let last=-1;
function typed(n,all){if(say)say.classList.toggle('all',!!all);if(n!==last){chars.forEach((e,i)=>e.style.visibility=i<n?'visible':'hidden');last=n}}
function at(path,t){let p=path[0].slice(1);for(let i=0;i+1<path.length;i+=2){const [a,x,y]=path[i],[b,u,v]=path[i+1];if(t>=a){const k=io(seg(t,a,b));p=[mix(x,u,k),mix(y,v,k)]}}return p}
function press(x,y,o,clicks,t){const c=$('.cur');if(!c)return'';let s=1,r=0,q=0;for(const k of clicks){const d=t-k;if(d>-.12&&d<.16)s=.84;if(d>=0&&d<.5){r=out(d/.5);q=1-d/.5}}c.style.opacity=o;c.style.transform=`translate(${x}px,${y}px) scale(${s})`;const g=$('.ring');g.style.opacity=q*o;g.style.left=x-52*r+'px';g.style.top=y-52*r+'px';g.style.width=g.style.height=104*r+'px';return [x.toFixed(1),y.toFixed(1),o.toFixed(2),s,r.toFixed(2)].join()}
async function seek(t,peek){t=Math.min(t,X.T);let key='';
 if(X.type==='wall'){const m=X.tiles.map(w=>{const i=(w.best+Math.round(t*F))%w.n,f=w.n-i;return[i,f<=5?(6-f)/6:0]});key=JSON.stringify(m);if(peek)return key;for(let j=0;j<m.length;j++)await show($('#t'+j),X.tiles[j].dir,m[j][0],0,m[j][1]);bell(0,null,null);return key}
 const N=X.to-X.from,c=$('#w'),end=X.to-1;let n=chars.length,all=false,fa=end,fb=null,k=0,op=1,wait=0,load=0;
 if(X.prompt){if(t>=X.reset&&t<X.clear)all=true;if(t>=X.clear)n=Math.round(chars.length*seg(t,X.type0,X.type1));
  if(t>=X.reset&&t<X.play){op=1-seg(t,X.reset,X.clear);load=seg(t,X.click+.05,X.play);wait=seg(t,X.click,X.click+.15)*(1-seg(t,X.play-.08,X.play))}
  if(t>=X.play){fa=Math.min(end,X.from+Math.floor((t-X.play)*F+1e-6));op=out(seg(t,X.play,X.play+.16))}}
 else{if(t>=X.reset&&t<X.play){fb=X.from;k=seg(t,X.reset,X.play)}if(t>=X.play)fa=Math.min(end,X.from+Math.floor((t-X.play)*F+1e-6))}
 const car=X.prompt&&t>=X.clear&&t<X.click+.1,tg=X.tags.map(g=>t<X.reset?1:t<g.t?1-seg(t,X.reset,X.reset+.14):out(seg(t,g.t,g.t+.26)));
 let px=0,py=0,po=0,ck=[];if(X.prompt){const z=[X.sx,X.sy],s=[X.sx-250,X.sy+330];po=seg(t,X.type0+.3,X.type0+.45)*(1-seg(t,X.click+.35,X.click+.6));const k2=io(seg(t,X.type0+.35,X.click-.08));px=mix(s[0],z[0],k2);py=mix(s[1],z[1],k2);ck=[X.click]}
 else if(X.path.length){const q=at(X.path,Math.max(0,t-X.play)+X.from/F);px=q[0];py=q[1];po=seg(t,X.reset,X.play);ck=X.clicks.map(v=>v-X.from/F+X.play)}
 key=[n,all,fa,fb,k.toFixed(2),op.toFixed(2),wait.toFixed(2),load.toFixed(2),car&&(t*2.2%1<.6||t<X.type1),tg.map(v=>v.toFixed(2)),po>0?[px.toFixed(1),py.toFixed(1),po.toFixed(2)]:0,ck.map(v=>Math.abs(t-v)<.5?t:0),X.keys.map(v=>Math.abs(t-v)<.2?t:0),X.lift!==null?cl(t-X.lift)*100|0:0,out(seg(t,X.on,X.on+.45)).toFixed(3),seg(t,X.reset,X.reset+.2).toFixed(2)].join('|');if(peek)return key;
 typed(n,all);if(caret){const i=Math.min(n,chars.length-1),b=box[i];caret.style.left=b[0]+(n>=chars.length?b[2]:0)+2+'px';caret.style.top=b[1]+3+'px';caret.style.height=b[3]-6+'px';caret.style.opacity=car&&(t*2.2%1<.6||t<X.type1)?1:0}
 await show(c,X.dir,fa,fb,k,op);const w=$('.wait');if(w){w.style.opacity=wait*.9;w.style.transform=`rotate(${t*200}deg) scale(${.9+.1*wait})`}const l=$('.load');if(l){l.style.transform=`scaleX(${io(load)})`;l.style.opacity=load>0&&load<1?1:0}
 const s=$('.send');if(s)s.style.transform=`scale(${Math.abs(t-X.click)<.1?.88:1})`;
 X.tags.forEach((g,i)=>{for(const e of $$('.g'+i)){e.style.opacity=tg[i];e.style.transform=e.classList.contains('pill')?`scale(${.9+.1*tg[i]})`:''}});press(px,py,po,ck,t);const K=$('.key');if(K){let d=0;for(const v of X.keys){const u=t-v;if(u>-.07&&u<.17)d=u<0?1+u/.07:u<.08?1:1-(u-.08)/.09}K.style.transform=`translateY(${8*d}px)`;K.style.boxShadow=`0 0 0 1.5px rgba(30,45,75,.20),0 ${9-8*d}px 0 0 #cfd4de,0 ${9-8*d}px 0 1.5px rgba(30,45,75,.22),0 ${30-16*d}px 34px -12px rgba(15,25,45,.45)`}bell(t,X.on,X.lift);return key}"""

FIT = """()=>{const h=document.querySelector('h1');if(h){let s=parseFloat(getComputedStyle(h).fontSize);while(s>46&&h.scrollWidth>WIDE){s-=2;h.style.fontSize=s+'px'}}
const c=document.querySelector('.card');if(c){const p=c.querySelector('.say'),w=document.querySelector('.win').getBoundingClientRect().top,top=parseFloat(c.style.top);let s=parseFloat(p.style.fontSize);while(s>26&&top+c.offsetHeight>w-30){s-=1;p.style.fontSize=s+'px'}c.style.top=top+Math.max(0,(w-26-top-c.offsetHeight)/2)+'px';const t=document.querySelector('.cardtag');if(t)t.style.top=parseFloat(c.style.top)-33+'px';
const b=c.querySelector('.send').getBoundingClientRect();return[b.left+b.width*.52,b.top+b.height*.5,s]}return[0,0,0]}""".replace("WIDE", str(R - L))

CHECK = """()=>{const o=[],bad=(k,m)=>o.push([k,m]),r=e=>e.getBoundingClientRect(),hit=(a,b,g=0)=>a.left<b.right-g&&b.left<a.right-g&&a.top<b.bottom-g&&b.top<a.bottom-g;
for(const e of document.querySelectorAll('h1,.what,.pill,.follow,.foot,.step,.adr,.card,.win,.tile')){const b=r(e);if(b.left<54||b.right>1026||b.top<50||b.bottom>1312)bad('FAIL','too close to the edge: '+(e.innerText||e.className).slice(0,40))}
for(const e of document.querySelectorAll('h1,.what,.pill span,.step,.adr,.say,.row span,.url'))if(parseFloat(getComputedStyle(e).fontSize)<26)bad('FAIL','text under 26px: '+e.innerText.slice(0,40));
const c=document.querySelector('.card'),w=document.querySelector('.win'),t=document.querySelectorAll('.what,h1,.adr,.step');if(c&&w&&hit(r(c),r(w)))bad('FAIL','the prompt card runs into the window: shorten the prompt');for(const e of t)for(const z of[c,w])if(z&&hit(r(e),r(z),2))bad('FAIL','text under a window or card: '+e.innerText.slice(0,40));
const P=[...document.querySelectorAll('.pill')];P.forEach((a,i)=>{P.slice(i+1).forEach(b=>hit(r(a),r(b))&&bad('FAIL','two tags overlap: '+a.innerText+' / '+b.innerText));for(const e of document.querySelectorAll('h1,.what,.say i,.adr'))if(hit(r(a),r(e),3)){bad('FAIL','a tag covers words: '+a.innerText);break}});return o}"""


def uri(p): return Path(p).resolve().as_uri()


def icon(folder, name):
    """The topic's own picture, large and pale in the corner."""
    for f in (folder / "img" / str(name), A / "marks" / f"{name}.svg"):
        if name and f.is_file(): return uri(f)
    return ""


def bell(total, k):
    """Build and lift: a little barbell. Slide 1 is the empty bar, every slide adds a pair of plates."""
    w, mid = 284, 142; s = f'<rect x="4" y="26" width="{w - 8}" height="8" rx="4" fill="#a3a9b4"/><rect x="{mid - 36}" y="25" width="72" height="10" rx="4" fill="#6f7683"/>'
    for i in range(1, k + 1):
        h = max(24, 64 - (i - 1) * 5); x = 38 + (i - 1) * 13.5
        for side in (1, -1): s += f'<rect class="plate" data-k="{i}" data-side="{side}" x="{mid + side * x - (0 if side > 0 else 11.5):.1f}" y="{30 - h / 2:.1f}" width="11.5" height="{h:.1f}" rx="3.5" fill="{PLATES[(i - 1) % 5]}"/>'
    return f'<svg class="bell" width="{w}" height="60" viewBox="0 0 {w} 60" style="overflow:visible">{s}</svg>'


def foot(c, n, total, more):
    a = '<svg width="150" height="40" viewBox="0 0 150 40"><g fill="none" stroke="#d0161d" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"><path d="M51 22C80 14 108 26 142 20"/><path d="M124 6C130 12 136 16 143 20C135 25 129 30 125 35"/></g></svg>' if more else '<span style="width:150px"></span>'
    return f'<div class="foot"><div class="me"><img src="{uri(A / "me.jpg")}"><span>{c.get("handle", "@build_andlift")}</span></div>{bell(total, n - 1)}{a}</div>'


def film(folder, name):
    f = folder / "img" / name / "clip.json"
    if not f.is_file(): raise SystemExit(f"no film img/{name}: record it first (kit/record.py)")
    return json.loads(f.read_text())


def page(folder, c, n):
    """One slide as a web page with seek(t), and its numbers."""
    S = c["slides"]; s = S[n - 1]; total = len(S); notes = []; ic = icon(folder, s.get("icon", c.get("icon"))); X = {"k": n - 1, "tags": [], "path": [], "clicks": [], "keys": [], "lift": None}
    body = f'<img class="mark" src="{ic}">' if ic else ""
    if s["type"] == "wall":
        cols = s.get("cols", 2); g = 18; rows = -(-len(s["tiles"]) // cols); ttl = s["title"]; size = s.get("max", 106); y = s.get("y", 70 + round(size * 1.05 * len(ttl)) + 28); T = s.get("T", 6); X["tiles"] = []
        w = (R - L - g * (cols - 1)) / cols; room = (BOTTOM - y - g * (rows - 1)) / rows
        for i, name in enumerate(s["tiles"]):
            m = film(folder, name); h = min(w * m["h"] / m["w"], room); nn = min(m["n"], T * FPS); best = round(s["best"][name] * FPS) if name in s.get("best", {}) else nn - 12; X["tiles"].append({"dir": uri(folder / "img" / name) + "/", "n": nn, "best": best % nn})
            top = BOTTOM - (rows - i // cols) * h - (rows - 1 - i // cols) * g; cw = round(w * 2); body += f'<div class="tile" style="left:{L + i % cols * (w + g):.1f}px;top:{top:.1f}px;width:{w:.1f}px;height:{h:.1f}px"><canvas id="t{i}" width="{cw}" height="{round(cw * m["h"] / m["w"])}"></canvas></div>'
        body += f'<div class="a" style="left:{L}px;top:70px"><h1 style="font-size:{size}px;line-height:1.05">{"<br>".join(C.rich(t) for t in ttl)}</h1></div>'; X.update(type="wall", T=T, reset=9e9)
        if len(re.sub(r"[*=_]", "", " ".join(ttl)).split()) > 14: notes.append(("FAIL", "the cover has more than 14 words"))
    else:
        m = film(folder, s["play"]); a, z = round(s.get("from", 0) * FPS), min(m["n"], round(s.get("to", 99) * FPS)); ww = s.get("w", R - L); h = ww * m["h"] / m["w"]; x0 = L + (R - L - ww) / 2; k = ww / m["w"]; tail = s.get("hold", 1.3)
        foot_y = BOTTOM - (66 if s.get("follow") else 0); top = foot_y - h - 52; X.update(type="loop", dir=uri(folder / "img" / s["play"]) + "/", **{"from": a, "to": z}); N = (z - a) / FPS; X["reset"] = .8
        ask = s.get("prompt"); body += f'<div class="a" style="left:{L}px;top:64px;display:flex;gap:14px;align-items:center"><div class="step">{html.escape(s["step"])}</div>{f"<span class=adr>{html.escape(s["link"])}</span>" if s.get("link") else ""}</div>'
        body += f'<div class="a" style="left:{L}px;top:130px"><h1 style="font-size:{s.get("max", 82)}px">{C.rich(s["title"])}</h1>{f"<p class=what style=margin-top:12px>{C.rich(s["what"])}</p>" if s.get("what") else ""}</div>'
        bar = s.get("url") or s.get("label", ""); lock = '<svg width="19" height="22" viewBox="0 0 22 26" style="vertical-align:-3px;margin-right:9px"><rect x="1" y="11" width="20" height="14" rx="4" fill="#6f7683"/><path d="M6 12V8a5 5 0 0 1 10 0v4" fill="none" stroke="#6f7683" stroke-width="3"/></svg>' if s.get("url") else ""
        body += f'<div class="win" style="left:{x0}px;top:{top:.1f}px;width:{ww}px"><div class="bar"><div class="dots"><i style="background:#ff5f57"></i><i style="background:#febc2e"></i><i style="background:#28c840"></i></div><div class="url">{lock}{html.escape(bar)}</div><div class="load"></div></div><canvas id="w" width="{round(ww * 2)}" height="{round(h * 2)}"></canvas>{f"<img class=wait src={ic} style=top:{52 + h / 2 - 48:.0f}px>" if ic and ask else ""}</div>'
        if ask:
            plain = re.sub(r"[\[\]]", "", ask); blue, out = False, ""
            for word in re.split(r"( )", ask):  # whole words stay together, every letter can appear on its own
                w = ""
                for ch in word:
                    if ch == "[": blue = True
                    elif ch == "]": blue = False
                    else: w += f'<i{" class=s" if blue else ""}>{html.escape(ch)}</i>'
                out += w if word == " " else f'<span style="white-space:nowrap">{w}</span>'
            size = 58 if len(plain) <= 26 else 44 if len(plain) <= 60 else 34; card = 262 + (46 if s.get("what") else 0); tip = "Blue words: change them to yours" if "[" in ask else ""
            body += f'<div class="card" style="top:{card}px"><div class="say" style="font-size:{size}px">{out}<div class="caret"></div></div><div class="row"><span>{tip}</span><div class="send"><svg width="30" height="30" viewBox="0 0 30 30"><path d="M15 26V5M6 13.5L15 4.5L24 13.5" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg></div></div></div>'
            body += f'<div class="pill cardtag" style="background:{INK["type"]};left:{L + 22}px;top:{card - 33}px"><i style="color:{INK["type"]}">1</i><span>{html.escape(s.get("where", "Paste this"))}</span></div>'
            X.update(prompt=True, clear=1.04, type0=1.12, type1=1.82, click=2.12, play=2.55); X["T"] = X["play"] + N + tail; X["on"] = X["click"]
            if s.get("get"): s.setdefault("tags", []).insert(0, {"n": 2, "do": "get", "say": s["get"], "t": .15, "at": [x0 + 22, top - 7]})
            if len(plain.split()) > 55: notes.append(("FAIL", f"the prompt has {len(plain.split())} words, 55 at most"))
        else:
            X.update(prompt=False, play=1.05, path=[[t, x0 + x * k, top + 52 + y * k] for t, x, y in m["path"]], clicks=[t for t in m["clicks"] if a / FPS <= t <= z / FPS]); X["T"] = X["play"] + N + tail; X["on"] = X["play"] + .2
        X["keys"] = [t - a / FPS + X["play"] for t, _ in m.get("keys", []) if a / FPS <= t <= z / FPS]
        if X["keys"] and s.get("key"): body += f'<div class="key" style="right:{1080 - x0 - ww + 24:.0f}px;top:{foot_y - 128:.0f}px">{html.escape(s["key"])}</div>'
        if s.get("follow"): X["lift"] = X["T"] - 1.9; body += f'<div class="a follow" style="left:{L}px;top:{BOTTOM - 46}px">{C.rich(s["follow"])}</div>'
        spots = pills = ""
        for i, t in enumerate(s.get("tags", [])):
            ink = INK[t["do"]]; X["tags"].append({"t": X["play"] + t.get("t", 0) - (0 if ask else a / FPS)})
            if t.get("mark"): bx, by, bw, bh = m["marks"][t["mark"]]; spots += f'<div class="spot g{i}" style="border-color:{ink};left:{x0 + bx * k - 8:.1f}px;top:{top + 52 + by * k - 8:.1f}px;width:{bw * k + 16:.1f}px;height:{bh * k + 16:.1f}px"></div>'
            pills += f'<div class="pill g{i}" style="background:{ink};left:{t["at"][0]:.0f}px;top:{t["at"][1]:.0f}px"><i style="color:{ink}">{t["n"]}</i><span>{C.rich(t["say"])}</span></div>'
        body += spots + pills + f'<div class="ring"></div><div class="cur"><svg width="58" height="86" viewBox="0 0 68 100"><path d="M3 2V77L21 60L33 90L47 84L35 55H61Z" fill="#111" stroke="#fff" stroke-width="6" stroke-linejoin="round"/></svg></div>'
        words = len(re.sub(r"[*=_]", "", " ".join([s["title"], s.get("what", ""), s.get("follow", ""), s.get("where", "") if ask else ""] + [t["say"] for t in s.get("tags", [])])).split())
        if words > 32: notes.append(("FAIL", f"{words} words besides the prompt, 32 at most"))
        if not 4 <= X["T"] <= 14: notes.append(("FAIL", f"the clip is {X['T']:.1f} s, 4 to 14 is right: choose from and to"))
        if m["w"] * 2 < ww * 1.6: notes.append(("WARN", f"{s['play']} is filmed small, it will look soft"))
    if b := re.search(C.BANNED, json.dumps(s, ensure_ascii=False), re.I): notes.append(("FAIL", f"banned word: {b.group(0)}"))
    X["T"] = round(X["T"] * FPS) / FPS; body += foot(c, n, total, n < total)
    return f'<!doctype html><meta charset=utf8><style>{CSS.replace("GRID", uri(A / "grid.jpg"))}</style><body>{body}</body>', X, notes


def render(job):
    folder, n, look = Path(job[0]), job[1], job[2]; c = json.loads((folder / "carousel.json").read_text(encoding="utf8")); doc, X, notes = page(folder, c, n); f = folder / f".m{n}.html"; f.write_text(doc, encoding="utf8"); total = round(X["T"] * FPS); N = 6
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--allow-file-access-from-files"]); g = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2); g.goto(f.as_uri(), wait_until="load")
        if not g.evaluate("document.fonts.load('800 90px Apple').then(f=>f.length>0)"): notes.append(("FAIL", "Apple's font did not load"))
        g.evaluate("document.fonts.ready"); X["sx"], X["sy"], size = g.evaluate(FIT); g.add_script_tag(content=JS.replace("DATA", json.dumps(X))); g.evaluate("seek(0)"); notes += [tuple(x) for x in g.evaluate(CHECK)]
        eye = g.context.new_cdp_session(g); shot = lambda: base64.b64decode(eye.send("Page.captureScreenshot", {"format": "jpeg", "quality": 97, "optimizeForSpeed": True})["data"]); first = shot(); strip = []
        if not look:
            (folder / "slides").mkdir(exist_ok=True); out = folder / "slides" / f"{n:02d}.mp4"
            e = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(FPS), "-i", "-", "-vf", "scale=1080:1350:flags=lanczos:in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", "15",
                                  "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", "-an", str(out)], stdin=subprocess.PIPE)
            key, data, still, worst, moved = None, first, 0, 0, 0; picks = {round(total * (i + .5) / N) for i in range(N)}
            for i in range(total):
                q = g.evaluate("t=>seek(t,true)", i / FPS)
                if q != key: key = q; g.evaluate("t=>seek(t)", i / FPS); data = shot(); still = 0; moved += 1
                else: still += 1; worst = max(worst, still)
                e.stdin.write(data)
                if i in picks: strip.append(Image.open(io.BytesIO(data)).convert("RGB").resize((324, 405), Image.LANCZOS))
            e.stdin.close()
            if e.wait(): notes.append(("FAIL", "ffmpeg could not write the clip"))
            a, z = (Image.open(io.BytesIO(d)).convert("L").resize((270, 338)) for d in (first, data)); gap = ImageStat.Stat(ImageChops.difference(a, z)).mean[0]
            if gap > (6 if X["type"] == "wall" else 1.2): notes.append(("WARN", f"the last picture is not the first one ({gap:.1f}), the loop jumps"))
            if worst / FPS > 2.6: notes.append(("FAIL", f"nothing moves for {worst / FPS:.1f} s"))
            if moved < total * .25: notes.append(("FAIL", f"it moves only {moved / FPS:.1f} s of {X['T']:.1f} s"))
        b.close()
    f.unlink(); return n, first, strip, notes, X["T"]


def build(folder, only=(), look=False):
    folder = Path(folder).resolve(); c = json.loads((folder / "carousel.json").read_text(encoding="utf8")); S = c["slides"]; todo = [n for n in range(1, len(S) + 1) if not only or n in only]
    if not only and not look: shutil.rmtree(folder / "slides", ignore_errors=True)
    with ProcessPoolExecutor(min(8, len(todo))) as ex: done = list(ex.map(render, [(str(folder), n, look) for n in todo]))
    cols = min(4, len(done)); sheet = Image.new("RGB", (cols * 556 + 16, -(-len(done) // cols) * 691 + 16), "#8b8b8b")
    for i, (n, first, *_) in enumerate(done): sheet.paste(Image.open(io.BytesIO(first)).convert("RGB").resize((540, 675), Image.LANCZOS), (16 + i % cols * 556, 16 + i // cols * 691))
    name = "part-" if only else ""; sheet.save(folder / f"{name}contact.jpg", quality=88)
    if not look:
        m = Image.new("RGB", (6 * 332 + 8, len(done) * 413 + 8), "#8b8b8b")
        for y, d in enumerate(done):
            for x, im in enumerate(d[2]): m.paste(im, (8 + x * 332, 8 + y * 413))
        m.save(folder / f"{name}motion.jpg", quality=86)
    notes = [(n, *x) for n, _, _, ns, _ in done for x in ns] + ([] if only else [(0, *x) for x in C.caption_notes(folder)])
    print("\n".join([f"{folder.name}: {len(done)} moving slides, " + " ".join(f"{d[4]:.1f}s" for d in done)] + [f"  {k}  {'slide ' + str(n) if n else 'post'}: {m}" for n, k, m in notes]))
    return any(k == "FAIL" for _, k, _ in notes)


if __name__ == "__main__":
    a = sys.argv[1:]; look = "--look" in a; a = [x for x in a if x != "--look"]; sys.exit(__doc__) if not a else sys.exit(build(a[0], [int(x) for x in a[1:]], look))
