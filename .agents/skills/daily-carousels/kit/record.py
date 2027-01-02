"""Slot 4: film a real page, sharp and smooth, so it can move inside a slide. Keep it in the topic's folder as capture.py:

  import sys; sys.path.insert(0, "<skill>/kit"); from record import Film
  with Film("<folder>") as f:
      f.page("chart", html=ANSWER, seconds=5)                       # a page that moves by itself: every frame of it
      with f.clip("search", "https://example.com", w=900, h=560) as c:   # a page you use: every step of it
          c.type(c.g.locator("input"), "cake"); c.click(c.g.locator("button")); c.hold(1.2); c.scroll(600); c.mark("price", c.g.locator(".price"))

Time is stopped and moved by hand, one frame after the other, so nothing stutters and no frame is lost, however slow the Mac is.
Frames land in img/<name>/0001.jpg ... with img/<name>/clip.json (length, pointer path, clicks, marked boxes). motion.py plays them.
Never fake a screen: film the real page, or the real answer, and change nothing in it.
"""
import base64, json, pathlib, shutil, sys
from playwright.sync_api import sync_playwright

FPS = 30
# One clock for the whole page: timers, Date, requestAnimationFrame, CSS animations and transitions, SVG animations.
CLOCK = """(()=>{const raf=window.requestAnimationFrame.bind(window),T0=Date.now(),D=Date;let now=0,id=1,q=new Map(),f=new Map();
performance.now=()=>now;window.Date=class extends D{constructor(...a){a.length?super(...a):super(T0+now)}static now(){return T0+now}};
window.setTimeout=(c,d=0,...a)=>{q.set(++id,{c,at:now+Math.max(0,+d||0),a});return id};window.setInterval=(c,d=0,...a)=>{q.set(++id,{c,at:now+Math.max(1,+d||1),a,every:Math.max(1,+d||1)});return id};
window.clearTimeout=window.clearInterval=i=>{q.delete(i)};window.requestAnimationFrame=c=>{f.set(++id,c);return id};window.cancelAnimationFrame=i=>{f.delete(i)};
const run=(c,a)=>{try{typeof c==='function'?c(...a):(0,eval)(c)}catch(e){console.error(e)}};
window.__tick=async ms=>{const kids=[...document.querySelectorAll('iframe')].map(f=>{try{return f.contentWindow.__tick&&f.contentWindow.__tick(ms)}catch(e){}}),end=now+ms;for(let n=0;n<5000;n++){let b=null,k=0;for(const [i,t] of q)if(t.at<=end&&(!b||t.at<b.at)){b=t;k=i}if(!b)break;now=Math.max(now,b.at);b.every?b.at+=b.every:q.delete(k);run(b.c,b.a);await null}
 now=end;const g=[...f.values()];f.clear();for(const c of g)run(c,[now]);await null;
 const L=()=>{for(const a of document.getAnimations()){if(a.__s===undefined){a.__s=now;a.__c=+a.currentTime||0;a.__r=a.playState!=='paused';if(a.__r)a.pause()}else if(!a.__r)continue;if(!a.__r)continue;const t=a.__c+(now-a.__s)*(a.playbackRate||1),e=a.effect?a.effect.getComputedTiming().endTime:0;if(t>=e&&isFinite(e)){if(!a.__e){a.__e=1;a.finish()}}else a.currentTime=t}};
 document.body&&getComputedStyle(document.body).opacity;L();await new Promise(r=>raf(r));L();for(const s of document.querySelectorAll('svg'))try{s.pauseAnimations();s.setCurrentTime(now/1000)}catch(e){}
 await Promise.all(kids)}})()"""


class Clip:
    """One page that is used: types, clicks, scrolls. The pointer itself is drawn later, big and sharp, by motion.py."""
    def __init__(self, film, name, url, w, h, scale):
        self.film, self.name, self.size = film, name, (w, h); self.d = film.out / name; shutil.rmtree(self.d, ignore_errors=True); self.d.mkdir(parents=True)
        self.n, self.scale, self.path, self.clicks, self.keys, self.marks, self.at = 0, scale, [], [], [], {}, (w * .62, h * .72)
        self.cx = film.b.new_context(viewport={"width": w, "height": h}, device_scale_factor=scale, locale="en-US", color_scheme="light"); self.g = self.cx.new_page(); self.eye = self.cx.new_cdp_session(self.g); self.g.set_default_timeout(12000); self.g.add_init_script(CLOCK)
        self.g.goto(url, wait_until="domcontentloaded", timeout=30000)
        try: self.g.wait_for_load_state("networkidle", timeout=6000)
        except Exception: pass

    def __enter__(self): return self

    def tick(self, ms):
        """Moves the clock in the page and, with it, in every page inside it."""
        self.g.evaluate("ms=>window.__tick(ms)", ms)

    def _frame(self, ms=1000 / FPS):
        self.tick(ms); self.n += 1; (self.d / f"{self.n:04d}.jpg").write_bytes(base64.b64decode(self.eye.send("Page.captureScreenshot", {"format": "jpeg", "quality": 92, "optimizeForSpeed": True})["data"]))

    def hold(self, s):
        for _ in range(round(s * FPS)): self._frame()

    def _mid(self, l):
        l.first.scroll_into_view_if_needed(); z = l.first.bounding_box(); return z["x"] + min(z["width"] / 2, 120), z["y"] + z["height"] / 2

    def move(self, l, s=.6):
        """The pointer flies to the spot while the page goes on."""
        x, y = self._mid(l); t = self.n / FPS; self.path += [[t, *self.at], [t + s, x, y]]; self.g.mouse.move(x, y); self.at = (x, y); self.hold(s)

    def click(self, l, s=.6, after=.4):
        self.move(l, s); self.clicks.append(self.n / FPS); self.hold(.1); self.g.mouse.click(*self.at); self.hold(after)

    def type(self, l, words, s=.6):
        """All the words in one quick burst: nobody watches someone type."""
        self.click(l, after=.1); n = max(1, round(s * FPS)); done = 0
        for i in range(1, n + 1):
            k = round(len(words) * i / n)
            if k > done: self.g.keyboard.type(words[done:k]); done = k
            self._frame()

    def press(self, key, after=.5): self.keys.append([self.n / FPS, key]); self.g.keyboard.press(key); self.hold(after)

    def scroll(self, px, s=.9):
        n = round(s * FPS); y0 = self.g.evaluate("scrollY")
        for i in range(1, n + 1):
            u = i / n; k = 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2; self.g.evaluate("y=>scrollTo(0,y)", y0 + px * k); self._frame()

    def mark(self, key, l):
        """Where something is on the last frame, so a tag can point at it."""
        z = l.first.bounding_box(); self.marks[key] = [round(z[i], 1) for i in ("x", "y", "width", "height")]

    def __exit__(self, kind, *a):
        if kind is None:
            (self.d / "clip.json").write_text(json.dumps({"n": self.n, "fps": FPS, "w": self.size[0], "h": self.size[1], "path": self.path, "clicks": self.clicks, "keys": self.keys, "marks": self.marks}, indent=1))
            print(f"{self.name}: {self.n} frames, {self.n / FPS:.1f} s, marks {list(self.marks)}", flush=True)
        self.cx.close()


class Film:
    def __init__(self, folder): self.out = pathlib.Path(folder).resolve() / "img"; self.out.mkdir(parents=True, exist_ok=True)
    def __enter__(self): self.pw = sync_playwright().start(); self.b = self.pw.chromium.launch(args=["--enable-unsafe-swiftshader"]); return self
    def __exit__(self, *a): self.b.close(); self.pw.stop()
    def clip(self, name, url, w=900, h=560, scale=2):
        c = Clip(self, name, url, w, h, scale); c.tick(600); return c   # the page has settled before its first picture

    def page(self, name, html=None, url=None, seconds=5, w=960, h=540, scale=2, keys=(), wait=0):
        """A page that moves by itself, from its first moment. keys = [(second, "ArrowRight"), ...] presses a key on the way."""
        if html is not None:
            f = self.out / f".{name}.html"; f.write_text(html, encoding="utf8"); url = f.as_uri()
        shutil.rmtree(self.out / name, ignore_errors=True)
        with Clip(self, name, url, w, h, scale) as c:
            if wait: c.tick(wait * 1000)
            todo = sorted(keys)
            for i in range(round(seconds * FPS)):
                while todo and todo[0][0] <= i / FPS: k = todo.pop(0)[1]; c.keys.append([i / FPS, k]); c.g.keyboard.press(k)
                c._frame()
        if html is not None: f.unlink()


if __name__ == "__main__": sys.exit(__doc__)
