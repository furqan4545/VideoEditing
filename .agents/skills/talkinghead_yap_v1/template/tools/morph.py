# the joins: 6-frame optical-flow morphs between neighbouring lines (both keep playing, the pixels travel), and inside a line where a pause was closed
# run: $PY tools/morph.py  -> film/frames/mj_<A>_<B>/00..05.jpg + film/morph.js
import cv2, numpy as np, json, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/.."); sys.path.insert(0, "cut")
from lines import COVERED
T = json.load(open("cut/timing.json")); PS = T["pieces"]; N = 6; out = []
fi = lambda p, tq: int(np.clip(p["pad"] + round((tq - p["t0"]) * 30), 0, p["frames"] - 1)); load = lambda pid, k: cv2.imread(f"film/frames/{pid}_p/{k:04d}.jpg")
def morph(A, B, u):
    s = 3; a, b = (cv2.cvtColor(cv2.resize(q, None, fx=1 / s, fy=1 / s, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for q in (A, B)); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(1)
    up = lambda q: cv2.resize(cv2.GaussianBlur(q, (0, 0), 9), (A.shape[1], A.shape[0]), interpolation=cv2.INTER_LINEAR) * s; f, r = up(dis.calc(a, b, None)), up(dis.calc(b, a, None)); h, w = A.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    wa = cv2.remap(A, xx - f[..., 0] * u, yy - f[..., 1] * u, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); wb = cv2.remap(B, xx - r[..., 0] * (1 - u), yy - r[..., 1] * (1 - u), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); k = np.clip((u - .5) * 1.5 + .5, 0, 1)
    return (wa.astype(np.float32) * (1 - k) + wb.astype(np.float32) * k).astype(np.uint8)
ease = lambda i: (lambda u: u * u * (3 - 2 * u))((i + 1) / (N + 1))
for A, B in zip(PS, PS[1:]):
    if A["id"] in COVERED or B["id"] in COVERED: continue
    J = round((A["s1"] + B["s0"]) / 2 * 30); d = f"film/frames/mj_{A['id']}_{B['id']}"; os.makedirs(d, exist_ok=True)
    for i in range(N): tq = (J - N // 2 + i) / 30; cv2.imwrite(f"{d}/{i:02d}.jpg", morph(load(A["id"], fi(A, tq)), load(B["id"], fi(B, tq)), ease(i)), [1, 93])
    out.append({"a": A["id"], "b": B["id"], "j": J, "n": N})
for p in PS:
    for q, x in enumerate(p["joins"]):
        if p["id"] in COVERED: continue
        J = round(x * 30); b = f"in{q}"; d = f"film/frames/mj_{p['id']}_{b}"; os.makedirs(d, exist_ok=True)
        for i in range(N): cv2.imwrite(f"{d}/{i:02d}.jpg", morph(load(p["id"], fi(p, (J - 4) / 30)), load(p["id"], fi(p, (J + 4) / 30)), ease(i)), [1, 93])
        out.append({"a": p["id"], "b": b, "j": J, "n": N})
open("film/morph.js", "w").write("window.MORPH = " + json.dumps(out) + ";\n"); print(len(out), "joins")
