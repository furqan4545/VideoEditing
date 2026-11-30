# Reel 50 (competitor ads). Ali's last complete try of each line in takes/take.mov (1920x1080, 30 fps), at 1.10x.
#   cut/check/<id>.wav  his raw line, sped, inner pauses over 0.17 s closed
#   film/frames/<id>/%04d.jpg  (symlink to ~/Movies/reel50/frames, outside iCloud)
#   cut/timing.json, film/timing.js
# run: ~/.local/share/onetake/.venv/bin/python cut/build.py [--words]
import json, os, shutil, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/..")
SR, FPS, SPEED, PAD, GAP = 48000, 30, 1.10, 12, 0.155
SRC = "../takes/take.mov"
# id, source segments (speech edge to speech edge, measured), text as he says it
P = [
 ("L1",  [(29.93, 35.12)], "Someone open-sourced a tool that reverse engineers any competitor ads from just one link."),
 ("L2a", [(42.90, 45.46)], "Companies stop paying for ads that don't work."),
 ("L2b", [(53.28, 56.62)], "So the ad they keep running tells you what exactly works."),
 ("L3a", [(68.42, 72.36)], "Take Cal AI. It has exactly 1100 ads running right now."),
 ("L3b", [(80.22, 82.76)], "And only five have been on since June."),
 ("L4a", [(106.60, 108.98)], "The tool puts those five ads side by side."),
 ("L4b", [(122.60, 124.76)], "Every video is 10 seconds or less,"),
 ("L4c", [(129.70, 132.06)], "scans real food and shows the calorie."),
 ("L5a", [(174.82, 176.68)], "Then it finds where they are weak."),
 ("L5b", [(224.46, 227.54)], "Not one of those five ads shows that the number is right."),
 ("L6a", [(234.00, 235.40)], "So that's the ad you test."),
 ("L6b", [(251.26, 252.27), (252.37, 253.42)], "Scan a cookie, turn the pack around,"),
 ("L6c", [(257.70, 259.68)], "and show that both the numbers match."),
 ("L7",  [(282.555, 286.22), (286.42, 287.62)], "You can do this with any company's Meta, TikTok, Google or LinkedIn ads before you spend a dollar."),
 ("L8a", [(324.61, 328.04)], "It's open source, you can try it on for free without spending a single dollar."),
 ("L8b", [(328.17, 329.92), (330.14, 330.96)], "It works with Claude, Codex and Cursor."),
 ("L9",  [(342.50, 344.56)], "Comment COMPETE and I will send you the link."),
]
ONLY = "--words" in sys.argv
isframe = lambda f: len(f) == 8 and f[:4].isdigit() and f.endswith(".jpg")
def fresh(d):
    if os.path.isdir(d): shutil.rmtree(d)
    os.makedirs(d)
for d in ("cut/check", "cut/raw"): os.makedirs(d, exist_ok=True)
MOV = os.path.expanduser("~/Movies/reel50/frames"); os.makedirs(MOV, exist_ok=True)
if not os.path.islink("film/frames"): os.symlink(MOV, "film/frames")
full, sr = sf.read("../takes/take.wav"); full = full.astype(np.float32)
# he says "Our tool" in both tries, but the script (and the fact) is "The tool": his own "the" from "turn the pack around" goes in its place
_i = lambda t: int(round(t * SR)); _th = full[_i(252.635):_i(252.715)].copy() * 1.15; _f = int(.008 * SR); _th[:_f] *= np.linspace(0, 1, _f); _th[-_f:] *= np.linspace(1, 0, _f)
full[_i(106.55):_i(106.705)] = 0; full[_i(106.705):_i(106.705) + _f] *= np.linspace(0, 1, _f); full[_i(106.625):_i(106.625) + len(_th)] = _th
hp = butter(4, 90, "hp", fs=SR, output="sos")
def edges(y):
    z = sosfilt(hp, y); h = int(.005 * SR); d = np.array([20 * np.log10(np.sqrt((z[i:i + h] ** 2).mean()) + 1e-9) for i in range(0, len(z) - h, h)])
    on = np.where(d > np.percentile(d, 97) - 27)[0]; return on[0] * .005, (on[-1] + 1) * .005
out, T0, prev = [], 0.0, None
for pid, segs, text in P:
    zs, joins, fsegs = [], [], []
    for j, (a, b) in enumerate(segs):
        n = int(round((b - a) / SPEED * FPS)); d = n / FPS; b = a + d * SPEED
        y = full[int(round(a * SR)):int(round(b * SR))].copy(); f = int(.010 * SR); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
        sf.write("cut/raw/_s.wav", y, SR)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "cut/raw/_s.wav", "-af", f"atempo={SPEED}", "-ar", str(SR), "-c:a", "pcm_f32le", "cut/raw/_t.wav"], check=True)
        z, _ = sf.read("cut/raw/_t.wav"); z = z.astype(np.float32); m = int(round(d * SR)); z = np.pad(z, (0, max(0, m - len(z))))[:m]
        if j: joins.append(sum(len(q) for q in zs) / SR)
        zs.append(z); fsegs.append((a, n))
    z = np.concatenate(zs); d = len(z) / SR
    s0, s1 = edges(z)
    t0 = 0.05 - s0 if prev is None else prev + GAP - s0
    t0 = round(t0, 4); prev = t0 + s1
    sf.write(f"cut/check/{pid}.wav", z, SR, subtype="FLOAT")
    fd = f"film/frames/{pid}"
    if not ONLY:
        fresh(fd); k = 0
        for j, (a, n) in enumerate(fsegs):
            pb, pa = (PAD if j == 0 else 0), (PAD if j == len(fsegs) - 1 else 0)
            tmp = fd + "_tmp"; fresh(tmp)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a - pb / FPS * SPEED:.6f}", "-t", f"{(n + pb + pa) / FPS * SPEED + .3:.6f}", "-i", SRC, "-vf",
                            f"setpts=(PTS-STARTPTS)/{SPEED},fps={FPS}", "-frames:v", str(n + pb + pa), "-q:v", "1", "-qmin", "1", "-start_number", "0", f"{tmp}/%04d.jpg"], check=True)
            for fn in sorted(x for x in os.listdir(tmp) if isframe(x)): shutil.move(f"{tmp}/{fn}", f"{fd}/{k:04d}.jpg"); k += 1
            shutil.rmtree(tmp)
    out.append({"id": pid, "t0": t0, "t1": round(t0 + d, 4), "s0": round(t0 + s0, 4), "s1": round(t0 + s1, 4), "n": int(round(d * FPS)), "pad": PAD, "text": text,
                "segs": segs, "joins": [round(t0 + x, 4) for x in joins], "frames": len([f for f in os.listdir(fd) if isframe(f)]) if os.path.isdir(fd) else 0})
DUR = round(round((prev + 0.17) * FPS) / FPS, 4)
v = np.zeros(int((DUR + .5) * SR), np.float32)
for p in out:
    z, _ = sf.read(f"cut/check/{p['id']}.wav"); i = int(round(p["t0"] * SR)); i0 = max(0, i); z = z[i0 - i:].astype(np.float32); v[i0:i0 + len(z)] += z
sf.write("cut/voice.wav", v[:int(DUR * SR)], SR)
T = {"dur": DUR, "fps": FPS, "speed": SPEED, "pieces": out}
if os.path.exists("cut/words.json"): T["words"] = json.load(open("cut/words.json"))
json.dump(T, open("cut/timing.json", "w"), indent=1); open("film/timing.js", "w").write("window.VO = " + json.dumps(T) + ";\n")
for p in out: print(f"{p['id']:4s} {p['s0']:6.2f}-{p['s1']:6.2f} frames {p['frames']:3d} joins {p['joins']} {p['text']}")
print("dur", DUR)
