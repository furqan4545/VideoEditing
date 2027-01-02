# 8. The mix: voice on top, his song as one steady bed MUSIC_UNDER LU below it, his click / enter / typing and soft air at ONE very low level,
#    master -14 LUFS. Song, loop and level come from reel.py.   run: ~/.local/share/earshot/.venv/bin/python sound/mix.py
import json, os, subprocess, sys
import numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import butter, sosfilt
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "..")
sys.path.insert(0, R); sys.dont_write_bytecode = True; import reel
SR = 48000; meter = pyln.Meter(SR)
T = json.loads(open(os.path.join(R, "comp/timing.js")).read().split("=", 1)[1].strip().rstrip(";"))
DUR = T["dur"]; N = int(round(DUR * SR)); EV = json.load(open(os.path.join(H, "events.json")))
A = os.path.expanduser("~/Desktop/MY VIDEO EDITING STUFF/Ali_BG_MUSIC/"); GUST = os.path.expanduser("~/.local/share/talkinghead_yap/gust.wav")

def load(path, a=0.0, d=None):
    c = ["ffmpeg", "-v", "error", "-ss", f"{a:.4f}", "-i", path] + (["-t", f"{d:.4f}"] if d else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def lufs(x):
    if len(x) < SR: x = np.concatenate([x, np.zeros((SR - len(x),) + x.shape[1:], x.dtype)])
    v = meter.integrated_loudness(x); return v if np.isfinite(v) else -70.0
def env(pts): ts, ds = zip(*sorted(pts)); return 10 ** (np.interp(np.arange(N) / SR, ts, ds) / 20)

# voice: one piece from 0
VT = -18.0; voice = np.zeros((N, 2), np.float32)
x = load(os.path.join(R, "vo/vo_final.wav")); x *= 10 ** ((VT - lufs(x)) / 20); voice[:min(N, len(x))] = x[:N]

# music: a loop file repeated with 40 ms equal-power joins, or one whole song from MUSIC_FROM; one flat level, out in the last 0.3 s
UNDER = -reel.MUSIC_UNDER; SONG = os.path.expanduser(reel.MUSIC); XF = int(.040 * SR)
if reel.MUSIC_LOOP:
    loop = load(SONG); fo = np.cos(np.linspace(0, np.pi / 2, XF))[:, None]; fi = np.sin(np.linspace(0, np.pi / 2, XF))[:, None]; m = loop.copy()
    while len(m) < N + SR: m = np.concatenate([m[:-XF], m[-XF:] * fo + loop[:XF] * fi, loop[XF:]])
    LOOPS = [round(k * (len(loop) - XF) / SR, 2) for k in range(1, int(N / (len(loop) - XF)) + 1)]
else: m = load(SONG, reel.MUSIC_FROM); LOOPS = []; assert len(m) >= N, "the song is shorter than the reel from MUSIC_FROM"
m = m[:N]; m *= 10 ** ((VT + UNDER - lufs(m)) / 20)
mus = m * env([(0, -60), (.25, 0), (DUR - .30, 0), (DUR - .03, -30), (DUR, -60)])[:, None].astype(np.float32)

# effects
UNDER_FX, PEAK_OVER, WIN = 16.7, 15.0, .08
hp160 = butter(2, 160, "hp", fs=SR, output="sos"); lp = lambda f: butter(2, f, "lp", fs=SR, output="sos")
kw = pyln.Meter(SR)._filters
def kweight(x):
    y = x.mean(1).astype(float)
    for f in kw.values(): y = f.apply_filter(y)
    return y
def l80(x):
    out = []
    for y in (kweight(x), sosfilt(butter(2, 120, "hp", fs=SR, output="sos"), kweight(x))):
        h = int(WIN * SR); y = np.pad(y, (h, h)); c = np.cumsum(np.concatenate([[0], y ** 2])); r = (c[h:] - c[:-h]) / h; out.append(10 * np.log10(r.max() + 1e-14))
    return max(out)
ONE = lufs(voice) - UNDER_FX
SND = {"click": (A + "click.mp3", .140, .16, 10000), "enter": (A + "enter_sound.mp3", .030, .20, 9000),
       "air1": (A + "woosh_1.mp3", .05, .50, 5000), "air2": (A + "woosh_2.mp3", .0, .28, 5000), "gust": (GUST, None, .90, 6000), "type": (A + "typing.mp3", .30, 2.4, 9000)}
def sound(name, dur=None):
    f, a, d, cut = SND[name]; d = dur or d
    if a is None:
        y = load(f); e = np.array([np.sqrt((y[j:j + 960] ** 2).mean()) for j in range(0, len(y) - 960, 960)]); p = e.argmax() * 960; s = max(0, p - int(d * .55 * SR)); y = y[s:s + int(d * SR)]
    else: y = load(f, a, d)
    y = sosfilt(hp160, y, axis=0); y = sosfilt(lp(cut), y, axis=0)
    n = len(y); fi_, fo_ = (int(.004 * SR), int(.05 * SR)) if name in ("click", "enter") else (int(.05 * SR), int(.12 * SR)) if name == "type" else (int(n * .30), int(n * .45))
    w = np.ones(n); w[:fi_] *= np.sin(np.linspace(0, np.pi / 2, fi_)) ** 2; w[-fo_:] *= np.cos(np.linspace(0, np.pi / 2, fo_)) ** 2; y = y * w[:, None]
    lvl = ONE - 3.0 if name == "type" else ONE; y *= 10 ** ((lvl - l80(y)) / 20); c = 10 ** ((ONE + PEAK_OVER) / 20); pk = np.abs(y).max()
    if pk > c: y *= c / pk
    e = np.array([np.sqrt((y[j:j + 120] ** 2).mean()) for j in range(0, max(1, n - 120), 120)]); return y.astype(np.float32), 0.0 if name == "type" else e.argmax() * 120 / SR
ROT = {"click": ["click", "enter"], "enter": ["enter", "click"], "air": ["gust", "air1", "air2"]}; cnt, CUES = {}, []
for e in EV:
    if e["k"] == "type": CUES.append((e["t"], "type", min(e["d"], 2.4))); continue
    r = ROT[e["k"]]; k = cnt.get(e["k"], 0); cnt[e["k"]] = k + 1; n = r[k % len(r)]
    if len(r) > 1 and CUES and CUES[-1][1] == n: cnt[e["k"]] += 1; n = r[(k + 1) % len(r)]
    CUES.append((e["t"], n, None))
fx = np.zeros((N + 2 * SR, 2), np.float32); placed = []
for t, k, d_ in CUES:
    y, pt = sound(k, d_); i = int(round((t - pt) * SR)); s0 = max(0, -i); fx[i + s0:i + len(y)] += y[s0:]; placed.append((t, k, i + s0, i + len(y)))
fx = fx[:N]; fx[-int(.10 * SR):] *= np.linspace(1, 0, int(.10 * SR))[:, None]
for t, k, a, b in placed:
    L = l80(fx[max(0, a - 2400):b + 2400])
    if L > ONE + .5: fx[max(0, a):b] *= 10 ** ((ONE - L) / 20)
lv = [round(l80(fx[max(0, a):min(N, b)]) - ONE, 1) for t, k, a, b in placed]

def limit(x, ceil):
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    up = np.abs(x).max(1); g = np.minimum(1, ceil / np.maximum(maximum_filter1d(up, int(.006 * SR)), 1e-9)); g = uniform_filter1d(g, int(.006 * SR)); return x * g[:, None]
def master(x):
    x = x.copy()
    for _ in range(4): x *= 10 ** ((-14.0 - lufs(x)) / 20); x = limit(x, 10 ** (-1.9 / 20))
    return x
full = voice + mus + fx; mix = master(full); g = np.sqrt((mix ** 2).sum() / (full ** 2).sum())
nomus = master(voice + fx)
os.makedirs(os.path.join(H, "stems"), exist_ok=True)
sf.write(os.path.join(H, "mix.wav"), mix, SR, subtype="PCM_24"); sf.write(os.path.join(H, "mix_nomusic.wav"), nomus, SR, subtype="PCM_24")
for n_, s_ in (("voice", voice), ("music", mus), ("sfx", fx)): sf.write(os.path.join(H, f"stems/{n_}.wav"), s_ * g, SR, subtype="PCM_24")
json.dump([(round(t, 2), k) for t, k, d_ in CUES], open(os.path.join(H, "sfx_log.json"), "w"))
from collections import Counter
print("music loop restarts at", LOOPS, "s")
print(len(CUES), "cues", dict(Counter(k for _, k, _d in CUES)), "| same sound twice in a row:", sum(CUES[i][1] == CUES[i + 1][1] for i in range(len(CUES) - 1)))
print("cue level against ONE (dB): min", min(lv), "max", max(lv))
print("mix LUFS %.2f peak %.2f dBFS | no-music LUFS %.2f peak %.2f" % (lufs(mix), 20 * np.log10(np.abs(mix).max()), lufs(nomus), 20 * np.log10(np.abs(nomus).max())))
print("stems after master: voice %.1f music %.1f sfx %.1f LUFS | music under voice %.1f LU" % (lufs(voice * g), lufs(mus * g), lufs(fx * g), lufs(voice * g) - lufs(mus * g)))
