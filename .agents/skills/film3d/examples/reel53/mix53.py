# Reel 53 mix: Ali's studio voice + Timeless (Instrumental), its breakdown under the projector joke, its drop on 'Then, apps.' + his own click / enter / typing sounds and soft air,
# all at one very low level (reel 50 v2's approved numbers: every cue 23 dB under the voice's loudest 80 ms).
# run: ~/.local/share/earshot/.venv/bin/python sound/mix52.py
import json, os, subprocess
from collections import Counter
import numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import butter, sosfilt
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/..")
SR = 48000; s = open("film/timing.js").read(); TM = json.loads(s[s.index("{"):s.rindex("}") + 1]); DUR = TM["dur"]; N = int(round(DUR * SR)); LN = TM["lines"]; EV = json.load(open("sound/events.json"))
meter = pyln.Meter(SR); tt = np.arange(N) / SR
def Wt(key, w, nth=0):
    L = [x for x in TM["words"] if x[3] == key and x[0].lower().strip(".,?!:").startswith(w.lower())]; return (L[nth] if L else [0, LN[key][0]])[1]
def load(path, a=0.0, d=None):
    c = ["ffmpeg", "-v", "error", "-ss", f"{a:.4f}", "-i", path] + (["-t", f"{d:.4f}"] if d else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def lufs(x):
    if len(x) < SR: x = np.concatenate([x, np.zeros((SR - len(x),) + x.shape[1:], x.dtype)])
    v = meter.integrated_loudness(x); return v if np.isfinite(v) else -70.0
def env(pts): ts, ds = zip(*sorted(pts)); return 10 ** (np.interp(tt, ts, ds) / 20)
# ---- voice
VT = -18.0; y, _ = sf.read("audio/voice.wav"); y = y.astype(np.float32); y *= 10 ** ((VT - lufs(y)) / 20); v = np.zeros(N, np.float32); v[:min(N, len(y))] = y[:N]; voice = np.stack([v, v], 1)
# ---- music: Timeless (Instrumental), 120 BPM. Film 3.35 = the first drop (song 24.0); breakdown under the hall; the second drop (song 112.0) on "Then, apps."
A = os.path.expanduser("~/Desktop/MY VIDEO EDITING STUFF/Ali_BG_MUSIC/"); m = load(A + "Timeless (Instrumental).mp3"); xf = int(.35 * SR); mus = np.zeros((N, 2), np.float32)
d1, hall, d2 = LN["vote"][0] - .03, LN["proj"][0] - .05, LN["apps"][0] + .02
SEG = [(0.0, hall, 24.0 - d1, -18.0), (hall, d2, 112.0 - d2, -20.0), (d2, DUR, 112.0 - d2, -18.0)]   # film from, film to, track offset, bed level
for k, (f0, f1, off, lv) in enumerate(SEG):
    a, b = int(f0 * SR), min(N, int(f1 * SR) + (xf if k == 0 else 0)); i0 = int((f0 + off) * SR); src = m[i0:i0 + (b - a)].copy()
    if len(src) < b - a: src = np.pad(src, ((0, b - a - len(src)), (0, 0)))
    if k == 1: src[:xf] *= np.sin(np.linspace(0, np.pi / 2, xf))[:, None]
    if k == 0: src[-xf:] *= np.cos(np.linspace(0, np.pi / 2, xf))[:, None]
    if k == 2: n = int(.01 * SR); src[:n] *= np.linspace(0, 1, n)[:, None]
    src *= 10 ** ((lv - lufs(src)) / 20); mus[a:a + len(src)] += src
UN = -12.5                                                    # under his lines, against the beds above
LIFT = lambda t, d, up: [(t - .12, UN), (t, UN + up), (t + d, UN + up * .8), (t + d + .5, UN)]
pts = [(0, UN + 4), (.5, UN + 3), (1.4, UN + 1)]
for t, d, up in [(d1, .6, 4), (Wt("vote", "sixty") - .05, .5, 4), (Wt("brand", "apple") - .1, .5, 3), (LN["unix"][0] - .2, .6, 4), (Wt("unix", "clone"), .4, 3), (Wt("unix", "the", 1) - .1, .7, 4), (LN["chip"][0] - .15, .6, 5), (Wt("chip", "forty"), .6, 4), (Wt("chip", "heavier"), .4, 3),
                 (LN["mem"][0] - .1, .6, 4), (Wt("mem", "five"), .6, 5), (LN["lag"][0] - .15, .6, 4), (Wt("lag", "fifty"), .5, 3), (d2, .9, 5), (Wt("apps", "can"), .4, 3), (LN["ai"][0] - .1, .7, 4), (Wt("ai", "first"), .5, 3), (LN["linux"][0] - .1, .6, 4), (Wt("linux", "macbook"), .5, 4),
                 (Wt("games", "expand"), .7, 4), (Wt("games", "mac"), .8, 5), (LN["send"][0] - .05, .6, 4)]: pts += LIFT(t, d, up)
bc = Wt("proj", "because") - .1
pts += [(bc - .25, UN), (bc, UN - 10), (bc + .4, -38), (d2 - .05, -42), (d2 - .005, -42)]                              # "because it just won't connect": nothing
pts += [(LN["send"][1] - .05, UN), (DUR - .5, UN + 1), (DUR - .02, UN - 4), (DUR, UN - 6)]
pts = sorted(pts); q = [];                                     # drop points that land inside a hush
for p in pts: q.append(p)
mus = mus * env(q)[:, None].astype(np.float32)
lo = butter(2, 1800, "lp", fs=SR, output="sos"); low = np.stack([sosfilt(lo, mus[:, c]) for c in (0, 1)], 1).astype(np.float32); mus = low + (mus - low) * 10 ** (-3.0 / 20)     # leave room for his consonants
def seg_l(x, a, b): return lufs(x[int(a * SR):int(b * SR)])
worst = max((seg_l(mus, a, b) - seg_l(voice, a, b), k) for k, (a, b, _) in LN.items()); print("closest line: music %.1f LU under the voice (%s)" % (-worst[0], worst[1]))
if -worst[0] < 15.0: mus *= 10 ** ((-15.3 - worst[0]) / 20); print("  score lowered to keep 15 LU")
# ---- effects
GUST = "sound/kit/WHSH_Airy-Whoosh Wind Gust 11_RSCPC_DW.wav"; UNDER, PEAK_OVER = 23.0, 15.0
hp150 = butter(2, 160, "hp", fs=SR, output="sos"); lp = lambda f: butter(2, f, "lp", fs=SR, output="sos"); WIN = .08; kw1 = pyln.Meter(SR)._filters
def kweight(x):
    z = x.mean(1).astype(float)
    for f in kw1.values(): z = f.apply_filter(z)
    return z
def l80(x):
    out = []
    for z in (kweight(x), sosfilt(butter(2, 120, "hp", fs=SR, output="sos"), kweight(x))):
        h = int(WIN * SR); z = np.pad(z, (h, h)); c = np.cumsum(np.concatenate([[0], z ** 2])); r = (c[h:] - c[:-h]) / h; out.append(10 * np.log10(r.max() + 1e-14))
    return max(out)
V80 = l80(voice); ONE = V80 - UNDER
SND = {"click": (A + "click.mp3", .140, .16, 10000, "peak"), "enter": (A + "enter_sound.mp3", .030, .20, 9000, "peak"), "air1": (A + "woosh_1.mp3", .05, .50, 5000, "peak"), "air2": (A + "woosh_2.mp3", .0, .28, 5000, "peak"),
       "gust": (GUST, None, .90, 6000, "peak"), "gust_s": (GUST, None, .42, 6000, "peak"), "type": (A + "typing.mp3", .45, .62, 8000, "start"), "type2": (A + "typing.mp3", 1.50, .62, 8000, "start")}
def sound(name):
    f, a, d, cut, how = SND[name]
    if a is None:
        z = load(f); e = np.array([np.sqrt((z[j:j + 960] ** 2).mean()) for j in range(0, len(z) - 960, 960)]); p = e.argmax() * 960; s_ = max(0, p - int(d * .55 * SR)); z = z[s_:s_ + int(d * SR)]
    else: z = load(f, a, d)
    z = sosfilt(hp150, z, axis=0); z = sosfilt(lp(cut), z, axis=0); n = len(z); fi, fo = (int(.004 * SR), int(.05 * SR)) if name in ("click", "enter", "type", "type2") else (int(n * .30), int(n * .45))
    w = np.ones(n); w[:fi] *= np.sin(np.linspace(0, np.pi / 2, fi)) ** 2; w[-fo:] *= np.cos(np.linspace(0, np.pi / 2, fo)) ** 2; z = z * w[:, None]
    z *= 10 ** ((ONE - l80(z)) / 20); c = 10 ** ((ONE + PEAK_OVER) / 20); pk = np.abs(z).max()
    if pk > c: z *= c / pk
    e = np.array([np.sqrt((z[j:j + 120] ** 2).mean()) for j in range(0, max(1, n - 120), 120)]); return z.astype(np.float32), (e.argmax() * 120 / SR if how == "peak" else 0.0)
CUES = []; airs = ["gust", "air1", "air2", "gust_s"]; ai = 0; taps = ["click", "enter"]; ti = 0; typ = ["type", "type2"]; yi = 0; last = -9; lastk = None
for e in EV:
    k, t, d = e["kind"], e["t"], e.get("dur") or 0
    if k in ("quiet",): continue
    if k in ("whip", "dive", "pullout"):
        nm = airs[ai % 4]; ai += 1; t2 = t + (min(d * .5, .45) if k != "dive" else max(.1, d - .12))
        if nm == lastk: nm = airs[ai % 4]; ai += 1
    elif k == "type": nm = typ[yi % 2]; yi += 1; t2 = t
    elif k == "pulse": nm = "gust_s" if lastk != "gust_s" else "air2"; t2 = t + .15
    else:
        nm = taps[ti % 2]; ti += 1; t2 = t + .02
        if t2 - last < .16: ti -= 1; continue
        if nm == lastk: nm = taps[ti % 2]; ti += 1
    CUES.append((t2, nm)); last = t2; lastk = nm
fx = np.zeros((N + 2 * SR, 2), np.float32); bank = {k: sound(k) for k in SND}; placed = []
for t, k in CUES:
    z, pt = bank[k]; i = int(round((t - pt) * SR)); s0 = max(0, -i); pn = ((len(placed) % 3) - 1) * (.35 if k in ('air1', 'air2', 'gust', 'gust_s') else .15); z = z * np.array([1 - max(0, pn), 1 + min(0, pn)], np.float32); fx[i + s0:i + len(z)] += z[s0:]; placed.append((t, k, i + s0, i + len(z)))
fx = fx[:N]; fx[-int(.10 * SR):] *= np.linspace(1, 0, int(.10 * SR))[:, None]
for t, k, a, b in placed:
    L = l80(fx[max(0, a - 2400):b + 2400])
    if L > ONE + .5: fx[max(0, a):b] *= 10 ** ((ONE - L) / 20)
lv = [round(l80(fx[max(0, a):min(N, b)]) - ONE, 1) for t, k, a, b in placed]
print(len(CUES), "cues", dict(Counter(k for _, k in CUES)), "| same twice in a row:", sum(CUES[i][1] == CUES[i + 1][1] for i in range(len(CUES) - 1)))
print("level against ONE (dB): min", min(lv), "max", max(lv), "| fx peak %.1f dBFS, voice peak %.1f" % (20 * np.log10(np.abs(fx).max()), 20 * np.log10(np.abs(voice).max())))
mix = voice + mus + fx
def limit(x, ceil):
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    up = np.abs(x).max(1); g = np.minimum(1, ceil / np.maximum(maximum_filter1d(up, int(.006 * SR)), 1e-9)); g = uniform_filter1d(g, int(.006 * SR)); return x * g[:, None]
for _ in range(4): mix *= 10 ** ((-14.0 - lufs(mix)) / 20); mix = limit(mix, 10 ** (-1.9 / 20))
sf.write("sound/mix.wav", mix, SR, subtype="PCM_24"); os.makedirs("sound/stems", exist_ok=True)
for n_, s_ in (("voice", voice), ("music", mus), ("sfx", fx)): sf.write(f"sound/stems/{n_}.wav", s_, SR, subtype="PCM_24")
print("mix %.2f LUFS, peak %.2f | voice %.1f music %.1f sfx %.1f" % (lufs(mix), 20 * np.log10(np.abs(mix).max()), lufs(voice), lufs(mus), lufs(fx)))
print("music under each line:", {k: round(seg_l(mus, a, b) - seg_l(voice, a, b), 1) for k, (a, b, _) in LN.items()})
json.dump([(round(t, 2), k) for t, k in CUES], open("sound/sfx_log.json", "w"))
