# 16:9 take -> a 9:16 plate (1240x2204) with the ceiling carried on upwards and his shirt falling into shadow below.
#   film/frames/<id>/NNNN.jpg -> film/frames/<id>_p/NNNN.jpg      per-frame x/y offset keeps his eyes near one point per line
# run: python tools/plate.py [ids...]   (multiprocess)
import cv2, numpy as np, json, os, sys
from multiprocessing import Pool
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/..")
PW, PH = 1240, 2204; K = PW / 1080          # plate px per film px
S = 0.92                                     # film px per source px
EYE = (540, 945)                             # where his eyes sit on the 1080x1920 film at zoom 1
CLEAN = cv2.imread("film/frames/L8a/0020.jpg")          # his shirt with no hands in front of it
ET = json.load(open("cut/eyetrack.json"))
C0 = np.array(ET["L8a"])[10:30].mean(0)
rng = np.random.default_rng(7); NOISE = rng.normal(0, 1.5, (PH, PW, 1)).astype(np.float32)
def railx(im):                               # where the curtain rail meets the top edge (ceiling is warm, curtain cool)
    r = cv2.GaussianBlur(im[:14].mean(0)[None], (0, 0), 6)[0]; d = r[:, 0] - r[:, 2]
    for x in range(1240, 1640):
        if d[x] > 2: return x
    return 1640
def plate(im, ox, oy, rx, dx, dy):
    H, W = im.shape[:2]; sc = S * K
    # plate pixel -> source coordinate
    X = (np.arange(PW) - ox * K) / sc; Y = (np.arange(PH) - oy * K) / sc
    xx, yy = np.meshgrid(X.astype(np.float32), Y.astype(np.float32))
    yc = np.clip(yy, 0, H - 1.5)
    out = cv2.remap(im, np.clip(xx, 0, W - 1.5), yc, cv2.INTER_LANCZOS4 if sc > .9 else cv2.INTER_AREA).astype(np.float32)
    # above the frame
    top = yy < 12; n = int(top[:, 0].sum())
    if n:
        row = im[:12].mean(0); row = cv2.GaussianBlur(row[None], (0, 0), 2)[0]
        keep = row.copy(); keep[rx - 30:] = row[rx - 60:rx - 30].mean(0)                        # ceiling colours only
        wide = cv2.GaussianBlur(keep[None], (0, 0), 60, borderType=cv2.BORDER_REPLICATE)[0]
        d = np.maximum(0, 12 - yy[:n]); sx = np.clip(xx[:n] - 0.35 * d, 60, W - 2).astype(np.float32)
        z = np.zeros_like(sx)
        ceil = cv2.remap(wide[None], sx, z, cv2.INTER_LINEAR); fine = cv2.remap(keep[None], sx, z, cv2.INTER_LINEAR)
        k = np.clip(d / 90, 0, 1)[..., None]; ceil = fine * (1 - k) + ceil * k
        cur = cv2.remap(row[None], np.clip(xx[:n], 0, W - 2), z, cv2.INTER_LINEAR)
        line = rx + 0.588 * d; a = np.clip((xx[:n] - line) / 9 + .5, 0, 1)[..., None]
        ext = ceil * (1 - a) + cur * a
        sh = np.exp(-((xx[:n] - line + 4) / 5.0) ** 2)[..., None] * 10; ext = ext - sh * np.clip(d / 20, 0, 1)[..., None]
        fall = 1 - 0.10 * np.clip(d / 800, 0, 1)[..., None]
        ext = ext * fall
        m = np.clip((12 - yy[:n]) / 12, 0, 1)[..., None]
        out[:n] = out[:n] * (1 - m) + ext * m
    # below: the clean shirt, aligned on his eyes, carried on downwards (stretched from row 900) and into soft shadow
    y0 = 905.; n0 = int(np.searchsorted(Y, 930))
    if n0 < PH:
        yb = yy[n0:] + dy; ys = np.where(yb > y0, y0 + (yb - y0) * np.clip(168. / max(1., Y[-1] + dy - y0), 0, 1), yb)
        cl = cv2.remap(CLEAN, np.clip(xx[n0:] + dx, 0, W - 1.5).astype(np.float32), ys.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        b = np.clip((yy[n0:] - 945) / 110, 0, 1)[..., None]; b = b * b * (3 - 2 * b)
        low = out[n0:] * (1 - b) + cl * b
        out[n0:] = low
    # the light falls off towards the bottom, so a hand that crosses the old frame edge goes into shadow, not into a cut
    f = np.clip((yy - 850) / 240, 0, 1)[..., None]; f = f * f * (3 - 2 * f); g = np.clip((yy - 1060) / 420, 0, 1)[..., None]
    out = out * (1 - 0.42 * f) * (1 - 0.38 * g)
    out = 255 * (out.clip(0, 255) / 255) ** 0.955
    return np.clip(out + NOISE, 0, 255).astype(np.uint8)
def job(a):
    pid, k, ox, oy, rx, dx, dy, dst = a
    im = cv2.imread(f"film/frames/{pid}/{k:04d}.jpg")
    cv2.imwrite(dst, plate(im, ox, oy, rx, dx, dy), [1, 93])
def main(ids):
    jobs = []
    for pid in ids:
        e = np.array(ET[pid]); n = len(e); os.makedirs(f"film/frames/{pid}_p", exist_ok=True)
        # one offset per line (its own movement stays), gently following the slow drift of his head
        def slow(v, s=22):
            r = 3 * s; g = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); g /= g.sum(); return np.convolve(np.pad(v, r, mode="edge"), g, "valid")
        sx, sy = slow(np.clip(e[:, 0], 900, 1010)), slow(e[:, 1])
        rxs = [railx(cv2.imread(f"film/frames/{pid}/{k:04d}.jpg")) for k in range(0, n, 6)]
        rx = np.interp(np.arange(n), np.arange(0, n, 6), cv2.blur(np.array(rxs, np.float32)[:, None], (1, 5))[:, 0])
        for k in range(n):
            jobs.append((pid, k, EYE[0] - sx[k] * S, EYE[1] - sy[k] * S, int(rx[k]), C0[0] - sx[k], C0[1] - sy[k], f"film/frames/{pid}_p/{k:04d}.jpg"))
        print(pid, n, "rail", int(min(rx)), int(max(rx)), flush=True)
    with Pool(8) as p: p.map(job, jobs, chunksize=8)
    print(len(jobs), "plates")
if __name__ == "__main__":
    main(sys.argv[1:] or list(ET))
