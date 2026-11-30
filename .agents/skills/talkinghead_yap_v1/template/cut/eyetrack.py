# his eyes on every frame (Apple Vision) -> cut/eyetrack.json : the plates and the joins hold them still
import json, os, subprocess, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/.."); os.makedirs("cut/eyes", exist_ok=True); T = json.load(open("cut/timing.json")); out = {}
from PIL import Image
def med(v, w=2): v = np.array(v); return np.array([np.median(v[max(0, i - w):i + w + 1]) for i in range(len(v))])
def smooth(v, s=1.6): r = int(4 * s); k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum(); return np.convolve(np.pad(v, r, mode="edge"), k, "valid")
for p in T["pieces"]:
    f = f"cut/eyes/{p['id']}.json"; W, H = Image.open(f"film/frames/{p['id']}/0000.jpg").size
    with open(f, "w") as o: subprocess.run(["tools/eyes", f"film/frames/{p['id']}"], stdout=o, stderr=subprocess.DEVNULL, check=True)
    E = json.load(open(f)); idx, X, Y, D = [], [], [], []
    for k in range(p["frames"]):
        q = E.get(f"{k:04d}.jpg") or []
        if not q: continue
        a, b = max(q, key=lambda r: abs(r[1][0] - r[0][0])); d = abs(b[0] - a[0]) * W
        if d < W * .045: continue
        idx.append(k); X.append((a[0] + b[0]) / 2 * W); Y.append((a[1] + b[1]) / 2 * H); D.append(d)
    if not idx: raise SystemExit(f"{p['id']}: no face found")
    kk = np.arange(p["frames"]); x, y, d = smooth(np.interp(kk, idx, med(X))), smooth(np.interp(kk, idx, med(Y))), smooth(np.interp(kk, idx, med(D, 4)), 4)
    out[p["id"]] = [[round(float(a), 1), round(float(b), 1), round(float(c), 1)] for a, b, c in zip(x, y, d)]; print(p["id"], p["frames"], "missing", p["frames"] - len(idx), f"x {x.mean():.0f} y {y.mean():.0f} eye distance {d.mean():.0f}", flush=True)
json.dump(out, open("cut/eyetrack.json", "w"))
