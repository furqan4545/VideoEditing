#!/usr/bin/env python3
"""pose.py : where the phone camera was, seen from the object. Reads marks.json, writes pose.json and a picture to check it

  PY tools/pose.py me                          # film/clips/me/marks.json -> pose.json, look/pose_me_284.jpg
  PY tools/pose.py me --zoom 755,650 690,1030  # help with marking: zoomed windows with a ruler -> look/zoom.png (--frame 284)

marks.json: {"object": "macbook16", "frames": {"284": {"points": {"kb_tl": [723.5, 1085]}, "lines": {"lid_top": [[791, 651.7], [1079, 710]]}}}}
Point and edge names are in film/objects/OBJECT.json. A line is any visible piece of an edge, so corners hidden by a hand do
not matter. Two frames with the camera in different places give a much better lens than one. Aim for under 1.5 px on average."""
import argparse, json, os, sys
import cv2, numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("name"); ap.add_argument("--frame", type=int); ap.add_argument("--zoom", nargs="*"); a = ap.parse_args()
D = f"film/clips/{a.name}"; C = json.load(open(D + "/clip.json")); W, H = C["W"], C["H"]; os.makedirs("look", exist_ok=True)

if a.zoom:
    h, z = 36, 6; im = cv2.imread(f"{D}/c/{a.frame:04d}.jpg"); pad = cv2.copyMakeBorder(im, h, h, h, h, cv2.BORDER_CONSTANT, value=(60, 0, 60)); T = []
    for s in a.zoom:
        cx, cy = [int(float(v)) for v in s.split(",")]; c = cv2.resize(pad[cy:cy + 2 * h, cx:cx + 2 * h], None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC).astype(np.float32)
        c = np.clip((c - c.min()) * 255 / max(30, c.max() - c.min()), 0, 255).astype(np.uint8).copy()
        for k in range(-h, h):
            for ax, v in ((0, cx + k), (1, cy + k)):
                if v % 10: continue
                P_, big = (k + h) * z, v % 50 == 0; e = c.shape[0] if big else 8
                cv2.line(c, (P_, 0) if ax == 0 else (0, P_), (P_, e) if ax == 0 else (e, P_), (0, 255, 255), 1)
                if v % 20 == 0 or big: cv2.putText(c, str(v), (P_ + 1, 20) if ax == 0 else (9, P_ + 4), 0, .36, (0, 0, 255), 1, cv2.LINE_AA)
        cv2.rectangle(c, (0, 0), (c.shape[1] - 1, c.shape[0] - 1), (255, 255, 255), 1); T.append(c)
    while len(T) % 4: T.append(np.zeros_like(T[0]))
    cv2.imwrite("look/zoom.png", np.vstack([np.hstack(T[i:i + 4]) for i in range(0, len(T), 4)])); print("look/zoom.png"); sys.exit()

M = json.load(open(D + "/marks.json")); O = json.load(open(f"film/objects/{M['object']}.json")); F = M["frames"]; keys = list(F); parts = list(O.get("parts", {}))
def pts(names, ang):                                    # named points in object space, hinged parts opened by ang[part] degrees
    out = []
    for n in names:
        if n in O["points"]: out.append(O["points"][n]); continue
        for i, k in enumerate(parts):
            q = O["parts"][k]
            if n in q["points"]: out.append((R.from_rotvec(np.radians(ang[i] - q["rest"]) * np.array(q["axis"], float)).as_matrix() @ np.array(q["frame"]) @ np.array(q["points"][n])) + np.array(q["pivot"])); break
        else: sys.exit(f"{O['name']} has no point called {n}")
    return np.array(out, float)
def proj(X, rv, t, f):                                  # camera: x right, y down, z forward
    q = R.from_rotvec(rv).apply(X) + t; z = np.maximum(q[:, 2], .05); return np.stack([W / 2 + f * q[:, 0] / z, H / 2 + f * q[:, 1] / z], 1)
U = np.linspace(0, 1, 33)[:, None]; L35 = C.get("lens35") or 24; F0 = L35 * np.hypot(W, H) / 43.27 * 1.25   # video stabilisation crops about 1.25x
np_ = len(parts); nobs = sum(2 * len(v.get("points", {})) + 2 * len(v.get("lines", {})) for v in F.values()); wf = .2 if len(keys) > 1 else 2.0
def res(x, full=False):
    f, ang, out = x[0] * 1000, x[1:1 + np_] * 100, []
    for i, k in enumerate(keys):
        rv, t = x[1 + np_ + 6 * i:4 + np_ + 6 * i], x[4 + np_ + 6 * i:7 + np_ + 6 * i]; P = F[k].get("points", {})
        if P: out.append((proj(pts(list(P), ang), rv, t, f) - np.array(list(P.values()), float)).ravel())
        for n, (p0, p1) in F[k].get("lines", {}).items():
            A, B = pts(O["edges"][n], ang); p0, p1 = np.array(p0, float), np.array(p1, float); d = p1 - p0; l = np.hypot(*d); q = proj(A + (B - A) * U, rv, t, f) - p0
            s = q @ d / l / l; w = np.exp(-6 * np.minimum(9, np.maximum(0, np.maximum(-s, s - 1)))); e = q @ np.array([-d[1], d[0]]) / l; w = w / w.sum(); out.append(np.array([1.4 * (e @ w), 4 * (e * (s - .5)) @ w]))
    r = np.concatenate(out); return r if full else np.concatenate([r, [(x[0] * 1000 / F0 - 1) * 10 * wf], (ang - np.array([O["parts"][k]["rest"] for k in parts])) * .01 if np_ else []])
best = None
for yaw in (0, -.6, .6):
    for tilt in (.9, .2, -.5):
        for roll in (0, .4, -.4):
            x0 = [F0 / 1000] + [O["parts"][k]["rest"] / 100 for k in parts]
            for k in keys: x0 += list((R.from_euler("zyx", [roll, yaw, 0]) * R.from_euler("x", np.pi + tilt)).as_rotvec()) + [0, 0, .7]
            try: o = least_squares(res, x0, loss="soft_l1", f_scale=2, max_nfev=60)
            except ValueError: continue
            if best is None or o.cost < best.cost: best = o
    if best is not None and best.cost < nobs * .8: break
best = least_squares(res, best.x, loss="soft_l1", f_scale=2, max_nfev=300); x = best.x; r = res(x, True); rms = float(np.sqrt(np.mean(r ** 2)))
out = dict(object=M["object"], f=float(x[0] * 1000), W=W, H=H, angles={k: float(x[1 + i] * 100) for i, k in enumerate(parts)}, rms=rms, frames={})
for i, k in enumerate(keys):
    rv, t = x[1 + np_ + 6 * i:4 + np_ + 6 * i], x[4 + np_ + 6 * i:7 + np_ + 6 * i]; m = R.from_rotvec(rv).as_matrix(); out["frames"][k] = dict(R=m.tolist(), t=t.tolist(), eye=(-m.T @ t).tolist())
    im = cv2.imread(f"{D}/c/{int(k):04d}.jpg")
    for n, e in O["edges"].items():
        q = proj(pts(e, x[1:1 + np_] * 100), rv, t, x[0] * 1000).astype(int); cv2.line(im, tuple(map(int, q[0])), tuple(map(int, q[1])), (80, 255, 80), 2, cv2.LINE_AA)
    for n, p in F[k].get("points", {}).items(): cv2.circle(im, (round(p[0]), round(p[1])), 7, (0, 80, 255), 2, cv2.LINE_AA)
    cv2.imwrite(f"look/pose_{a.name}_{k}.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 90])
json.dump(out, open(D + "/pose.json", "w"), indent=1)
print(f"{O['name']}: {rms:.2f} px off on average, worst {np.abs(r).max():.1f} px; lens {out['f']:.0f} px ({2 * np.degrees(np.arctan(H / 2 / out['f'])):.0f} degrees tall); angles {({k: round(v, 1) for k, v in out['angles'].items()})}")
for k, v in out["frames"].items(): print(f"  frame {k}: camera {np.linalg.norm(v['eye']) * 100:.0f} cm from the object, at {np.round(v['eye'], 3).tolist()}; check look/pose_{a.name}_{k}.jpg")
if rms > 2.5: print("  too far off: look at the picture, fix the mark that does not sit on its edge, run again")
