# The cut: studio-finished voice + his frames, every line at SPEED, chained GAP apart (speech edge to speech edge).
#   audio/take_studio.wav (tools/studio.py) is REQUIRED: his raw mic never goes into an edit unfinished (rule, 30 Nov 2026). RAW=1 only if he asks.
#   film/frames/<id>/%04d.jpg (symlink outside iCloud) · cut/check/<id>.wav · cut/voice.wav · cut/timing.json · film/timing.js
# run: $PY cut/build.py [--words]      --words: only re-times (after cut/words.py), frames stay
import json, os, shutil, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/.."); sys.path.insert(0, "cut")
from lines import LINES, SPEED, GAP, patch
SR, FPS, PAD = 48000, 30, 12; TAKE = "sdr/take.mov"; ONLY = "--words" in sys.argv
SRC = "audio/take.wav" if os.environ.get("RAW") else "audio/take_studio.wav"
if not os.path.exists(SRC): sys.exit(f"{SRC} is missing: run  $PY tools/studio.py  first (his raw mic always gets the studio finish)")
if not LINES: sys.exit("cut/lines.py has no lines yet")
isframe = lambda f: len(f) == 8 and f[:4].isdigit() and f.endswith(".jpg")
def fresh(d):
    if os.path.isdir(d): shutil.rmtree(d)
    os.makedirs(d)
for d in ("cut/check", "cut/raw"): os.makedirs(d, exist_ok=True)
full, sr = sf.read(SRC); assert sr == SR and full.ndim == 1; full = patch(full.astype(np.float32), SR); hp = butter(4, 90, "hp", fs=SR, output="sos")
def edges(y):
    z = sosfilt(hp, y); h = int(.005 * SR); d = np.array([20 * np.log10(np.sqrt((z[i:i + h] ** 2).mean()) + 1e-9) for i in range(0, len(z) - h, h)]); on = np.where(d > np.percentile(d, 97) - 27)[0]; return on[0] * .005, (on[-1] + 1) * .005
out, prev = [], None
for pid, segs, text in LINES:
    zs, joins, fs = [], [], []
    for j, (a, b) in enumerate(segs):
        n = int(round((b - a) / SPEED * FPS)); d = n / FPS; b = a + d * SPEED; y = full[int(round(a * SR)):int(round(b * SR))].copy(); f = int(.010 * SR); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
        sf.write("cut/raw/_s.wav", y, SR); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "cut/raw/_s.wav", "-af", f"atempo={SPEED}", "-ar", str(SR), "-c:a", "pcm_f32le", "cut/raw/_t.wav"], check=True)
        z, _ = sf.read("cut/raw/_t.wav"); z = z.astype(np.float32); m = int(round(d * SR)); z = np.pad(z, (0, max(0, m - len(z))))[:m]
        if j: joins.append(sum(len(q) for q in zs) / SR)
        zs.append(z); fs.append((a, n))
    z = np.concatenate(zs); d = len(z) / SR; s0, s1 = edges(z); t0 = round(0.05 - s0 if prev is None else prev + GAP - s0, 4); prev = t0 + s1; sf.write(f"cut/check/{pid}.wav", z, SR, subtype="FLOAT"); fd = f"film/frames/{pid}"
    if not ONLY:
        fresh(fd); k = 0
        for j, (a, n) in enumerate(fs):
            pb, pa = (PAD if j == 0 else 0), (PAD if j == len(fs) - 1 else 0); tmp = fd + "_tmp"; fresh(tmp)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, a - pb / FPS * SPEED):.6f}", "-t", f"{(n + pb + pa) / FPS * SPEED + .3:.6f}", "-i", TAKE, "-vf", f"setpts=(PTS-STARTPTS)/{SPEED},fps={FPS}", "-frames:v", str(n + pb + pa), "-q:v", "1", "-qmin", "1", "-start_number", "0", f"{tmp}/%04d.jpg"], check=True)
            for fn in sorted(x for x in os.listdir(tmp) if isframe(x)): shutil.move(f"{tmp}/{fn}", f"{fd}/{k:04d}.jpg"); k += 1
            shutil.rmtree(tmp)
    out.append({"id": pid, "t0": t0, "t1": round(t0 + d, 4), "s0": round(t0 + s0, 4), "s1": round(t0 + s1, 4), "n": int(round(d * FPS)), "pad": PAD, "text": text, "segs": segs, "joins": [round(float(t0 + x), 4) for x in joins], "frames": len([f for f in os.listdir(fd) if isframe(f)]) if os.path.isdir(fd) else 0})
DUR = round(round((prev + 0.17) * FPS) / FPS, 4); v = np.zeros(int((DUR + .5) * SR), np.float32)
for p in out:
    z, _ = sf.read(f"cut/check/{p['id']}.wav"); i = int(round(p["t0"] * SR)); i0 = max(0, i); z = z[i0 - i:].astype(np.float32); v[i0:i0 + len(z)] += z
sf.write("cut/voice.wav", v[:int(DUR * SR)], SR); T = {"dur": DUR, "fps": FPS, "speed": SPEED, "pieces": out}
if os.path.exists("cut/words.json"): T["words"] = json.load(open("cut/words.json"))
json.dump(T, open("cut/timing.json", "w"), indent=1); open("film/timing.js", "w").write("window.VO = " + json.dumps(T) + ";\n")
for p in out: print(f"{p['id']:5s} {p['s0']:6.2f}-{p['s1']:6.2f} frames {p['frames']:3d} {p['text']}")
print("dur", DUR, "| voice:", SRC)
for db in (-30, -35, -40, -45):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", "cut/voice.wav", "-af", f"silencedetect=noise={db}dB:d=0.2", "-f", "null", "-"], capture_output=True, text=True).stderr; bad = [l.split("silence_start:")[1].strip() for l in r.splitlines() if "silence_start" in l]; print(f"pauses over 0.2 s at {db} dB: {len(bad)}", bad)
