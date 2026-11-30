# the mix: studio voice (one gain per line) + his music low under it + effects at ONE very low level (approved on reel 50 v2), master -14 LUFS
# run: ~/.local/share/earshot/.venv/bin/python sound/mix.py   (after tools/events.py)
import json, os, subprocess
import numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import butter, sosfilt
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/..")
SR = 48000; T = json.load(open("cut/timing.json")); EV = json.load(open("sound/events.json")); DUR = T["dur"]; N = int(round(DUR * SR)); X = EV["times"]
meter = pyln.Meter(SR); P = {p["id"]: p for p in T["pieces"]}
def load(path, a=0.0, d=None):
    c = ["ffmpeg", "-v", "error", "-ss", f"{a:.4f}", "-i", path] + (["-t", f"{d:.4f}"] if d else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def lufs(x):
    if len(x) < SR: x = np.concatenate([x, np.zeros((SR - len(x),) + x.shape[1:], x.dtype)])
    v = meter.integrated_loudness(x); return v if np.isfinite(v) else -70.0
hpk = butter(2, 120, "hp", fs=SR, output="sos")
def loud100(x):                                   # the loudest 100 ms (rumble taken out), dB
    m = sosfilt(hpk, x.mean(1)); h = int(.1 * SR); 
    if len(m) < h: m = np.pad(m, (0, h - len(m)))
    c = np.cumsum(np.concatenate([[0], m ** 2])); r = (c[h::480] - c[:-h:480][:len(c[h::480])]) / h; return 10 * np.log10(r.max() + 1e-12)
def env(pts): ts, ds = zip(*sorted(pts)); return 10 ** (np.interp(np.arange(N) / SR, ts, ds) / 20)
# voice
VT = -18.0; v = np.zeros(N + SR, np.float32)
for p in T["pieces"]:
    x, _ = sf.read(f"cut/check/{p['id']}.wav"); x = x.astype(np.float32); x *= 10 ** ((VT - lufs(x)) / 20); i = int(round(p["t0"] * SR)); a = max(0, -i); v[i + a:i + len(x)] += x[a:]
v = v[:N]; voice = np.stack([v, v], 1); V100 = loud100(voice)
# music: MUSIC below. "land" puts a second of the song on an event time of reel.js (REEL.times); a 'lift' event raises it for half a second
MUSIC = {"file": "sound/music.wav", "land": (0.0, 0.0), "under": -15.5, "lift": -9.0}       # dB round the voice; land = (song second, film second or the name of a REEL.times entry)
mus = np.zeros((N, 2), np.float32)
if os.path.exists(MUSIC["file"]):
    song, at_ = MUSIC["land"]; at_ = X[at_] if isinstance(at_, str) else at_; S0 = song - at_; m = load(MUSIC["file"], max(0, S0), DUR + .2); lead = int(max(0, -S0) * SR); m = np.concatenate([np.zeros((lead, 2), np.float32), m])[:N]; m = np.pad(m, ((0, N - len(m)), (0, 0)))
    m *= 10 ** ((VT + 3 - lufs(m)) / 20); U, L = MUSIC["under"], MUSIC["lift"]; pts = [(0, U)]
    for e in EV["events"]:
        if e["kind"] == "lift": t = e["t"]; pts += [(t - .05, U), (t, L), (t + .5, L), (t + .8, U)]
        if e["kind"] == "hush": t = e["t"]; pts += [(t - .08, U), (t, -40)]                     # silent until the next 'drop'
        if e["kind"] == "drop": t = e["t"]; pts += [(t - .02, -40), (t + .08, L), (t + .5, L), (t + .9, U)]
    pts += [(DUR - .25, U), (DUR - .02, -30), (DUR, -60)]; mus = m * env(pts)[:, None].astype(np.float32); lo = butter(2, 1800, "lp", fs=SR, output="sos"); low = np.stack([sosfilt(lo, mus[:, c]) for c in (0, 1)], 1); mus = low + (mus - low) * 10 ** (-3.5 / 20)
# effects (v2, 30 Nov): only Ali's own click.mp3 / enter_sound.mp3 for emphasis and soft air for moves, his typing for typing. No booms, no marker,
# no pops, nothing synthesized. Every cue lands on ONE level: its loudest 80 ms, UNDER dB below the voice's loudest 80 ms.
A = os.path.expanduser("~/Desktop/MY VIDEO EDITING STUFF/Ali_BG_MUSIC/"); GUST = os.path.expanduser("~/.local/share/talkinghead_yap/gust.wav")
UNDER, PEAK_OVER = 23.0, 15.0                                 # dB under the voice; a click's peak may stand at most this far over its own level
hp150 = butter(2, 160, "hp", fs=SR, output="sos"); lp = lambda f: butter(2, f, "lp", fs=SR, output="sos")
WIN = .08
kw1 = pyln.Meter(SR)._filters
def kweight(x):
    y = x.mean(1).astype(float)
    for f in kw1.values(): y = f.apply_filter(y)
    return y
def l200(x):                                                 # loudest 80 ms: phone-weighted (120 Hz high-pass) and full range, whichever is louder
    out = []
    for y in (kweight(x), sosfilt(butter(2, 120, "hp", fs=SR, output="sos"), kweight(x))):
        h = int(WIN * SR); y = np.pad(y, (h, h)); c = np.cumsum(np.concatenate([[0], y ** 2])); r = (c[h:] - c[:-h]) / h; out.append(10 * np.log10(r.max() + 1e-14))
    return max(out)
V80 = l200(voice); ONE = lufs(voice) - 16.7          # the level approved on v2, tied to the voice loudness (a compressed voice has lower peaks)
SND = {  # name: (file, start, dur, low-pass Hz, what is lined up with the cue)
 "click": (A + "click.mp3", .140, .16, 10000, "peak"), "enter": (A + "enter_sound.mp3", .030, .20, 9000, "peak"),
 "air1": (A + "woosh_1.mp3", .05, .50, 5000, "peak"), "air2": (A + "woosh_2.mp3", .0, .28, 5000, "peak"), "gust": (GUST, None, .90, 6000, "peak"), "gust_s": (GUST, None, .42, 6000, "peak"),
 "type": (A + "typing.mp3", .45, .62, 8000, "start"), "type2": (A + "typing.mp3", 1.50, .62, 8000, "start")}
def sound(name):
    f, a, d, cut, how = SND[name]
    if a is None:                                            # the gust: a window round its loudest moment
        y = load(f); e = np.array([np.sqrt((y[j:j + 960] ** 2).mean()) for j in range(0, len(y) - 960, 960)]); p = e.argmax() * 960; s = max(0, p - int(d * .55 * SR)); y = y[s:s + int(d * SR)]
    else: y = load(f, a, d)
    y = sosfilt(hp150, y, axis=0); y = sosfilt(lp(cut), y, axis=0)
    n = len(y); fi, fo = (int(.004 * SR), int(.05 * SR)) if name in ("click", "enter", "type", "type2") else (int(n * .30), int(n * .45))
    w = np.ones(n); w[:fi] *= np.sin(np.linspace(0, np.pi / 2, fi)) ** 2; w[-fo:] *= np.cos(np.linspace(0, np.pi / 2, fo)) ** 2; y = y * w[:, None]
    y *= 10 ** ((ONE - l200(y)) / 20); c = 10 ** ((ONE + PEAK_OVER) / 20); pk = np.abs(y).max()       # level it; a click that still pokes out is turned down, never squashed
    if pk > c: y *= c / pk
    e = np.array([np.sqrt((y[j:j + 120] ** 2).mean()) for j in range(0, max(1, n - 120), 120)]); return y.astype(np.float32), (e.argmax() * 120 / SR if how == "peak" else 0.0)
ROT = {"click": ["click", "enter"], "air": ["gust", "air1", "air2"], "soft": ["gust_s", "air2"], "type": ["type", "type2"]}; cnt, CUES = {}, []
for e in EV["events"]:
    if e["kind"] not in ROT: continue
    r = ROT[e["kind"]]; k = cnt.get(e["kind"], 0); cnt[e["kind"]] = k + 1; n = r[k % len(r)]
    if CUES and CUES[-1][1] == n and len(r) > 1: cnt[e["kind"]] += 1; n = r[(k + 1) % len(r)]          # never the same sound twice in a row
    CUES.append((e["t"], n))
fx = np.zeros((N + 2 * SR, 2), np.float32); bank = {k: sound(k) for k in SND}; os.makedirs("sound/bank", exist_ok=True); [sf.write(f"sound/bank/{k}.wav", v_[0] * 4, SR, subtype='FLOAT') for k, v_ in bank.items()]; placed = []
for t, k in CUES:
    y, pt = bank[k]; i = int(round((t - pt) * SR)); s0 = max(0, -i); fx[i + s0:i + len(y)] += y[s0:]; placed.append((t, k, i + s0, i + len(y)))
fx = fx[:N]; fx[-int(.10 * SR):] *= np.linspace(1, 0, int(.10 * SR))[:, None]
# the finished effects stem, cue by cue: nothing above ONE + 0.5 dB (cues that overlap are turned down together)
lv = []
for t, k, a, b in placed:
    seg = fx[max(0, a - 2400):b + 2400]; L = l200(seg)
    if L > ONE + .5: fx[max(0, a):b] *= 10 ** ((ONE - L) / 20)
for t, k, a, b in placed: lv.append(round(l200(fx[max(0, a):min(N, b)]) - ONE, 1))
from collections import Counter
print(len(CUES), "cues", dict(Counter(k for _, k in CUES)), "| same sound twice in a row:", sum(CUES[i][1] == CUES[i + 1][1] for i in range(len(CUES) - 1)))
print("level against ONE, every cue (dB): min", min(lv), "max", max(lv)); print("peak of the effects stem %.1f dBFS, voice peak %.1f" % (20 * np.log10(np.abs(fx).max()), 20 * np.log10(np.abs(voice).max())))
mix = voice + mus + fx
# master: -14 LUFS, true peak under -1
def limit(x, ceil):
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    up = np.abs(x).max(1); g = np.minimum(1, ceil / np.maximum(maximum_filter1d(up, int(.006 * SR)), 1e-9)); g = uniform_filter1d(g, int(.006 * SR)); return x * g[:, None]
for _ in range(4):
    mix *= 10 ** ((-14.0 - lufs(mix)) / 20); mix = limit(mix, 10 ** (-1.9 / 20))
G = 1.0
sf.write("sound/mix.wav", mix, SR, subtype="PCM_24"); os.makedirs("sound/stems", exist_ok=True)
for n_, s_ in (("voice", voice), ("music", mus), ("sfx", fx)): sf.write(f"sound/stems/{n_}.wav", s_, SR, subtype="PCM_24")
sp = [(int(p["s0"] * SR), int(p["s1"] * SR)) for p in T["pieces"]]
print("LUFS", round(lufs(mix), 2), "peak", round(20 * np.log10(np.abs(mix).max()), 2), "| voice", round(lufs(voice), 1), "music", round(lufs(mus), 1), "sfx", round(lufs(fx), 1), "| V80", round(V80, 1), "ONE", round(ONE, 1))
print("music under lines:", [round(lufs(mus[a:b]) - VT - 3, 1) for a, b in sp])
json.dump([(round(t, 2), k) for t, k in CUES], open("sound/sfx_log.json", "w"))
