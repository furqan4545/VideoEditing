# 4. Voice track: his filmed lines (1.10x) + his AI voice (1.15x), no pause over 0.2 s. -> vo/vo_final.wav, vo/face.json (where each
#    filmed line sits, so his lips stay in sync).
from common import *
import json, numpy as np, soundfile as sf
def rms(x, h=480): n = len(x) // h; return 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9)
def edges(x, th=-40, lead=.03, tail=.05):
    on = np.where(rms(x) > th)[0]; return max(0, on[0] * 480 - int(lead * SR)), min(len(x), (on[-1] + 1) * 480 + int(tail * SR))
def tight(x, mx=.17, th=-32):                            # caps every pause inside a part
    s = rms(x) < th; out, i, cur, n, cuts = [], 0, 0, len(s), 0
    while i < n:
        if s[i]:
            j = i
            while j < n and s[j]: j += 1
            if i > 0 and j < n and (j - i) * .01 > mx: h = int(mx * SR / 2); out.append((cur, i * 480 + h)); cur = j * 480 - h; cuts += 1
            i = j
        else: i += 1
    out.append((cur, len(x))); xf = int(.008 * SR); seg = []
    for k, (a, b) in enumerate(out):
        y = x[a:b].copy()
        if k: y[:xf] *= np.linspace(0, 1, xf)
        if k < len(out) - 1: y[-xf:] *= np.linspace(1, 0, xf)
        seg.append(y)
    return np.concatenate(seg), cuts
def fade(x): x = x.copy(); n = int(.006 * SR); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); return x
P, inside = {}, {}
for i, f in enumerate(reel.FACE):
    ff("-ss", f"{f['a'] + LATE:.4f}", "-t", f"{f['b'] - f['a']:.4f}", "-i", f"takes/{f['take']}_plus.wav", "-af", f"atempo={HIS}", "-ar", SR, "-ac", "1", "vo/_f.wav")
    x, _ = sf.read("vo/_f.wav"); e0, e1 = edges(x); P[f["id"]] = fade(x[e0:e1]); inside[f["id"]] = (f["a"] - f0(i)) / HIS + e0 / SR
for p, k in reel.AI.items():
    ff("-i", f"vo/{p}/final/take{k}_studio.wav", "-af", f"atempo={AI_SPEED}", "-ar", SR, "-ac", "1", "vo/_a.wav"); y, _ = sf.read("vo/_a.wav"); e0, e1 = edges(y); y, c = tight(y[e0:e1]); P[p] = fade(y); print(p, "%.2f s" % (len(y) / SR), c, "pauses capped")
G = np.zeros(int((GAP - .08) * SR)); out, pos, T = [], 0.0, {}
for n in reel.ORDER:
    if out: out.append(G); pos += len(G) / SR
    T[n] = round(pos, 4); out.append(P[n]); pos += len(P[n]) / SR
y = np.concatenate(out); sf.write("vo/vo_final.wav", y, SR, subtype="PCM_24")
json.dump({"at": T, "face": {n: {"t": T[n], "inFrames": round(inside[n], 4), "len": round(len(P[n]) / SR, 4)} for n in inside}, "dur": len(y) / SR}, open("vo/face.json", "w"), indent=1)
for q in ("vo/_f.wav", "vo/_a.wav"): os.path.exists(q) and os.remove(q)
print("voice %.2f s:" % (len(y) / SR), " ".join(f"{k}@{v:.2f}" for k, v in T.items()))
