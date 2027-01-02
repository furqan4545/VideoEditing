"""Slot 3: run a prompt through Claude for real, then show the prompt and the real answer as pictures.

  import sys; sys.path.insert(0, "<skill>/kit"); from claude import Claude
  with Claude("<folder>") as c:
      c.prompt("ask1", "Write a size chart ...")                 # img/ask1.png: the words to paste, box "all" in boxes.json
      a = c.ask("chart", "Write a size chart ... as one HTML page")   # runs it once, keeps the answer in answers/chart.md
      c.page("chart", a, width=900, height=620)                  # an answer with HTML: what the page looks like
      c.text("reply", a)                                         # an answer in words: the words on a white card
      A = c.ask_all({"open": "Make one slide ...", ...})         # slot 4: many prompts at the same time, then film html_of(A["open"]) with kit/record.py

claude.ai shows a human check to a script, and we never fake its window. So: plain cards, the exact prompt, the exact answer.
`ask` uses Sonnet with no tools, one call each. The answer is kept, so a second run costs nothing. Never edit an answer:
if it is wrong, change the prompt (the slide shows the prompt that was really used).
"""
import html, json, pathlib, re, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright

CSS = """@font-face{font-family:Apple;src:url(file:///System/Library/Fonts/SFNS.ttf);font-weight:100 1000}
*{box-sizing:border-box;margin:0}body{width:440px;background:#fffefb;color:#1d1d1f;font:500 20px/1.42 Apple,sans-serif;-webkit-font-smoothing:antialiased;padding:18px 22px 20px}
p+p,ul,ol,p+ul,ul+p{margin-top:.6em}ul,ol{padding-left:1.15em}li+li{margin-top:.3em}b,strong{font-weight:750}h1,h2,h3{font-size:22px;line-height:1.2;font-weight:750;margin:.5em 0 .2em}h1:first-child,h2:first-child,h3:first-child{margin-top:0}
.prompt{font-weight:600;padding-right:52px}"""


def words(md):
    """The little Markdown an answer in words uses."""
    out, inside = "", ""
    for line in md.strip().splitlines() + [""]:
        t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(line.strip(), quote=False)); m = re.match(r"([-*•]|\d+\.)\s+(.*)", t); kind = "" if not m else "ol" if m[1][0].isdigit() else "ul"
        if kind != inside: out += (f"</{inside}>" if inside else "") + (f"<{kind}>" if kind else ""); inside = kind
        if m: out += f"<li>{m[2]}</li>"
        elif h := re.match(r"#+\s+(.*)", t): out += f"<h2>{h[1]}</h2>"
        elif t and t != "---": out += f"<p>{t}</p>"
    return out


def html_of(answer):
    """The web page inside an answer, exactly as Claude wrote it."""
    m = re.search(r"```(?:html)?\s*\n(.*?)```", answer, re.S); return m[1] if m else answer


class Claude:
    def __init__(self, folder):
        self.d = pathlib.Path(folder).resolve(); self.out = self.d / "img"; self.out.mkdir(parents=True, exist_ok=True); (self.d / "answers").mkdir(exist_ok=True)
        f = self.out / "boxes.json"; self.boxes = json.loads(f.read_text()) if f.exists() else {}

    def __enter__(self):
        self.pw = sync_playwright().start(); self.b = self.pw.chromium.launch(); return self

    def __exit__(self, *a):
        self.b.close(); self.pw.stop()

    def ask(self, name, prompt):
        f = self.d / "answers" / f"{name}.md"; head = f"PROMPT: {prompt}\n\nANSWER:\n"
        if f.exists() and f.read_text().startswith(head): return f.read_text()[len(head):]
        with tempfile.TemporaryDirectory() as t:
            r = subprocess.run(["claude", "-p", "--model", "sonnet", "--tools", "", "--system-prompt", "You are Claude, a helpful assistant in a chat.", "--", prompt], cwd=t, capture_output=True, text=True, timeout=400, stdin=subprocess.DEVNULL)
        if r.returncode or not r.stdout.strip(): raise RuntimeError(f"Claude did not answer: {(r.stderr or r.stdout)[-300:]}")
        f.write_text(head + r.stdout.strip()); return r.stdout.strip()

    def ask_all(self, prompts):
        """Several prompts at once: {name: prompt}. The [square brackets] round the words to change are taken out."""
        with ThreadPoolExecutor(6) as ex: return dict(zip(prompts, ex.map(lambda k: self.ask(k, re.sub(r"[\[\]]", "", prompts[k])), prompts)))

    def _shot(self, name, doc, width, height=None, scale=4, spots=()):
        g = self.b.new_page(viewport={"width": width, "height": height or 40}, device_scale_factor=scale); p = self.out / f".{name}.html"; p.write_text(doc, encoding="utf8")
        g.goto(p.as_uri()); g.wait_for_timeout(500); g.evaluate("document.fonts.ready"); full = height is None
        g.screenshot(path=str(self.out / f"{name}.png"), full_page=full); h = g.evaluate("document.documentElement.scrollHeight"); p.unlink()
        self.boxes[name] = {"all": [0, 0, width * scale, (h if full else height) * scale]}
        for k, sel in dict(spots).items():
            z = g.locator(sel).first.bounding_box(); self.boxes[name][k] = [round(z[i] * scale) for i in ("x", "y", "width", "height")]
        if not full and h > height + 4: print(f"{name}: the page is {h}px high, only {height}px are in the picture")
        g.close(); (self.out / "boxes.json").write_text(json.dumps(self.boxes, indent=1)); print(name, self.boxes[name], flush=True)

    def prompt(self, name, prompt):
        self._shot(name, f'<meta charset=utf8><style>{CSS}</style><body class="prompt">' + "".join(f"<p>{html.escape(x)}</p>" for x in prompt.splitlines() if x.strip()), 440)

    def text(self, name, answer):
        self._shot(name, f"<meta charset=utf8><style>{CSS}</style><body>" + words(answer), 440)

    def page(self, name, answer, width=900, height=None, **spots):
        m = re.search(r"```(?:html)?\s*\n(.*?)```", answer, re.S); self._shot(name, m[1] if m else answer, width, height, 3, spots)
