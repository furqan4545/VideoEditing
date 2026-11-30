# the take -> 9:16 plates (1240x2204) with his eyes near EYE and empty wall above his head.   $PY tools/plate.py [line ids]
#   landscape take: the ceiling / wall is carried on upwards (along a curtain rail if one is seen), his shirt carries on downwards from a frame
#   with no hands in it (lines.py CLEAN) and the light falls off, so a hand that crosses the old frame edge goes into shadow, not into a cut.
#   vertical take: the frame is only scaled and shifted to the same eye line.
import cv2, numpy as np, json, os, sys
from multiprocessing import Pool
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/.."); sys.path.insert(0, "cut")
from lines import CLEAN
PW, PH = 1240, 2204; K = PW / 1080; EYE = (540, 945)
ET = json.load(open("cut/eyetrack.json")); T = json.load(open("cut/timing.json")); ids0 = [p["id"] for p in T["pieces"]]
def clean_frame():                                                              # the frame with the least skin in front of his shirt
    best = (9, ids0[0], 20)
    for p in T["pieces"]:
        for k in range(4, p["frames"], 8):
            im = cv2.imread(f"film/frames/{p['id']}/{k:04d}.jpg"); h, w = im.shape[:2]; q = im[int(h * .80):, int(w * .25):int(w * .75)].astype(int); b, g, r = q[..., 0], q[..., 1], q[..., 2]; best = min(best, (float(((r > 80) & (r > g + 12) & (g > b - 6)).mean()), p["id"], k))
    return best[1:]
cid, ck = CLEAN or clean_frame(); CLEANIM = cv2.imread(f"film/frames/{cid}/{ck:04d}.jpg"); SH, SW = CLEANIM.shape[:2]; LAND = SW > SH
ED = float(np.median([e[2] for q in ET.values() for e in q]))                 # his eye distance in the take
S = float(os.environ.get("SCALE", 0)) or (143.5 / ED if LAND else max(1080 / SW, 1.0 * 143.5 / ED))     # film px per take px: the same face size as reel 50 (0.92 there)
C0 = np.array(ET[cid])[max(0, ck - 10):ck + 10].mean(0); NOISE = np.random.default_rng(7).normal(0, 1.5, (PH, PW, 1)).astype(np.float32)
U = SH / 1080.                                                                 # the numbers below were set on a 1080-line take
def railx(im):
    r = cv2.GaussianBlur(im[:14].mean(0)[None], (0, 0), 6)[0]; d = r[:, 0] - r[:, 2]
    for x in range(int(SW * .645), int(SW * .855)):
        if d[x] > 2 and d[x:x + 40].mean() > 2: return x
    return int(SW * 1.5)
def plate(im, ox, oy, rx, dx, dy):
    H, W = im.shape[:2]; sc = S * K; X = (np.arange(PW) - ox * K) / sc; Y = (np.arange(PH) - oy * K) / sc; xx, yy = np.meshgrid(X.astype(np.float32), Y.astype(np.float32))
    out = cv2.remap(im, np.clip(xx, 0, W - 1.5), np.clip(yy, 0, H - 1.5), cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    if not LAND: return np.clip(out, 0, 255).astype(np.uint8)
    n = int((yy[:, 0] < 12).sum())
    if n:
        row = cv2.GaussianBlur(im[:12].mean(0)[None], (0, 0), 2)[0]; keep = row.copy()
        if rx < W: keep[max(60, rx - 30):] = row[max(0, rx - 60):max(1, rx - 30)].mean(0)
        wide = cv2.GaussianBlur(keep[None], (0, 0), 60, borderType=cv2.BORDER_REPLICATE)[0]; d = np.maximum(0, 12 - yy[:n]); sx = np.clip(xx[:n] - .35 * d, 60, W - 2).astype(np.float32); z = np.zeros_like(sx)
        ceil = cv2.remap(wide[None], sx, z, cv2.INTER_LINEAR); fine = cv2.remap(keep[None], sx, z, cv2.INTER_LINEAR); k = np.clip(d / 90, 0, 1)[..., None]; ext = fine * (1 - k) + ceil * k
        if rx < W:
            cur = cv2.remap(row[None], np.clip(xx[:n], 0, W - 2), z, cv2.INTER_LINEAR); line = rx + .588 * d; a = np.clip((xx[:n] - line) / 9 + .5, 0, 1)[..., None]; ext = ext * (1 - a) + cur * a - np.exp(-((xx[:n] - line + 4) / 5.) ** 2)[..., None] * 10 * np.clip(d / 20, 0, 1)[..., None]
        ext = ext * (1 - .10 * np.clip(d / 800, 0, 1)[..., None]); m = np.clip((12 - yy[:n]) / 12, 0, 1)[..., None]; out[:n] = out[:n] * (1 - m) + ext * m
    y0, n0 = 905. * U, int(np.searchsorted(Y, 930 * U))
    if n0 < PH:
        yb = yy[n0:] + dy; ys = np.where(yb > y0, y0 + (yb - y0) * np.clip(168. * U / max(1., Y[-1] + dy - y0), 0, 1), yb)
        cl = cv2.remap(CLEANIM, np.clip(xx[n0:] + dx, 0, W - 1.5).astype(np.float32), np.clip(ys, 0, H - 1.5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        b = np.clip((yy[n0:] - 945 * U) / (110 * U), 0, 1)[..., None]; b = b * b * (3 - 2 * b); out[n0:] = out[n0:] * (1 - b) + cl * b
    f = np.clip((yy - 850 * U) / (240 * U), 0, 1)[..., None]; f = f * f * (3 - 2 * f); g = np.clip((yy - 1060 * U) / (420 * U), 0, 1)[..., None]
    out = 255 * ((out * (1 - .42 * f) * (1 - .38 * g)).clip(0, 255) / 255) ** .955
    return np.clip(out + NOISE, 0, 255).astype(np.uint8)
def job(a): pid, k, ox, oy, rx, dx, dy = a; cv2.imwrite(f"film/frames/{pid}_p/{k:04d}.jpg", plate(cv2.imread(f"film/frames/{pid}/{k:04d}.jpg"), ox, oy, rx, dx, dy), [1, 93])
def main(ids):
    jobs = []
    for pid in ids:
        e = np.array(ET[pid]); n = len(e); os.makedirs(f"film/frames/{pid}_p", exist_ok=True)
        def slow(v, s=22): r = 3 * s; g = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); g /= g.sum(); return np.convolve(np.pad(v, r, mode="edge"), g, "valid")
        mx = np.median(e[:, 0]); sx, sy = slow(np.clip(e[:, 0], mx - 55, mx + 55)), slow(e[:, 1]); rx = np.full(n, SW * 1.5)
        if LAND: q = [railx(cv2.imread(f"film/frames/{pid}/{k:04d}.jpg")) for k in range(0, n, 6)]; rx = np.interp(np.arange(n), np.arange(0, n, 6), cv2.blur(np.array(q, np.float32)[:, None], (1, 5))[:, 0])
        jobs += [(pid, k, EYE[0] - sx[k] * S, EYE[1] - sy[k] * S, int(rx[k]), C0[0] - sx[k], C0[1] - sy[k]) for k in range(n)]
    with Pool(8) as p: p.map(job, jobs, chunksize=8)
    print(len(jobs), "plates |", "landscape" if LAND else "vertical", f"take {SW}x{SH}, scale {S:.3f}, clean shirt {cid}/{ck:04d}")
if __name__ == "__main__": main(sys.argv[1:] or ids0)
