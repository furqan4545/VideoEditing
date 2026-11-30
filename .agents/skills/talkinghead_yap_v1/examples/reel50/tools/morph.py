# 6-frame optical-flow morphs at the face-to-face joins (A keeps playing, B is already playing, the pixels travel from one to the other)
# run: python tools/morph.py  -> film/frames/mj_<A>_<B>/00..05.jpg + film/morph.js
import cv2, numpy as np, json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/..")
T = json.load(open("cut/timing.json")); P = {p["id"]: p for p in T["pieces"]}; ids = [p["id"] for p in T["pieces"]]
PAIRS = [("L1", "L2a"), ("L2a", "L2b"), ("L2b", "L3a"), ("L3a", "L3b"), ("L3b", "L4a"), ("L5a", "L5b"), ("L5b", "L6a"), ("L8a", "L8b"), ("L8b", "L9")]
N = 6; out = []
def fi(p, tq): return int(np.clip(p["pad"] + round((tq - p["t0"]) * 30), 0, p["frames"] - 1))
def load(pid, k): return cv2.imread(f"film/frames/{pid}_p/{k:04d}.jpg")
def morph(A, B, u):
    s = 3; a = cv2.resize(A, None, fx=1 / s, fy=1 / s, interpolation=cv2.INTER_AREA); b = cv2.resize(B, None, fx=1 / s, fy=1 / s, interpolation=cv2.INTER_AREA)
    ga, gb = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(1)
    f = dis.calc(ga, gb, None); r = dis.calc(gb, ga, None)
    up = lambda q: cv2.resize(cv2.GaussianBlur(q, (0, 0), 9), (A.shape[1], A.shape[0]), interpolation=cv2.INTER_LINEAR) * s
    f, r = up(f), up(r); h, w = A.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    wa = cv2.remap(A, xx - f[..., 0] * u, yy - f[..., 1] * u, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    wb = cv2.remap(B, xx - r[..., 0] * (1 - u), yy - r[..., 1] * (1 - u), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    k = np.clip((u - .5) * 1.5 + .5, 0, 1)
    return (wa.astype(np.float32) * (1 - k) + wb.astype(np.float32) * k).astype(np.uint8)
for a, b in PAIRS:
    A, B = P[a], P[b]; J = round((A["s1"] + B["s0"]) / 2 * 30); d = f"film/frames/mj_{a}_{b}"; os.makedirs(d, exist_ok=True)
    for i in range(N):
        tq = (J - N // 2 + i) / 30; u = (i + 1) / (N + 1); u = u * u * (3 - 2 * u)
        cv2.imwrite(f"{d}/{i:02d}.jpg", morph(load(a, fi(A, tq)), load(b, fi(B, tq)), u), [1, 93])
    out.append({"a": a, "b": b, "j": J, "n": N})
# the inner joins (a pause closed inside one line)
for p in T["pieces"]:
    for x in p["joins"]:
        if p["id"] in ("L7", "L6b"): continue
        J = round(x * 30); d = f"film/frames/mj_{p['id']}_in"; os.makedirs(d, exist_ok=True)
        for i in range(N):
            f0, f1 = fi(p, (J - 4) / 30), fi(p, (J + 4) / 30); u = (i + 1) / (N + 1); u = u * u * (3 - 2 * u)
            cv2.imwrite(f"{d}/{i:02d}.jpg", morph(load(p["id"], f0), load(p["id"], f1), u), [1, 93])
        out.append({"a": p["id"], "b": "in", "j": J, "n": N})
open("film/morph.js", "w").write("window.MORPH = " + json.dumps(out) + ";\n"); print(out)
