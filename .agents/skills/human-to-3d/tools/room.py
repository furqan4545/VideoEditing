#!/usr/bin/env python3
"""room.py : turn one join frame into a small 3D set: him, the room without him, the room without the object, all at real distances

  PYT tools/room.py me 284 --after 31 --before 20     # PYT = ~/.local/share/film-depth/.venv/bin/python
      --after / --before   frames round the join in which he keeps moving while the 3D camera already flies (cut.py --around covers them)
      --face 0.40 --wall 2.2   only without pose.json (no object of known size in the picture): metres to his face and to the wall

Needs pose.py and path.py first (not for a clip without an object). Writes film/clips/NAME/join_284/: join.json, under.png (the
frame without him), clean.jpg (also without the object, wider than the frame), screen.jpg (what the object's screen showed), him_*,
cut_* and depth. Behind him it takes real pixels from other frames first and paints only the rest. Check look/room_284.jpg.
Seen from the real camera, him over under.png gives back the exact frame: that is why nobody sees the join."""
import argparse, json, os, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fill import fill, smooth_fill
from geom import Place

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("name"); ap.add_argument("frame", type=int); ap.add_argument("--after", type=int, default=0); ap.add_argument("--before", type=int, default=0); ap.add_argument("--face", type=float); ap.add_argument("--wall", type=float, default=2.2)
a = ap.parse_args(); K, t0 = a.frame, time.time(); D = f"film/clips/{a.name}"; C = json.load(open(D + "/clip.json")); W, H = C["W"], C["H"]; J = f"{D}/join_{K}"; os.makedirs(J, exist_ok=True); os.makedirs("look", exist_ok=True)
PX, PY, KNEE, M_ = 420, 260, .75, .27                   # how far the painted room reaches past the frame; the film's highlight curve
lin = lambda c: np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4); srgb = lambda l: np.where(l <= .0031308, l * 12.92, 1.055 * np.maximum(l, 1e-9) ** (1 / 2.4) - .055)
untone = lambda y: np.where(y <= KNEE, y, KNEE - M_ * np.log(np.maximum(1 - (y - KNEE) / M_, 1e-3))); tone = lambda x: np.minimum(np.minimum(x, KNEE) + M_ * (1 - np.exp(-np.maximum(x - KNEE, 0) / M_)), 1)
ell = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)); grow = lambda m, r: cv2.dilate(m.astype(np.uint8), ell(r)) > 0; shrink = lambda m, r: cv2.erode(m.astype(np.uint8), ell(r)) > 0
rd = lambda n: cv2.imread(f"{D}/c/{n:04d}.jpg").astype(np.float32) / 255; near = lambda n: cv2.resize(np.load(f"{D}/z/{n:04d}.npy").astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR); u8 = lambda m: np.round(np.clip(m, 0, 1) * 255).astype(np.uint8); raw = lambda p, m: open(p, "wb").write(m.astype(np.float16).tobytes())
def matte(n): m = cv2.imread(f"{D}/a/{n:04d}.png", 0).astype(np.float32) / 255; return np.where(m < .012, 0, np.where(m > .988, 1, m)).astype(np.float32)
def nearest(m):                                         # for every pixel: row and column of the closest pixel where m is true
    _, lab = cv2.distanceTransformWithLabels((~m).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); r, c = np.nonzero(m); tr, tc = np.zeros(lab.max() + 1, np.int32), np.zeros(lab.max() + 1, np.int32); tr[lab[r, c]], tc[lab[r, c]] = r, c; return tr[lab], tc[lab]
def eyes_apart(n):                                      # both his eyes in pixels (Apple Vision, built by the filmed-explainer set-up), or None
    t = os.path.expanduser("~/.local/share/fingertip/eyes")
    if not os.path.exists(t): return None
    with tempfile.TemporaryDirectory() as td:
        os.symlink(os.path.abspath(f"{D}/c/{n:04d}.jpg"), td + "/a.jpg"); r = subprocess.run([t, td], capture_output=True, text=True, timeout=30).stdout.splitlines()
    r = [json.loads(l) for l in r if l.startswith("[")]; return np.array(r[0][:4], float).reshape(2, 2) if r and len(r[0]) >= 4 and r[0][2] > 0 else None

G = Place(D) if os.path.exists(D + "/pose.json") else None; path = {int(k): (np.array(v["R"]), np.array(v["t"])) for k, v in json.load(open(D + "/path.json"))["frames"].items()} if os.path.exists(D + "/path.json") else {}
if G and str(K) not in G.P["frames"]: sys.exit(f"mark frame {K} in marks.json too and run pose.py: the join frame needs its own exact pose")
f = G.f if G else (C.get("lens35") or 24) * np.hypot(W, H) / 43.27 * 1.25; Rk, tk = G.at(K) if G else (np.diag([1., -1, -1]), np.zeros(3)); pose = lambda n: (Rk, tk) if n == K else path.get(n, (Rk, tk))
grid = lambda x0, y0, w, h, s=1: np.stack(np.meshgrid(np.arange(w // s) * s + s / 2 + x0, np.arange(h // s) * s + s / 2 + y0), -1); UV = grid(0, 0, W, H); ray = np.concatenate([(UV - [W / 2, H / 2]) / f, np.ones((H, W, 1))], -1).astype(np.float32)
def inside(R_, t_, r=0):                                # where the object is in a frame
    m = np.zeros((H, W), np.uint8)
    for F in (G.faces if G else []):
        q = F @ R_.T + t_
        if (q[:, 2] > .05).all(): cv2.fillPoly(m, [np.round(q[:, :2] / q[:, 2:] * f + [W / 2, H / 2]).astype(np.int32)], 1)
    if m.any(): q = np.concatenate(G.faces); g_ = q * [1, 0, 1]; g_ = g_ + np.sign(g_ - g_.mean(0)) * [.045, 0, .05]; q = np.concatenate([q, g_]) if G.stand else np.concatenate([q, q - [0, 0, G.O['size'][2]]]) if 'size' in G.O else q; q = q @ R_.T + t_; q = q[q[:, 2] > .05]; h = np.zeros_like(m); cv2.fillConvexPoly(h, cv2.convexHull(np.round(q[:, :2] / q[:, 2:] * f + [W / 2, H / 2]).astype(np.int32)), 1); m |= h   # gaps at the hinge too
    return grow(m > 0, r) if r else m > 0
def metres(n, R_, t_, A_, face=None):                   # the model's nearness -> 1/metres, through what is known: the object, the width between his eyes, the wall
    d = near(n); pts, err, k = [], None, None
    if G:
        Z, who = G.depth(UV[::6, ::6], R_, t_, box=False); m = (who >= 0) & shrink(inside(R_, t_), 8)[::6, ::6] & (np.ones_like(who, bool) if HELD else ~grow(A_ > .01, 10)[::6, ::6]) & ~FRONT[::6, ::6]
        if m.sum() > 12:
            x, y = d[::6, ::6][m], 1 / Z[m]
            if np.percentile(x, 97) - np.percentile(x, 3) > .5:          # deep enough to show how nearness grows
                w = np.ones_like(x)
                for _ in range(15): c = np.polyfit(x, y, 1, w=w); r = np.abs(np.polyval(c, x) - y); w = 1 / np.maximum(r, np.median(r) + 1e-6)
                err = float(np.median(np.abs(np.polyval(c, x) - y) / y)); pts += [(v, np.polyval(c, v)) for v in np.percentile(x, [3, 97])]; k = c[0]
            else: pts.append((float(np.median(x)), float(np.median(y))))
    if face and all(abs(face[0] - q[0]) > .3 for q in pts): pts.append(face)
    elif not pts: pts.append((np.median(d[A_ > .99]), 1 / (a.face or .45)))
    if k is None: w0 = float(np.percentile(d[A_ < .01], 10)) if (A_ < .01).any() else 0.; pts += [(w0, 1 / a.wall)] if all(w0 < q[0] - .3 for q in pts) else []
    pts = sorted(pts); X_, Y_ = np.array([q[0] for q in pts]), np.maximum.accumulate(np.array([q[1] for q in pts])); iv = np.interp(d, X_, Y_); lo = k if k is not None else (Y_[1] - Y_[0]) / (X_[1] - X_[0]) if len(pts) > 1 else .3; hi = (Y_[-1] - Y_[-2]) / (X_[-1] - X_[-2]) if len(pts) > 1 else .3; iv = np.where(d < X_[0], Y_[0] + (d - X_[0]) * lo, np.where(d > X_[-1], Y_[-1] + (d - X_[-1]) * hi, iv)); return np.clip(iv, .12, 12), err

# ---- an object in his hand: his fingers stay in front of it (polygons under "front" in marks.json, snapped to the real edges)
HELD = bool(G and G.M.get("held")); FRONT = np.zeros((H, W), bool)
if HELD:
    if a.after or a.before: print("  a held object moves with his hand, so he stands still at the join: --after and --before are not used"); a.after = a.before = 0
    k = np.zeros((H, W), np.uint8)
    for q in G.M["frames"][str(K)].get("front", []): cv2.fillPoly(k, [np.round(np.array(q, float)).astype(np.int32)], 1)
    if k.any():
        im = cv2.imread(f"{D}/c/{K:04d}.jpg"); g = np.full((H, W), cv2.GC_BGD, np.uint8); g[grow(k > 0, 12)] = cv2.GC_PR_BGD; g[k > 0] = cv2.GC_PR_FGD; g[shrink(k > 0, 12)] = cv2.GC_FGD; r, c = np.nonzero(grow(k > 0, 60)); y0, y1, x0, x1 = r.min(), r.max() + 1, c.min(), c.max() + 1; sub = g[y0:y1, x0:x1].copy(); cv2.grabCut(im[y0:y1, x0:x1].copy(), sub, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK); FRONT[y0:y1, x0:x1] = (sub == cv2.GC_FGD) | (sub == cv2.GC_PR_FGD); FRONT = cv2.medianBlur(FRONT.astype(np.uint8) * 255, 9) > 127

I, A = rd(K), matte(K); ey, face = eyes_apart(K), None
if ey is not None: ip = float(np.hypot(*(ey[1] - ey[0]))); q_ = np.clip(ey.astype(int), 0, [W - 1, H - 1]); face = (float(near(K)[q_[:, 1], q_[:, 0]].mean()), ip / (f * .063))      # eyes sit about 63 mm apart
inv, err = metres(K, Rk, tk, A, face); him = float(np.median(1 / inv[A > .99])); print(f"frame {K}: he is {him * 100:.0f} cm from the phone" + (f" (his eyes are {ip:.0f} px apart)" if face else "") + (f"; depth on the {G.O['name'].split(' (')[0]} is {err * 100:.1f} % off" if err is not None else "; a guess, no object of known size"))

A0 = A.copy()
if HELD: A = np.maximum(A, np.where((e := cv2.GaussianBlur(inside(Rk, tk, 3).astype(np.float32), (0, 0), 1.2)) > .985, 1, np.where(e < .015, 0, e))).astype(np.float32)          # the object counts as part of him until the camera leaves
# ---- the shapes behind him: exact planes where they are known, the model's depth where not
big = grid(-PX, -PY, W + 2 * PX, H + 2 * PY); pad = lambda m, v: cv2.copyMakeBorder(m.astype(np.float32), PY, PY, PX, PX, cv2.BORDER_CONSTANT, value=v); hidden = (A > 0) | (inside(Rk, tk, 4) if HELD else False); fat = grow(hidden if HELD else A > .004, 14)
if G and G.planes:
    zb, _ = G.depth(big[2::4, 2::4], Rk, tk, faces=False); zb = np.minimum(np.where(np.isfinite(zb), zb, 6), 6).astype(np.float32); Zb = cv2.resize(zb, (W + 2 * PX, H + 2 * PY), interpolation=cv2.INTER_LINEAR)
else: hm = pad(grow(A > .004, 10), 1) > .5; iv = smooth_fill(np.where(hm, 0, pad(inv, 0)), hm); Zb = 1 / np.clip(np.where(hm, cv2.GaussianBlur(iv, (0, 0), 12), cv2.GaussianBlur(iv, (0, 0), 1.5)), .12, 12)
Zu = Zb[PY:PY + H, PX:PX + W].copy()
if G and not HELD: z, who = G.depth(UV[1::2, 1::2], Rk, tk, box=False); z = cv2.resize(np.where(who >= 0, z, 0).astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST); Zu = np.where(z > 0, np.minimum(z, Zu), Zu)

# ---- real pixels from other frames of the clip, where he or the object is not in the way
def borrow(img, hole, uv, Z, avoid_object, limit=7):
    if not path: return img, hole
    h, w = hole.shape; X = ((np.concatenate([(uv - [W / 2, H / 2]) / f, np.ones((h, w, 1))], -1) * Z[..., None]) - tk) @ Rk; X = X.astype(np.float32); left = hole.copy(); cand = [n for n in range(min(path), max(path) + 1, 8) if os.path.exists(f"{D}/a/{n:04d}.png") and (n <= K - 6 or n >= K + 6)]; bad = {}
    def look(n, s=1):                                   # where each missing point lies in frame n, and whether it can be seen there
        R_, t_ = pose(n); q = X[::s, ::s] @ R_.T.astype(np.float32) + t_.astype(np.float32); z = np.maximum(q[..., 2], .05); mp = (q[..., :2] / z[..., None] * f + np.float32([W / 2, H / 2]) - .5).astype(np.float32)
        if n not in bad: b = grow(matte(n) > .004, 14); ob = inside(R_, t_); bad[n] = (b | grow(ob, max(14, int(.05 * np.sqrt(ob.sum())))) if avoid_object else b); bad[n][:6] = bad[n][-6:] = True; bad[n][:, :6] = bad[n][:, -6:] = True
        free = cv2.remap((~bad[n]).astype(np.float32), mp[..., 0], mp[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0); return mp, free * (q[..., 2] > .05)
    with ThreadPoolExecutor(8) as ex: seen = dict(zip(cand, ex.map(lambda n: look(n, 8)[1] > .5, cand)))
    small, acc, ww, used = left[::8, ::8].copy(), np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32), []
    while cand and len(used) < limit:
        n = max(cand, key=lambda n: (seen[n] & small).sum() - .02 * abs(n - K)); g = (seen[n] & small).sum()
        if g < max(25, .004 * hole[::8, ::8].sum()): break
        cand.remove(n); used.append(n); small &= ~seen[n]; mp, free = look(n); c = lin(cv2.remap(rd(n), mp[..., 0], mp[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)); both = (free > .99) & ~grow(hole, 10); ref = lin(img)
        if both.sum() > 4000: c = c * np.clip(np.median(ref[both], 0) / np.maximum(np.median(c[both], 0), 1e-3), .7, 1.4)                          # same exposure as the join frame
        wt = np.clip(cv2.distanceTransform((free > .99).astype(np.uint8), cv2.DIST_L2, 5) / 40, 0, 1) ** 2 + 1e-4 * (free > .99); acc += c * wt[..., None]; ww += wt
    got = (ww > 1e-4) & hole; out = np.where(got[..., None], srgb(acc / np.maximum(ww, 1e-6)[..., None]), img).astype(np.float32); edge = grow(hole, 4) & ~hole
    if edge.any() and got.any():                        # meet the edge of the join frame without a step in brightness
        b_ = srgb(np.maximum(acc / np.maximum(ww, 1e-6)[..., None], 0)); k = ~(edge & (ww > 1e-3)); d = np.where(k[..., None], 0, img - b_); d = np.clip(smooth_fill(cv2.GaussianBlur(smooth_fill(d.astype(np.float32), k), (0, 0), 9), np.zeros_like(k)), -.2, .2); out = np.where(got[..., None], np.clip(out + d * np.exp(-cv2.distanceTransform(hole.astype(np.uint8), cv2.DIST_L2, 5) / 160)[..., None], 0, 1), img)
    print(f"  {100 * got.sum() / max(1, hole.sum()):.0f} % of what was hidden is real, from frames {sorted(used)}"); return out.astype(np.float32), hole & ~got
under, rest = borrow(I, hidden, UV, Zu, False); under = fill(under, rest, ~(fat & ~(hidden & ~rest)) & ~rest) if rest.any() else under
objm = grow(inside(Rk, tk), max(16, int(.045 * np.sqrt(inside(Rk, tk).sum())))) if G else np.zeros((H, W), bool); h0 = pad(hidden | objm, 1) > .5; base = np.dstack([pad(I[..., c], 0) for c in range(3)]); clean, rest = borrow(base, h0, big, Zb, True); ok = pad(~(fat | grow(objm, 6)), 0) > .5; pf = fill(clean, rest, (ok | (h0 & ~rest)) & ~rest, near=2.2); r_ = grow(rest, 5); wb = cv2.GaussianBlur((~r_).astype(np.float32), (0, 0), 6)[..., None]; soft = smooth_fill(np.where(r_[..., None], 0, cv2.GaussianBlur(np.where(r_[..., None], 0, clean).astype(np.float32), (0, 0), 6) / np.maximum(wb, .05)), r_); k_ = np.clip(cv2.distanceTransform(rest.astype(np.uint8), cv2.DIST_L2, 5) / 30, 0, .85)[..., None]; clean = np.where(rest[..., None], pf * (1 - k_) + soft * k_, clean).astype(np.float32)   # seen for half a second while it goes dark: calm is better than detail that is not there
if G and "screen" in G.O:                               # what the object's screen showed, straightened out: the 3D one starts with the same picture
    s = G.O["screen"]; w, h = 1728, round(1728 * s["size"][1] / s["size"][0]); ax = np.array(s["axes"], float); q = (grid(0, 0, w, h) / [w, h] - .5) * [s["size"][0], -s["size"][1]]; X = np.array(s["at"]) + q[..., :1] * ax[0] + q[..., 1:] * ax[1]
    if "part" in s: p = G.O["parts"][s["part"]]; from_ = __import__("scipy.spatial.transform", fromlist=["Rotation"]).Rotation; X = X @ (from_.from_rotvec(np.radians(G.P["angles"][s["part"]] - p["rest"]) * np.array(p["axis"], float)).as_matrix() @ np.array(p["frame"])).T + p["pivot"]
    acc, ww = np.zeros((h, w, 3)), np.zeros((h, w)) + 1e-9
    for n in [int(k) for k in G.P["frames"]] + list(path)[::24]:
        if not os.path.exists(f"{D}/a/{n:04d}.png"): continue
        R_, t_ = G.at(n) if str(n) in G.P["frames"] else pose(n); z = X @ R_.T + t_; mp = (z[..., :2] / np.maximum(z[..., 2:], .05) * f + [W / 2, H / 2] - .5).astype(np.float32); fr = cv2.remap((~grow(matte(n) > .004, 10)).astype(np.float32), mp[..., 0], mp[..., 1], cv2.INTER_LINEAR, borderValue=0) > .99; wt = fr * (1. if str(n) in G.P["frames"] else .0006) * np.clip(cv2.distanceTransform(cv2.copyMakeBorder(fr.astype(np.uint8), 1, 1, 1, 1, cv2.BORDER_CONSTANT), cv2.DIST_L2, 5)[1:-1, 1:-1] / 60, .001, 1); acc += rd_ * wt[..., None] if (rd_ := cv2.remap(rd(n), mp[..., 0], mp[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)) is not None else 0; ww += wt
    miss = ww < 1e-6; scr = (acc / ww[..., None]).astype(np.float32); scr = fill(np.where(miss[..., None], 0, scr), miss) if miss.any() and not miss.all() else scr; cv2.imwrite(J + "/screen.jpg", u8(scr), [cv2.IMWRITE_JPEG_QUALITY, 94]); print(f"  the screen: {100 * (1 - miss.mean()):.0f} % real")

# ---- him, frame by frame: colours without the room's colour in the hair, cut-out, depth carried past his outline
def him_at(n):
    I_, A_ = (I, A) if n == K else (rd(n), matte(n)); R_, t_ = pose(n); note = None
    if n == K: B_, iv_, Zo = under, inv, Zu
    else: iv_, _ = metres(n, R_, t_, A_, face); g = ((ray * (1 / iv_)[..., None]) - t_) @ (R_ @ Rk.T) + tk; mp = (g[..., :2] / np.maximum(g[..., 2:], .05) * f + [W / 2, H / 2] - .5).astype(np.float32); B_ = cv2.remap(under, mp[..., 0], mp[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); Zo = Zu
    al = A_[..., None]; Il, Bl = untone(lin(I_)), untone(lin(B_)); i = nearest(A_ > .9); Fh = np.where(al > .02, np.clip((Il - (1 - al) * Bl) / np.maximum(al, .02), 0, 1.4527), untone(lin(I_[i[0], i[1]]))); F8, a8 = u8(srgb(tone(Fh))), u8(A_)
    if n == K:                                          # what his soft edge cannot explain goes into the room right behind it: then the sum is exact
        al = a8[..., None] / 255; Fq = untone(lin(F8 / 255)); Bq = np.where((al > 0) & (al < .94), np.clip((Il - al * Fq) / np.maximum(1 - al, .06), 0, 1.4527), Bl); b8 = u8(srgb(tone(Bq))); cv2.imwrite(J + "/under.png", b8); e_ = np.abs(srgb(tone(al * Fq + (1 - al) * untone(lin(b8 / 255)))) - I).max(-1) * 255; note = f"  put back together: {e_.mean():.2f} levels off on average, {np.percentile(e_, 99.9):.1f} at the worst 0.1 % (of 255)"
    cv2.imwrite(f"{J}/him_{n:04d}." + ("png" if n == K else "jpg"), F8, [] if n == K else [cv2.IMWRITE_JPEG_QUALITY, 97]); nl, lab, st, _ = cv2.connectedComponentsWithStats((A_ > .1).astype(np.uint8)); isle = grow((lab > 0) & (lab != 1 + int(np.argmax(st[1:, 4]))), 3) if nl > 2 and not HELD else np.zeros_like(A_, bool)          # a hand that reaches in from the edge of the frame: its own channel, so it can leave first
    cv2.imwrite(f"{J}/cut_{n:04d}.png", np.dstack([np.zeros_like(a8), isle.astype(np.uint8) * 255, a8]))
    core = shrink(A_ > .97, 5); core = core if core.any() else A_ > .5; i = nearest(core); e = cv2.GaussianBlur(iv_[i[0], i[1]].astype(np.float32), (0, 0), 7); iv2 = np.maximum(np.where(core, iv_, e), 1.07 / Zo); raw(f"{J}/him_{n:04d}.z", cv2.resize((1 / iv2).astype(np.float32), (W // 2, H // 2), interpolation=cv2.INTER_AREA))                                       # always in front of the desk, the wall and the object
    return dict(n=n, eye=(-R_.T @ t_).tolist(), right=R_[0].tolist(), up=(-R_[1]).tolist(), back=(-R_[2]).tolist()), note
ks = [n for n in range(max(0, K - a.before), min(C["n"], K + a.after + 1)) if os.path.exists(f"{D}/z/{n:04d}.npy")]
with ThreadPoolExecutor(6) as ex: R__ = list(ex.map(him_at, ks))
if HELD:                                                # obj.png: the object without the fingers on it. him_K_b / cut_K_b: him without the object. Depth: fingers in front, body behind
    Mo = inside(Rk, tk, 2); vis = Mo & ~FRONT; Zo_, who = G.depth(UV[1::2, 1::2], Rk, tk, box=False); ivo = np.where(who >= 0, 1 / np.maximum(Zo_, .05), 0).astype(np.float32); ivo = smooth_fill(ivo, ivo <= 0); ivo = cv2.resize(ivo, (W, H)); near_f = grow(FRONT & Mo, 3)
    ob = fill(I, near_f, shrink(vis, 5)); cv2.imwrite(J + "/obj.png", u8(ob)); cv2.imwrite(J + "/front.png", u8(cv2.GaussianBlur((FRONT & Mo).astype(np.float32), (0, 0), 1.2)))
    gone = grow(vis, 5) & ~FRONT; body = smooth_fill(np.where(gone, 0, A0).astype(np.float32), gone); body = np.clip((cv2.GaussianBlur(body, (0, 0), 6) - .42) / .16, 0, 1); hb = cv2.imread(f"{J}/him_{K:04d}.png").astype(np.float32) / 255; hb = fill(hb, gone, (A0 > .97) & ~grow(gone, 4) & ~grow(FRONT, 4)); cv2.imwrite(f"{J}/him_{K:04d}_b.png", u8(hb)); cb = np.maximum(np.where(gone, body, A0), cv2.GaussianBlur(FRONT.astype(np.float32), (0, 0), 1.2)); cv2.imwrite(f"{J}/cut_{K:04d}_b.png", u8(np.dstack([np.zeros_like(cb), np.zeros_like(cb), cb])))
    hz_ = 1 / np.fromfile(f"{J}/him_{K:04d}.z", np.float16).reshape(H // 2, W // 2).astype(np.float32); hz_ = cv2.resize(hz_, (W, H)); big_ = grow(Mo, 6); bk = smooth_fill(np.where(big_ | FRONT, 0, hz_).astype(np.float32), big_ | FRONT); fr = grow(FRONT, 4) & big_; iv_ = np.where(big_ & ~fr, np.minimum(bk, ivo / 1.05), np.where(fr, np.maximum(hz_, ivo * 1.03), hz_)); raw(f"{J}/him_{K:04d}.z", cv2.resize((1 / np.clip(iv_, .12, 12)).astype(np.float32), (W // 2, H // 2), interpolation=cv2.INTER_NEAREST)); print(f"  held: {100 * (FRONT & Mo).sum() / max(1, Mo.sum()):.0f} % of the object is under his fingers")
frames = [r[0] for r in R__]; print(*[r[1] for r in R__ if r[1]]); cv2.imwrite(J + "/clean.jpg", u8(clean), [cv2.IMWRITE_JPEG_QUALITY, 96]); bz = cv2.resize(Zb, ((W + 2 * PX) // 4, (H + 2 * PY) // 4), interpolation=cv2.INTER_AREA); raw(J + "/clean.z", bz)
json.dump(dict(clip=a.name, frame=K, fps=C["fps"], W=W, H=H, f=f, fov=float(2 * np.degrees(np.arctan(H / 2 / f))), pad=[PX, PY], himZ=[W // 2, H // 2], cleanZ=[bz.shape[1], bz.shape[0]], object=G.P["object"] if G else None, angles=G.P["angles"] if G else {}, him=him, held=HELD, frames=frames), open(J + "/join.json", "w"), indent=1)
v = lambda m: cv2.applyColorMap((np.clip((1 / m - .2) / 4, 0, 1) * 255).astype(np.uint8), cv2.COLORMAP_TURBO); sm = lambda m: cv2.resize(m, (480, round(480 * m.shape[0] / m.shape[1])), interpolation=cv2.INTER_AREA); hz = np.fromfile(f"{J}/him_{K:04d}.z", np.float16).reshape(H // 2, W // 2).astype(np.float32)
T = [sm(u8(I)), sm(u8(under)), sm(u8(clean)), sm(v(hz)), sm(v(Zb))]; h = max(t.shape[0] for t in T); cv2.imwrite(f"look/room_{K}.jpg", np.hstack([cv2.copyMakeBorder(t, 0, h - t.shape[0], 0, 6, cv2.BORDER_CONSTANT) for t in T])); print(f"  {len(frames)} frames of him ({ks[0]} to {ks[-1]}); look/room_{K}.jpg; {time.time() - t0:.0f} s")
