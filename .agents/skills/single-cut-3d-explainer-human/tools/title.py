"""title.py "Watch me rank / on google under / 60 seconds" [--until 3.0]
The caption of the first 3 seconds (his rule: every video has one). "/" breaks the lines, the words stay exactly as he wrote them.
Place and look come from his skill talkinghead-template-wants-and-needs and are never changed here: white with a black outline, centred, straight under his chin,
inside x 140 to 920, never below y 1600. His chin is measured in the clip (Apple Vision). If he leans in before --until, the caption leaves just before that.
Writes film/img/title.png and film/img/title.json; story.js shows it, and the spoken captions start after it."""
import argparse, importlib.util, json, math, os, re, shutil, subprocess, sys, tempfile
from PIL import Image
S = os.path.expanduser("~/.agents/skills/talkinghead-template-wants-and-needs"); sp = importlib.util.spec_from_file_location("captions", S + "/scripts/captions.py"); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C); T = json.load(open(S + "/template.json"))
p = argparse.ArgumentParser(); p.add_argument("text"); p.add_argument("--until", type=float, default=3.0); p.add_argument("--clip", default="film/clips/me"); p.add_argument("--from", dest="a", type=float); p.add_argument("--speed", type=float); a = p.parse_args()
hook = open("film/config.js").read() if os.path.exists("film/config.js") else ""; num = lambda k, d: float((re.search(k + r":\s*([\d.]+)", hook) or [0, d])[1]); a0 = a.a if a.a is not None else num("from", 0); v = a.speed or num("speed", 1); fps = json.load(open(a.clip + "/clip.json")).get("fps", 60)
L = [x.strip() for x in a.text.split("/") if x.strip()]; step, tail, low = 88, 22, T["never"]["edges"][3]; last = low - tail - (len(L) - 1) * step      # lowest place for the first line
for x in L:
    if len(x) > T["caption"]["max_chars"]: print(f'"{x}" has {len(x)} letters, the template wants {T["caption"]["max_chars"]} at most: break it with /')
face = os.path.expanduser("~/.local/share/wants-and-needs/face"); chin, end = [], a.until
if not os.path.exists(face): os.makedirs(os.path.dirname(face), exist_ok=True); subprocess.run(["swiftc", "-O", "-suppress-warnings", S + "/scripts/face.swift", "-o", face], check=True)
with tempfile.TemporaryDirectory() as d:
    ts = [i * .1 for i in range(int(a.until * 10) + 1)]; n = {f"{round((a0 + t * v) * fps):04d}.jpg": t for t in ts}
    for f in n: src = f"{a.clip}/c/{f}"; os.path.exists(src) and shutil.copy(src, d)
    q = json.loads(subprocess.run([face, d], capture_output=True, text=True, check=True).stdout)
H = T["frame"][1]; seen = sorted((n[f], r["chin"] * H) for f, r in q.items()); calm = sorted(c for _, c in seen)[:max(1, int(len(seen) * .9))]
base = min(last, max(T["caption"]["baseline"], math.ceil(calm[-1] + 85)))
for t, c in seen:
    if t > 1 and c > base - 40: end = round(t - .05, 2); break
im = Image.new("RGBA", (T["frame"][0], (len(L) - 1) * step + 160)); off = T["caption"]["baseline"] - C.Y0
with tempfile.TemporaryDirectory() as d:
    for i, x in enumerate(L): C.draw(x, d + "/l.png"); g = Image.open(d + "/l.png").convert("RGBA"); im.alpha_composite(g.crop((0, max(0, off - 83), g.width, min(g.height, off + 60))), (0, i * step + (max(0, off - 83) - off) + 90))
os.makedirs("film/img", exist_ok=True); im.save("film/img/title.png"); json.dump(dict(text=" ".join(L), y=base - 90, start=0, end=end), open("film/img/title.json", "w")); print(f"{len(L)} lines, his chin at y {calm[-1]:.0f} at most, first line on y {base}, last on {base + (len(L) - 1) * step}, 0 to {end} s, font {os.path.basename(C.FONT)}")
