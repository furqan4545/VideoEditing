"""fill.py : paint the part of a picture nobody filmed (behind the person, behind the object, past the edge of the frame) by copying
patches of the same picture. No model: coarse to fine, every missing patch takes the nearest known one, then the brightness is
blended into the edge. fill(img, hole, source) -> img.   img: H x W x 3 float 0..1, hole / source: bool"""
import cv2, numpy as np, torch
DEV = "mps" if torch.backends.mps.is_available() else "cpu"; PR = 3

def smooth_fill(img, hole):                             # soft fill from the edge inwards (pull-push pyramid)
    im = img.astype(np.float32).copy(); im = im[..., None] if im.ndim == 2 else im; w = (~hole).astype(np.float32); P = [(im * w[..., None], w)]
    while min(P[-1][1].shape) > 2:
        c, m = P[-1]; sz = (max(1, (m.shape[1] + 1) // 2), max(1, (m.shape[0] + 1) // 2)); c = cv2.resize(c, sz, interpolation=cv2.INTER_AREA); c = c[..., None] if c.ndim == 2 else c; P.append((c, cv2.resize(m, sz, interpolation=cv2.INTER_AREA)))
    c, m = P[-1]; avg = c.reshape(-1, c.shape[-1]).sum(0) / max(float(m.sum()), 1e-6); up = np.where(m[..., None] > 1e-3, c / np.maximum(m, 1e-3)[..., None], avg).astype(np.float32)
    for c, m in reversed(P[:-1]):
        up = cv2.resize(up, (m.shape[1], m.shape[0]), interpolation=cv2.INTER_LINEAR); up = up[..., None] if up.ndim == 2 else up
        k = np.clip(m, 0, 1)[..., None]; up = np.where(k > 1e-3, c / np.maximum(k, 1e-3), up) * k + up * (1 - k)
    out = np.where(hole[..., None], up, im); return out[..., 0] if img.ndim == 2 else out

def _feat(x, yx, near):                                 # patch descriptors: colours + a little of where it is, so curtain stays near curtain
    f = torch.nn.functional.unfold(torch.nn.functional.pad(x, (PR,) * 4, mode="replicate"), 2 * PR + 1)[0].T; return torch.cat([f, yx * near], 1)

def fill(img, hole, source=None, near=1.6, seed=3):
    H, W = hole.shape; source = ~hole if source is None else source & ~hole; rng = np.random.default_rng(seed); base = smooth_fill(img, hole); cur = None; nn = None
    for lv, it in ((16, 6), (8, 5), (4, 3)):
        h, w = H // lv, W // lv; sm = lambda a: cv2.resize(a.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)
        I = cv2.resize(base.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA); hl = sm(hole) > .02; sc = sm(source) > .98
        ker = np.ones((2 * PR + 1,) * 2, np.uint8); ok = cv2.erode(sc.astype(np.uint8), ker, borderType=cv2.BORDER_CONSTANT, borderValue=0) > 0; ok = ok if ok.sum() > 50 else sc
        X = I.copy() if cur is None else np.where(hl[..., None], cv2.resize(cur, (w, h), interpolation=cv2.INTER_CUBIC), I)
        yy, xx = np.mgrid[:h, :w]; pos = torch.tensor(np.stack([yy / h, xx / h], -1).reshape(-1, 2), dtype=torch.float32, device=DEV)
        src = np.flatnonzero(ok.ravel()); src = rng.choice(src, 30000, replace=False) if len(src) > 30000 else src; tg = np.flatnonzero(cv2.dilate(hl.astype(np.uint8), ker).ravel()); S_ = torch.tensor(src, device=DEV); G = torch.tensor(tg, device=DEV)
        for _ in range(it):
            x = torch.tensor(X, device=DEV).permute(2, 0, 1)[None]; F = _feat(x, pos, near); A = F[S_]; aa = (A * A).sum(1); best = []
            for c in G.split(4096): q = F[c]; best.append((aa[None] - 2 * q @ A.T).argmin(1))
            nn = np.arange(h * w); nn[tg] = src[torch.cat(best).cpu().numpy()]; N = nn.reshape(h, w); ny, nx = N // w, N % w; acc = np.zeros_like(X); ww = np.zeros((h, w, 1), np.float32)
            for dy in range(-PR, PR + 1):
                for dx in range(-PR, PR + 1):
                    py, px = np.clip(yy - dy, 0, h - 1), np.clip(xx - dx, 0, w - 1); g = np.exp(-(dx * dx + dy * dy) / 6.0); acc += g * X[np.clip(ny[py, px] + dy, 0, h - 1), np.clip(nx[py, px] + dx, 0, w - 1)]; ww += g
            X = np.where(hl[..., None], acc / ww, I)
        cur = X
    # full size: copy real pixels through the coarse map, mixing the four nearest coarse patches
    h, w = H // 4, W // 4; N = nn.reshape(h, w); YY, XX = np.mgrid[:H, :W]; acc = np.zeros((H, W, 3), np.float32); ww = np.zeros((H, W, 1), np.float32)
    for oy in (-.5, .5):
        for ox in (-.5, .5):
            fy, fx = (YY + .5) / 4 - .5 + oy * .999, (XX + .5) / 4 - .5 + ox * .999; cy, cx = np.clip(np.round(fy), 0, h - 1).astype(int), np.clip(np.round(fx), 0, w - 1).astype(int); k = N[cy, cx]
            sy, sx = np.clip(YY + (k // w - cy) * 4, 0, H - 1), np.clip(XX + (k % w - cx) * 4, 0, W - 1); g = (np.clip(1 - np.abs((YY + .5) / 4 - .5 - cy), .02, 1) * np.clip(1 - np.abs((XX + .5) / 4 - .5 - cx), .02, 1))[..., None]; acc += g * base[sy, sx]; ww += g
    full = (acc / ww).astype(np.float32); low = cv2.resize(cur, (W, H), interpolation=cv2.INTER_CUBIC); full += cv2.GaussianBlur(low, (0, 0), 6) - cv2.GaussianBlur(full, (0, 0), 6)
    ring = cv2.dilate(hole.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0; d = smooth_fill(np.where((ring & ~hole)[..., None], img - full, 0), hole | ~ring)          # meet the edge without a step
    return np.where(hole[..., None], np.clip(full + d * cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 1)[..., None], 0, 1), img)

if __name__ == "__main__":
    import sys, time; im = cv2.imread(sys.argv[1]).astype(np.float32) / 255; m = cv2.imread(sys.argv[2], 0) > 1; t = time.time(); cv2.imwrite(sys.argv[3], fill(im, m, ~(cv2.dilate(m.astype(np.uint8), np.ones((29, 29))) > 0)) * 255); print(round(time.time() - t, 1), "s")
