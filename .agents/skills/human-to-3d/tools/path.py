#!/usr/bin/env python3
"""path.py : the phone's own movement through the whole clip, measured from the object (run pose.py first)

  PYT tools/path.py me            # PYT = ~/.local/share/film-depth/.venv/bin/python.  About 15 s for 5 s of film

Follows points on things that do not move (the object, the desk, the wall), starting from every marked frame. Needs the object
to stand still in the room. Writes path.json. With it, room.py can take the wall behind him from other frames, and a 3D thing
can stand in the room while the clip still plays."""
import argparse, json, os, sys, time
import cv2, numpy as np
from scipy.signal import savgol_filter
from scipy.spatial.transform import Rotation as Rot
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom import Place

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("name"); ap.add_argument("--step", type=int, default=2)
a = ap.parse_args(); D = f"film/clips/{a.name}"; C = json.load(open(D + "/clip.json")); N = C["n"]; G = Place(D); W, H, f = G.W, G.H, G.f; t0 = time.time(); marks = sorted(int(k) for k in G.P["frames"])
g_ = {}
def gray(n):                                            # half size is enough and four times faster
    if n not in g_: g_[n] = cv2.resize(cv2.imread(f"{D}/c/{n:04d}.jpg", 0), (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    for k in [k for k in g_ if abs(k - n) > 40]: del g_[k]
    return g_[n]
Kc = np.array([[f, 0, W / 2], [0, f, H / 2], [0, 0, 1]]); LK = dict(winSize=(25, 25), maxLevel=4, criteria=(3, 30, .005), flags=cv2.OPTFLOW_USE_INITIAL_FLOW); out, quality = {}, {}
def anchor(n, R, t):
    A = cv2.imread(f"{D}/a/{n:04d}.png", 0); A = cv2.resize(A, (W // 2, H // 2)) if A is not None else np.zeros((H // 2, W // 2), np.uint8); p = cv2.goodFeaturesToTrack(gray(n), 900, .003, 6, mask=(cv2.dilate(A, np.ones((21, 21))) < 4).astype(np.uint8) * 255)
    if p is None: return None
    p = p[:, 0]; Z, who = G.depth(p.astype(float) * 2 + .5, R, t); k = (who >= 0) & (Z < 3); p = p[k]; X = ((G.ray(p.astype(float) * 2 + .5) * Z[k][:, None]) - t) @ R; return n, p, X
for m in marks:
    for way in (1, -1):
        stop = [x for x in marks if (x - m) * way > 0]; end = ((m + (min(stop) if way > 0 else max(stop))) // 2) if stop else (N - 1 if way > 0 else 0); R, t = G.at(m); A = anchor(m, R, t); cur = A[1].copy(); out[m] = (R, t); quality[m] = 0.; n = m
        while n != end:
            n = n + way * min(a.step, abs(end - n)); q, ok, _ = cv2.calcOpticalFlowPyrLK(gray(A[0]), gray(n), A[1], cur.copy(), **LK); b, ok2, _ = cv2.calcOpticalFlowPyrLK(gray(n), gray(A[0]), q, A[1].copy(), **LK)
            g = (ok[:, 0] > 0) & (ok2[:, 0] > 0) & (np.hypot(*(b - A[1]).T) < .6) & (q > 3).all(1) & (q < [W // 2 - 4, H // 2 - 4]).all(1)
            if g.sum() < 14: break
            uv = q[g].astype(np.float64) * 2 + .5; rv = Rot.from_matrix(R).as_rotvec(); s_, v_, t_, inl = cv2.solvePnPRansac(A[2][g], uv, Kc, None, rv.reshape(3, 1).copy(), t.reshape(3, 1).copy(), True, 200, 3.0)
            if inl is None or len(inl) < 12: break
            i = inl[:, 0]; v_, t_ = cv2.solvePnPRefineLM(A[2][g][i], uv[i], Kc, None, v_, t_); R, t = Rot.from_rotvec(v_[:, 0]).as_matrix(), t_[:, 0]; out[n] = (R, t); pr = cv2.projectPoints(A[2][g][i], v_, t_, Kc, None)[0][:, 0]; quality[n] = float(np.median(np.hypot(*(pr - uv[i]).T))); cur = np.where(ok > 0, q, cur)
            if len(i) < 90 or abs(n - A[0]) >= 14:
                B = anchor(n, R, t)
                if B and len(B[1]) > 30: A = B; cur = A[1].copy()
ks = sorted(out); eye = np.array([-out[n][0].T @ out[n][1] for n in ks]); rot = Rot.from_matrix([out[n][0] for n in ks]); full = np.arange(ks[0], ks[-1] + 1)
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import RotationSpline
e = CubicSpline(ks, eye)(full); r = RotationSpline(ks, rot)(full); wl = 9; es = savgol_filter(e, wl, 2, axis=0); base = r[::1]; rs = []
for i in range(len(full)):                              # calm the turning too: average the neighbours around each frame
    j = np.arange(max(0, i - 3), min(len(full), i + 4)); rs.append((Rot.from_rotvec((r[j] * r[i].inv()).as_rotvec().mean(0)) * r[i]).as_matrix())
for m in marks:                                         # the marked frames keep their exact pose; the correction fades out over 12 frames
    i = m - full[0]; R, t = G.at(m); de = (-R.T @ t) - es[i]; dr = Rot.from_matrix(R @ rs[i].T).as_rotvec()
    for j in range(max(0, i - 12), min(len(full), i + 13)): w = .5 + .5 * np.cos(np.pi * (j - i) / 13); es[j] = es[j] + de * w; rs[j] = Rot.from_rotvec(dr * w).as_matrix() @ rs[j]
json.dump(dict(f=f, frames={int(n): dict(R=np.array(R).tolist(), t=(-np.array(R) @ c).tolist()) for n, R, c in zip(full, rs, es)}), open(D + "/path.json", "w"))
q = np.array(list(quality.values())); print(f"{D}: path for frames {full[0]} to {full[-1]} of {N - 1}, {np.median(q):.2f} px off on average, {np.percentile(q, 95):.2f} at the worst; the phone travels {np.linalg.norm(np.diff(es, axis=0), axis=1).sum() * 100:.0f} cm; {time.time() - t0:.0f} s")
