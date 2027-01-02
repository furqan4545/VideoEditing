"""Example screens for the slides: a made-up business site or a throwaway WordPress, photographed at 4x with every button's box.

A topic's own script is short (keep it in the carousel's folder as capture.py):

  import sys; sys.path.insert(0, "<skill>/kit"); from shots import Shots, day_business
  B = day_business("2026-12-26")                         # the trade of the day, made up
  with Shots("<folder>/img", site=B) as s:               # or wp=B for WordPress (first start downloads it, about a minute)
      s.go("/")                                          # its home page; "/sitemap.xml", "/robots.txt", "view-source:/" work too
      s.shot("home", title=s.g.locator("h1"), book=s.g.locator(".b"))   # home.png + boxes in boxes.json (picture pixels)

The boxes go straight into pic.marks. Servers stop by themselves at the end, also after an error.
"""
import datetime, functools, http.server, json, os, pathlib, shutil, signal, socket, subprocess, sys, tempfile, threading, time, urllib.error, urllib.request
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
ALL = json.loads((HERE / "businesses.json").read_text(encoding="utf8"))
CSS = """*{box-sizing:border-box;margin:0}body{font:17px/1.5 -apple-system,system-ui,sans-serif;color:#1c2420;background:#fff}
a{color:inherit;text-decoration:none}header{display:flex;justify-content:space-between;align-items:center;padding:18px 28px;border-bottom:1px solid #e6ebe8}
header b{font-size:19px}header b,nav a{white-space:nowrap}nav{display:flex;gap:20px;font-size:15px;font-weight:500;color:#3d4a44}main{padding:34px 28px 40px}h1{font-size:40px;line-height:1.08;letter-spacing:-.022em;text-wrap:balance}
h2{font-size:25px;letter-spacing:-.012em;margin:32px 0 6px}p{margin-top:12px;font-size:19px;color:#36423c;max-width:34em}.b{display:inline-block;margin-top:20px;background:ACCENT;color:#fff;font-weight:600;font-size:18px;padding:13px 24px;border-radius:12px}"""


def day_business(day, slot=2):
    """Slot 2 gets the trade of the day (the same one daily.py prints). Slots 1 and 3 get other ones, so the feed never shows the same shop twice in a day."""
    n = (datetime.date.fromisoformat(day) - datetime.date(2026, 12, 25)).days
    return ALL[(n + (slot - 2) * 4) % len(ALL)]


def build(b, out):
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True); nav = b["services"] + [{"slug": "contact", "name": "Contact"}]
    def page(path, title, desc, body):
        f = out / path / "index.html"; f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(f'<!doctype html>\n<html lang="en">\n<head>\n<title>{title}</title>\n<meta name="description" content="{desc}">\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width">\n<link rel="stylesheet" href="/style.css">\n</head>\n<body>\n<header><a href="/"><b>{b["name"]}</b></a><nav>' + "".join(f'<a href="/{n["slug"]}/">{n.get("menu", n["name"])}</a>' for n in nav) + f"</nav></header>\n<main>{body}</main>\n</body>\n</html>\n", encoding="utf8")
    (out / "style.css").write_text(CSS.replace("ACCENT", b["color"]))
    page(".", f'{b["job"]} in {b["city"]} | {b["name"]}', b["line"], f'<h1>{b["job"]} in {b["city"]}</h1><p>{b["line"]}</p><a class="b" href="/contact/">{b["button"]}</a>')
    for s in b["services"]:
        page(s["slug"], f'{s["name"]} in {b["city"]}, {s["price"]} | {b["name"]}', s["line"], f'<h1>{s["name"]} in {b["city"]}</h1><p>{s["line"]}</p><h2>{s["q"]}</h2><p>{s["a"]}</p>')
    page("contact", f'Contact {b["name"]} in {b["city"]}', "Call or write to us.", f'<h1>Contact {b["name"]}</h1><p>We are in {b["city"]}, next to the park.</p>')
    dom = b["domain"]
    (out / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(f"<url>\n<loc>https://{dom}/{u}</loc>\n</url>" for u in [""] + [n["slug"] + "/" for n in nav]) + "\n</urlset>\n")
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: https://{dom}/sitemap.xml\n")
    return out


def free():
    with socket.socket() as s: s.bind(("127.0.0.1", 0)); return s.getsockname()[1]


def answers(base):
    """Any answer means WordPress is up. It signs in with a redirect that never ends without cookies, so don't follow it."""
    class Stay(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a): return None
    try: return urllib.request.build_opener(Stay).open(base + "/", timeout=20).status == 200
    except urllib.error.HTTPError as x: return x.code < 400
    except Exception: return False


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


class Shots:
    def __init__(self, out, site=None, wp=None, width=None, height=None, scale=4):
        self.out = pathlib.Path(out); self.out.mkdir(parents=True, exist_ok=True)
        self.site, self.wp, self.scale = site, wp, scale
        self.size = {"width": width or (1000 if wp else 620), "height": height or (800 if wp else 900)}
        f = self.out / "boxes.json"; self.boxes = json.loads(f.read_text()) if f.exists() else {}

    def __enter__(self):
        signal.signal(signal.SIGTERM, lambda *a: sys.exit(143))  # a timeout still closes the servers
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix="shots-")); self.proc = self.srv = self.pw = None; args = []; self.base = ""
        try:
            if self.site:
                self.root = build(self.site, self.tmp / "site"); port = free()
                self.srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Quiet, directory=str(self.root)))
                threading.Thread(target=self.srv.serve_forever, daemon=True).start()
                self.base = f'http://{self.site["domain"]}'; args = [f'--host-resolver-rules=MAP {self.site["domain"]} 127.0.0.1:{port}']
            if self.wp:
                port = free(); self.base = f"http://127.0.0.1:{port}"
                j = json.loads((HERE.parent / "wordpress" / "bp.json").read_text(encoding="utf8"))
                j["steps"][0]["options"].update(blogname=self.wp["name"], blogdescription=f'{self.wp["job"]} in {self.wp["city"]}', blog_public="1")
                code = j["steps"][1]["code"]
                for a, c in (("Dog Groomer Prices in Austin", f'{self.wp["job"]} Prices in {self.wp["city"]}'), ("We wash, cut and brush dogs of every size. Small dogs start at $55.", self.wp["line"])): code = code.replace(a, c.replace("'", "&#8217;"))
                code = code.replace("'isComplementaryAreaVisible'=>true", "'isComplementaryAreaVisible'=>true,'enableChoosePatternModal'=>false"); j["steps"][1]["code"] = code; (self.tmp / "bp.json").write_text(json.dumps(j))
                self.log = open(self.tmp / "wp.log", "w")
                self.proc = subprocess.Popen(["npx", "-y", "@wp-playground/cli@latest", "server", f"--port={port}", "--login", f'--blueprint={self.tmp/"bp.json"}'], stdout=self.log, stderr=self.log, start_new_session=True)
                for _ in range(300):
                    time.sleep(.5)
                    if self.proc.poll() is not None: raise RuntimeError("WordPress stopped: " + (self.tmp / "wp.log").read_text()[-400:])
                    if answers(self.base): break
                else: raise RuntimeError("WordPress did not start in 150 s")
            self.pw = sync_playwright().start(); self.browser = self.pw.chromium.launch(args=args)
            self.g = self.browser.new_context(viewport=self.size, device_scale_factor=self.scale, locale="en-US", color_scheme="light").new_page(); self.g.set_default_timeout(12000)
            return self
        except BaseException:
            self.__exit__(); raise

    def go(self, url):
        v = url.startswith("view-source:"); u = url[12:] if v else url
        self.g.goto(("view-source:" if v else "") + (self.base + u if u.startswith("/") else u), wait_until="domcontentloaded", timeout=25000); self.g.wait_for_timeout(700)
        if v:  # long code lines wrap, so nothing is cut on a phone
            try: self.g.locator("input[type=checkbox]").first.click(timeout=2000)
            except Exception: pass

    def editor(self, kind="page"):
        """WordPress: a new page (or post) in the editor. Returns the frame you type in."""
        self.go(f"/wp-admin/post-new.php?post_type={kind}"); f = self.g.frame_locator('iframe[name="editor-canvas"]')
        f.locator("h1.wp-block-post-title").wait_for()
        for _ in range(8):  # the welcome and "Choose a pattern" windows open late and cover the page
            self.g.wait_for_timeout(300); q = self.g.locator('[role=dialog] button[aria-label="Close"], [role=dialog] button[aria-label="Get started"]')
            if q.count(): q.first.click()
        return f

    def shot(self, name, /, **spots):
        self.g.wait_for_timeout(400); self.g.screenshot(path=str(self.out / f"{name}.png")); self.boxes[name] = {}
        for k, l in spots.items():
            z = l.first.bounding_box()
            if z: self.boxes[name][k] = [round(z[i] * self.scale) for i in ("x", "y", "width", "height")]
            else: print(f"{name}.{k}: not on the screen")
        f = self.out / "boxes.json"; old = json.loads(f.read_text()) if f.exists() else {}  # another capture may be writing too
        f.write_text(json.dumps({**old, name: self.boxes[name]}, indent=1)); print(name, self.boxes[name], flush=True)

    def __exit__(self, *a):
        for stop in (lambda: self.browser.close(), lambda: self.pw.stop(), lambda: self.srv.shutdown(), lambda: os.killpg(self.proc.pid, signal.SIGTERM), lambda: self.proc.wait(8)):
            try: stop()
            except Exception: pass
        if self.proc and self.proc.poll() is None: os.killpg(self.proc.pid, signal.SIGKILL)
        shutil.rmtree(self.tmp, ignore_errors=True)
