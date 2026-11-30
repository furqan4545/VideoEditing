# Reel 50 mix: his raw voice (1.10x, one gain per line) + Tame Impala "The Less I Know The Better" instrumental (guitar alone under the
# hook, the full band lands on "works") + real effects from the comp's own event list, all at one level under the voice.
# run: ~/.local/share/earshot/.venv/bin/python sound/mix50.py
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
    x, _ = sf.read(f"cut/check_studio/{p['id']}.wav"); x = x.astype(np.float32); x *= 10 ** ((VT - lufs(x)) / 20); i = int(round(p["t0"] * SR)); a = max(0, -i); v[i + a:i + len(x)] += x[a:]
v = v[:N]; voice = np.stack([v, v], 1); V100 = loud100(voice)
# music: song second = film second + S0; the band comes in on "works"
S0 = 10.16 - (X["works"] + 0.06)
m = load("sound/less.wav", S0, DUR + .2)[:N]; m = np.pad(m, ((0, N - len(m)), (0, 0)))
i = int((X["works"] + .1) * SR); m *= 10 ** ((VT + 3 - lufs(m[i:i + 8 * SR])) / 20)
UN, IN, LIFT = -15.5, -6.5, -9.0                       # under his lines; the quiet guitar intro; the lifts on the big moves
w = X["works"]
pts = [(0, IN), (w - .25, IN), (w - .02, IN - 2), (w, -7.5), (w + .45, -8.5), (w + .8, UN), (X["open"] - .05, UN), (X["open"], LIFT), (X["open"] + .5, LIFT), (X["open"] + .8, UN),
       (X["q"][0] - .1, UN), (X["q"][0] + .1, UN - 2), (X["right"] - .15, UN - 2), (X["right"] - .05, -40), (X["paper"] - .02, -40), (X["paper"] + .10, LIFT + 1), (X["paper"] + .45, LIFT), (X["paper"] + .8, UN),
       (X["dark"], UN), (X["dark"] + .1, LIFT - 2), (X["dark"] + .5, UN), (X["spend"], UN), (X["iris"] - .06, UN), (X["iris"], -40), (X["iris"] + .38, -40), (X["iris"] + .46, LIFT + 1), (X["iris"] + .8, LIFT - 1), (X["iris"] + 1.2, UN),
       (X["com"], UN), (DUR - .25, UN), (DUR - .02, -30), (DUR, -60)]
mus = m * env(pts)[:, None].astype(np.float32)
lo = butter(2, 1800, "lp", fs=SR, output="sos"); low = np.stack([sosfilt(lo, mus[:, c]) for c in (0, 1)], 1); mus = low + (mus - low) * 10 ** (-3.5 / 20)       # leave room for his consonants
# effects (v2, 30 Nov): only Ali's own click.mp3 / enter_sound.mp3 for emphasis and soft air for moves, his typing for typing. No booms, no marker,
# no pops, nothing synthesized. Every cue lands on ONE level: its loudest 80 ms, UNDER dB below the voice's loudest 80 ms.
A = os.path.expanduser("~/Desktop/MY VIDEO EDITING STUFF/Ali_BG_MUSIC/"); GUST = "sound/kit/WHSH_Airy-Whoosh Wind Gust 11_RSCPC_DW.wav"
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
ev = {}
for e in EV["events"]: ev.setdefault(e["note"], []).append(e["t"])
W = X["works"]; Q = X["q"]
CUES = [(ev["hook card"][0], "air2"), (X["suck"] + .28, "air1"), (X["pill"] + .04, "enter"), (X["wall"] + .14, "gust"),
 (ev["ad off"][0], "click"), (ev["ad off"][5], "enter"), (X["fall"] + .22, "air1"), (W + .05, "click"),
 (X["cal"] + .06, "enter"), (X["page"] + .16, "gust"), (X["n1100"] + .30, "gust_s"), (X["scroll"] + .45, "gust"), (X["five"] + .06, "click"), (X["since"] + .24, "gust_s"), (X["lift"] + .20, "air2"),
 (X["open"] + .10, "air1"), (X["len"] + .03, "enter"), (X["cal2"] + .36, "click"), (X["back"] + .24, "gust"),
 (X["weak"] + .04, "enter"), (Q[0] + .04, "click"), (Q[4] + .04, "enter"), (X["right"] + .06, "click"), (X["before"] + .05, "enter"), (X["paper"] + .20, "gust"),
 (X["scanC"] + .46, "click"), (X["turn"] + .48, "air2"), (X["match"] + .14, "gust_s"), (X["done"] + .05, "enter"), (X["dark"] + .22, "air1"), (X["dark"] + .46, "type2"),
 (X["meta"] + .05, "click"), (X["tik"] + .05, "enter"), (X["goo"] + .05, "click"), (X["lin"] + .05, "enter"), (X["spend"] + .14, "click"), (X["iris"] + .34, "gust"), (X["repo"] + .06, "enter"), (X["repo"] + .72, "gust_s"),
 (X["free"] + .05, "click"), (X["cl"] + .05, "enter"), (X["cx"] + .05, "click"), (X["cu"] + .05, "enter"), (X["type"], "type"), (X["type"] + .66, "click")]
fx = np.zeros((N + 2 * SR, 2), np.float32); bank = {k: sound(k) for k in SND}; os.makedirs("sound/bank3", exist_ok=True); [sf.write(f"sound/bank3/{k}.wav", v_[0] * 4, SR, subtype='FLOAT') for k, v_ in bank.items()]; placed = []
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
sf.write("sound/mix50_v3.wav", mix, SR, subtype="PCM_24"); os.makedirs("sound/stems_v3", exist_ok=True)
for n_, s_ in (("voice", voice), ("music", mus), ("sfx", fx)): sf.write(f"sound/stems_v3/{n_}.wav", s_, SR, subtype="PCM_24")
sp = [(int(p["s0"] * SR), int(p["s1"] * SR)) for p in T["pieces"]]
print("LUFS", round(lufs(mix), 2), "peak", round(20 * np.log10(np.abs(mix).max()), 2), "| voice", round(lufs(voice), 1), "music", round(lufs(mus), 1), "sfx", round(lufs(fx), 1), "| V80", round(V80, 1), "ONE", round(ONE, 1), "| S0", round(S0, 3))
print("music under lines:", [round(lufs(mus[a:b]) - VT - 3, 1) for a, b in sp])
json.dump([(round(t, 2), k) for t, k in CUES], open("sound/sfx_log.json", "w"))
