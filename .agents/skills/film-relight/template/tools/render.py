# One take from a still camera, relit from day to a rainy night. Every light is computed per pixel from depth. Places come from scene.json.
# render.py still wide 0 5 9 14 18 21     |     render.py run wide A B OUT.mov
import os, sys, json, subprocess, math, numpy as np, torch, cv2
import torch.nn.functional as F
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/.."); dev = "mps"; FPS = 24; C = json.load(open("scene.json")); N = C["frames"]
WIN, SCR, CAM, EV = C.get("window"), C.get("screen"), C["camera"], C["events"]; LX, LY = C["lamp"]; PD = C["person"]["depth"]; STORY = 530 / 24; TK = STORY / (N / FPS)   # the light runs on a 22 s story, squeezed to the take
mode, fmt = sys.argv[1], sys.argv[2]; OW, OH = (1920, 1080) if fmt == "wide" else (1080, 1920)
T = lambda a: torch.from_numpy(np.ascontiguousarray(a)).to(dev).float()
def ss(x, a, b):
    k = min(1, max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k)
def tss(x, a, b): k = ((x - a) / (b - a)).clamp(0, 1); return k * k * (3 - 2 * k)
def keys(t, K):
    for (a, va), (b, vb) in zip(K, K[1:]):
        if t <= b: k = ss(t, a, b); return np.array(va, float) * (1 - k) + np.array(vb, float) * k
    return np.array(K[-1][1], float)
col = lambda v: torch.tensor(np.array(v, np.float32), device=dev).view(1, 3, 1, 1)
lin = lambda x: x.clamp(0, 1) ** 2.2
# ---------- static layers
plate = T(cv2.imread("st/plate.png")[:, :, ::-1]).permute(2, 0, 1)[None] / 255
Z = 150.0
def normals(d):
    gx = F.pad((d[..., :, 2:] - d[..., :, :-2]) / 4, (1, 1, 0, 0), mode="replicate") * Z; gy = F.pad((d[..., 2:, :] - d[..., :-2, :]) / 4, (0, 0, 1, 1), mode="replicate") * Z
    n = torch.cat([-gx, -gy, torch.ones_like(gx)], 1); return n / n.norm(dim=1, keepdim=True)
def gk(s): r = int(math.ceil(s * 2.6)); x = torch.arange(-r, r + 1, device=dev).float(); k = torch.exp(-x * x / (2 * s * s)); return k / k.sum(), r
def blur(x, s):
    f = 1
    while s > 5: x = F.avg_pool2d(x, 2, ceil_mode=True); s /= 2; f *= 2
    k, r = gk(s); c = x.shape[1]
    x = F.conv2d(F.pad(x, (r, r, 0, 0), mode="replicate"), k.view(1, 1, 1, -1).expand(c, 1, 1, -1), groups=c); return F.conv2d(F.pad(x, (0, 0, r, r), mode="replicate"), k.view(1, 1, -1, 1).expand(c, 1, -1, 1), groups=c)
def big(x, s, hw): return F.interpolate(blur(x, s), hw, mode="bilinear", align_corners=False)
bgd = T(np.load("st/bgdepth.npy"))[None, None]; bgn = normals(blur(bgd, 1.3)); bgds = blur(F.max_pool2d(bgd, 5, 1, 2), 1.5)
depth_all = np.load("st/depth_s.npy", mmap_mode="r")
winkey = T(np.load("st/window.npy"))[None, None]; scr = T(np.load("st/screen.npy"))[None, None]; daymap = T(np.load("st/day.npy"))[None, None]
small = F.interpolate(plate, (720, 1280), mode="area"); lum = (lin(small) * col([.2126, .7152, .0722])).sum(1, keepdim=True)
illum = big(lum, 55, (720, 1280)) * .8 + .10
# the building opposite, out of focus, with its own windows as lights
GW, GH = WIN["area"] if WIN else (260, 460); WEDGE = max(x for q in WIN["panes"] for x, _ in q) + 5 if WIN else 0; fac = lin(small[..., :GH, :GW]); facb = blur(fac, 1.6)
def rects(rs, soft=2.2):
    m = np.zeros((GH, GW), np.float32)
    for (x0, y0, x1, y1) in rs: cv2.rectangle(m, (int(x0), int(y0)), (int(x1), int(y1)), 1, -1)
    return blur(T(m)[None, None], soft)
LW = [(rects([l["box"]]), l["on"], tuple(l["color"]), l["power"]) for l in (WIN["lights"] if WIN else [])]
# ---------- noise
rng = np.random.RandomState(7)
def tile_noise(h, w, sy, sx, seed):
    r = np.random.RandomState(seed).randn(h, w).astype(np.float32); r = np.tile(r, (3, 3)); r = cv2.GaussianBlur(r, (0, 0), sigmaX=sx, sigmaY=sy)[h:2 * h, w:2 * w]; r = (r - r.mean()) / r.std(); return T(r)[None, None]
n1, n2, nh = tile_noise(512, 512, 26, 4.5, 1), tile_noise(512, 512, 14, 7, 2), tile_noise(512, 512, 34, 40, 3)
def noise(tex, x, y):                                              # x, y in noise pixels, wraps
    g = torch.stack([(x % 512) / 256 - 1, (y % 512) / 256 - 1], -1); return F.grid_sample(tex, g, mode="bilinear", padding_mode="reflection", align_corners=False)
grain = [torch.randn(1, 1, 1200, 2040, device=dev) for _ in range(5)]
def samp(tex, u, v, bic=False):                                    # u, v in 1280x720 picture coordinates
    return F.grid_sample(tex, torch.stack([u / 640 - 1, v / 360 - 1], -1), mode="bicubic" if bic else "bilinear", padding_mode="border", align_corners=False)
def hsh(a, b, s): return torch.frac(torch.sin(a * 127.1 + b * 311.7 + s * 74.7) * 43758.5453).abs()
def rain(u, v, t, amt):
    """drops on the glass: returns a lens offset and a highlight, in picture pixels"""
    ox = torch.zeros_like(u); oy = torch.zeros_like(u); hi = torch.zeros_like(u); clear = torch.zeros_like(u)
    for s, sd, life in ((8.0, 1, .10), (13.0, 2, .06), (4.6, 3, .16)):                 # drops that sit
        cx, cy = torch.floor(u / s), torch.floor(v / s); a, b, c = hsh(cx, cy, sd), hsh(cx, cy, sd + 9), hsh(cx, cy, sd + 21)
        ph = torch.frac(c + t * life); k = torch.sin(math.pi * ph).clamp(0) ** .5 * (hsh(cx, cy, sd + 33) < .72 * amt)
        r = s * (.13 + .22 * a) * k + 1e-3; dx, dy = u - (cx + .3 + .4 * a) * s, (v - (cy + .3 + .4 * b) * s) * .85; d = torch.sqrt(dx * dx + dy * dy); m = tss(d, r, r * .55) * (k > .05)
        ox += m * dx / r * -24; oy += m * dy / r * -30; hi += m * tss((dx + r * .35) ** 2 + (dy + r * .4) ** 2, (r * .42) ** 2, 0) * .5
    w = 13.0
    for sd, sp in ((5, 46), (11, 71)):                                               # drops that run
        cx = torch.floor(u / w + sd * .37); a, b = hsh(cx, cx * 0, sd), hsh(cx, cx * 0, sd + 3); on = (a < .6 * amt)
        per = 560.0; q = (t * sp * (.6 + .8 * b) + b * 900 + 16 * torch.sin(t * 1.7 + b * 40)) % per - 60
        x0 = (cx + .5 - sd * .37) * w + torch.sin(v * .06 + b * 30) * 1.8; dx, dy = u - x0, v - q; r = 2.1 + 1.6 * b; d = torch.sqrt(dx * dx + (dy * .62) ** 2); m = tss(d, r, r * .5) * on
        ox += m * dx / r * -16; oy += m * dy / r * -12; hi += m * .4
        tr = tss(dx.abs(), 2.0, .4) * tss(dy, 0, -6) * tss(dy, -150, -20) * on; clear = torch.maximum(clear, tr); ox += tr * dx * -3
    return ox, oy, hi, clear
P = SCR["center"] if SCR else (640, 360); SD = SCR["depth"] if SCR else PD; ns = np.array(SCR["facing"] if SCR else [-.8, 0, .6], float); ns /= np.linalg.norm(ns)
def lights(img, u, v, d, n, day, il, t, him, S):
    """img: linear colour. returns the relit linear colour"""
    X = torch.stack([P[0] - u, P[1] - v, -(d[:, 0] - SD) * Z], 1); r2 = (X * X).sum(1, keepdim=True); L = X / torch.sqrt(r2 + 1)
    nl = (n * L).sum(1, keepdim=True); wrap = .28 if him else .12; E = ((nl + wrap) / (1 + wrap)).clamp(0) ** 1.15
    cs = -(L * torch.tensor(ns.astype(np.float32), device=dev).view(1, 3, 1, 1)).sum(1, keepdim=True); E = E * tss(cs, -.05, .75) / (1 + r2 / (215. ** 2 if him else 150. ** 2))
    alb = img / il
    if him: alb = alb + ((alb * col((.30, .52, .18))).sum(1, keepdim=True) * col((1.06, .98, .92)) - alb) * .42      # a white screen takes the lamp's yellow out of the skin
    rl = torch.sqrt((u - LX) ** 2 + ((v - LY) * 1.05) ** 2)[:, None]; fall = torch.exp(-(rl / 370) ** 2) * 1.35 + .028
    lamp = S["lamp"] * (1 - S["fall"] + S["fall"] * fall)
    if S["rain"] > 0:
        ca = noise(n1, u * 1.0, v * .8 - t * 88) * .62 + noise(n2, u * 1.3 + 90, v * .9 - t * 47) * .5; ca = (1 + (.85 * ca).clamp(-.85, 2.2) * S["rain"])
    else: ca = 1
    st = col(S["day"]) * ca + col((.75, .88, 1.15)) * S["flash"] + col((1.0, .84, .60)) * S["car"] * torch.exp(-((u - S["carx"]) / 85) ** 2)[:, None]
    if him:
        rim = ((n * torch.tensor([-.74, -.30, -.35], device=dev).view(1, 3, 1, 1)).sum(1, keepdim=True) + .42).clamp(0) ** 1.6
        dayc = .30 * (1 - S["fall"]) + S["fall"] * .95 * rim; o = img * (col(S["lampc"]) * (lamp * (1 - .30 * (1 - S["fall"]))) + st * dayc)
    else: o = img * (col(S["lampc"]) * lamp * (1 - day) + st * day)
    return o + alb * (col((.37, .70, 1.46) if him else (.43, .76, 1.30)) * E * S["lap"] + col((.40, .62, 1.0)) * S["amb"] * (.65 - .35 * n[:, 1:2]))
def state(t):
    t = t * TK; dm, of, lt, cr = EV["screen_dim"], EV["screen_off"], EV["lightning"], EV["car"]
    s = keys(t, [(0, [1]), (dm, [1]), (dm + .3, [.34]), (of, [.34]), (of + .23, [.008]), (99, [.008])])[0]; s *= 1 + .018 * math.sin(t * 5.1) * math.sin(t * 2.3)
    fl = sum(a * math.exp(-(t - x) / d) * (t >= x) for x, a, d in ((lt, .55, .07), (lt + .19, .95, .16), (lt + .57, .35, .30)))
    return dict(day=keys(t, [(0, [1, 1, 1]), (1.6, [1, 1, 1]), (4.0, [.98, .48, .25]), (6.0, [.22, .18, .32]), (8.0, [.050, .078, .150]), (24, [.044, .070, .140])]),
        lamp=keys(t, [(0, [1]), (1.6, [1]), (4.2, [.72]), (6.6, [.46]), (9, [.36]), (19.5, [.27]), (24, [.23])])[0], lampc=keys(t, [(0, [1, 1, 1]), (2, [1, 1, 1]), (6.6, [1.08, .78, .48])]), fall=ss(t, 1.8, 7.2),
        lap=keys(t, [(0, [0]), (2.6, [.04]), (6, [.95]), (9, [2.1]), (24, [2.5])])[0] * s * (1 if SCR else 0), amb=keys(t, [(0, [0]), (3, [0]), (8, [.007]), (24, [.006])])[0],
        scr=keys(t, [(0, [1]), (4, [1]), (11, [1.35]), (24, [1.45])])[0] * s, rain=ss(t, 5.8, 8.6), flash=fl * .55, car=.42 * ss(t, cr, cr + .8) * (1 - ss(t, cr + 2.2, cr + 3)), carx=300 + (t - cr) * 175,
        view=keys(t, [(0, [1, 1, 1]), (1.6, [1, 1, 1]), (4.0, [1.05, .54, .32]), (6.0, [.15, .14, .28]), (8.0, [.018, .030, .064]), (24, [.014, .024, .052])]), g=ss(t, 1.0, 5.6))
def ss6(x): x = min(1, max(0, x)); return x * x * x * (x * (6 * x - 15) + 10)
def cam(t):
    p = t / (N / FPS); e = .13 * p + .87 * ss6((p - .22) / .74); fl = (1.3 * math.sin(t * .61) + .8 * math.sin(t * .37 + 1), 1.0 * math.sin(t * .47 + 2)); q = min(1, p * 5)
    if fmt == "wide": (x0, y0, w0), (x1, y1, w1) = CAM["wide"]["from"], CAM["wide"]["to"]; w = w0 * (w1 / w0) ** e; k = (w0 - w) / (w0 - w1); cx, cy = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
    else:                                                          # him, then the window while the day goes, then back to him in the dark
        c = CAM["tall"]; s = t * TK; w = c["w"][0] * (c["w"][1] / c["w"][0]) ** ss6((s - 7.6) / 13.2); k = ss6((s - 7.0) / 10.4); cx = c["him"] - (c["him"] - c["window"]) * ss6((s - .7) / 5.2) + (c["back"] - c["window"]) * k + 1.2 * s; cy = c["y"][0] + (c["y"][1] - c["y"][0]) * k
    return w, cx + fl[0] * q, cy + fl[1] * q, e
yy, xx = torch.meshgrid((torch.arange(OH, device=dev) + .5) / OH - .5, (torch.arange(OW, device=dev) + .5) / OW - .5, indexing="ij"); vig = (1 - tss(torch.sqrt((xx * 1.0) ** 2 + (yy * (.8 if fmt == "wide" else .9)) ** 2), .28, .80) * .62)[None, None]
dust = np.random.RandomState(4).rand(70, 6)
GAP = C["person"].get("hair_gap"); G0, G1, G2, G3 = GAP or (0, 0, 0, 0)
@torch.no_grad()
def frame(i, src, mat):
    t = i / FPS; q_ = t * TK; S = state(t); w, cx, cy, e = cam(t); u = (cx + xx * w)[None]; v = (cy + yy * w * OH / OW)[None]; hw = (OH, OW)
    live = src
    # him
    a = samp(mat, u, v, True).clamp(0, 1); a = tss(a, .06, .94)
    him8 = samp(live, u, v, True).clamp(0, 1); pl = samp(plate, u, v).clamp(0, 1)
    gap = 1 - tss(blur((him8 - pl).abs().max(1, keepdim=True)[0], 1.2), .09, .21)                 # curtain seen between his curls and fingers
    gap = (blur(gap, 1.6) * 1.9).clamp(0, 1); a = a * (1 - gap * (tss(u, G0, G0 + 25) * tss(u, G1, G1 - 20) * tss(v, G2, G2 + 25) * tss(v, G3, G3 - 20))[:, None]) if GAP else a; hf = ((him8 - (1 - a) * pl) / a.clamp(min=.2)).clamp(0, 1); hf = torch.minimum(hf, him8 + .08); hf = hf * tss(a, .02, .5) + him8 * .55 * (1 - tss(a, .02, .5))
    dh = T(np.array(depth_all[i], np.float32))[None, None]; ms = F.interpolate(mat, (360, 640), mode="area"); me = (ms > .9).float(); dhs = blur(dh * me, 2.0) / blur(me, 2.0).clamp(min=.02); dhs = torch.where(blur(me, 2.0) > .02, dhs, dh); nh_ = samp(normals(dhs), u, v); nh_ = nh_ / nh_.norm(dim=1, keepdim=True)
    H_ = lights(lin(hf), u, v, samp(dhs, u, v), nh_, None, .50, t, True, S)
    # the room, each depth moving at its own speed as the camera goes in
    ub, vb = u, v
    for _ in range(3):
        b = samp(bgds, ub, vb)[:, 0] - PD; f = 1 + .024 * e * b; ub = cx + (u - cx - 5.0 * e * b) / f; vb = cy + (v - cy) / f
    b = samp(bgd, ub, vb); md = samp(F.max_pool2d(F.interpolate(mat, (720, 1280), mode="area"), 13, 1, 6), ub, vb); md = tss(md, .0, .35); bc = lin(samp(live, ub, vb) * (1 - md) + samp(plate, ub, vb) * md)
    nb = samp(bgn, ub, vb); nb = nb / nb.norm(dim=1, keepdim=True); sm = samp(scr, ub, vb)
    B_ = lights(bc, ub, vb, b, nb, samp(daymap, ub, vb), samp(illum, ub, vb), t, False, S); B_ = B_ * (1 - sm) + bc * sm * S["scr"] * col(1 + (np.array([.93, 1.0, 1.16]) - 1) * S["g"])
    if WIN and float(ub.min()) < WEDGE:
        wk = samp(winkey, ub, vb); sv = lambda tex, x, y: F.grid_sample(tex, torch.stack([x / (GW / 2) - 1, y / (GH / 2) - 1], -1), mode="bilinear", padding_mode="reflection", align_corners=False)
        def view(x, y):
            o = (sv(facb, x, y) * ss(q_, .8, 3) + sv(fac, x, y) * (1 - ss(q_, .8, 3))) * (col(S["view"]) + col((.7, .85, 1.2)) * S["flash"] * .8)
            for m, on, c, p in LW: k = ss(q_, on, on + .25) * p * (1 if c[0] == 1.0 else .8 + .2 * math.sin(t * 7) * math.sin(t * 3.1)); o = o + sv(m, x, y) * col(c) * k * .62 * (.78 + .22 * torch.sin(y * 1.25)[:, None])
            return o
        if S["rain"] > 0:
            dx, dy, hi, cl = rain(ub, vb, t, S["rain"]); vw = view(ub + dx, vb + dy) * (1 + .5 * hi[:, None]) + hi[:, None] * col((.16, .22, .34)) * .55; mist = view(ub, vb) ; vw = vw * .94 + .06 * mist
        else: vw = view(ub, vb)
        B_ = B_ * (1 - wk) + vw * wk
    A = (1.0 + 4.6 * ss(q_, 3, 19)) * (OW / 1920 if fmt == "wide" else .9) * S["g"]; coc = (A * (b - PD + .15).abs() - .5).clamp(0) * (1 - .9 * samp(winkey, ub, vb) * (1 - ss(q_, 12.5, 16)))
    if A > .3:
        lv = [(0., B_)] + [(s, big(B_, s, hw)) for s in (2.0, 5.0, 11.0)]; o = lv[0][1]
        for (s0, _), (s1, l1) in zip(lv, lv[1:]): o = o + (l1 - o) * ((coc - s0) / (s1 - s0)).clamp(0, 1)
        B_ = o
    c = B_ * (1 - a) + H_ * a
    # air: lamp haze and slow dust
    if S["g"] > 0:
        rl = torch.sqrt((u - LX) ** 2 + (v - LY + 10) ** 2)[:, None]; hz = torch.exp(-rl / 210) * (.8 + .22 * noise(nh, u * .5 + t * 5, v * .5 - t * 3)); c = c + hz * col((1, .66, .34)) * .085 * S["g"] * (S["lamp"] * 2.2)
        rs = torch.sqrt((u - P[0] + 30) ** 2 + (v - P[1] + 20) ** 2)[:, None]; c = c + torch.exp(-rs / 120) * col((.45, .68, 1.0)) * .030 * S["lap"]
        im = np.zeros((OH // 2, OW // 2, 3), np.float32); kx = OW / 2 / w
        for q in dust:
            z = 1.0 + q[2] * .9; px = (q[0] * 1100 + 200 + t * (3 + 5 * q[3]) + 9 * math.sin(t * .5 + q[4] * 9)); py = (q[1] * 620 + 40 + t * (2.5 * q[5] - 3.5) + 6 * math.sin(t * .4 + q[3] * 9))
            x, y = (px - cx) * z * kx + OW / 4, (py - cy) * z * kx + OH / 4; r = .8 + 2.6 * q[5] ** 3 * z
            if not (0 < x < OW / 2 and 0 < y < OH / 2): continue
            dl = math.hypot(px - LX, py - LY); dp = math.hypot(px - P[0] + 30, py - P[1] + 30); I = np.array([1, .68, .36]) * math.exp(-(dl / 420) ** 2) * S["lamp"] * 1.5 + np.array([.55, .78, 1.0]) * math.exp(-(dp / 190) ** 2) * S["lap"] * .8
            cv2.circle(im, (int(x * 16), int(y * 16)), max(8, int(r * 16)), tuple((I * .16 / (1 + r * .7) * (.6 + .4 * math.sin(t * 1.3 + q[4] * 20))).tolist()), -1, cv2.LINE_AA, 4)
        c = c + F.interpolate(blur(T(im).permute(2, 0, 1)[None], .9), hw, mode="bilinear", align_corners=False) * S["g"]
    # lens and film
    g = S["g"]; k = OW / 1920 if fmt == "wide" else 1.0; b1, b2, b3 = big(c, 10 * k, hw), big(c, 38 * k, hw), big(c, 120 * k, hw); c = c * (1 - .16 * g) + (b1 * .06 + b2 * .06 + b3 * .034) * g
    hl = (c.max(1, keepdim=True)[0] - .55).clamp(0, 1.5); c = c + big(hl, 9 * k, hw) * col((1, .22, .06)) * .10 * g
    st = F.interpolate(blur(F.avg_pool2d(hl, (4, 16)), .8), (OH // 4, OW // 16), mode="bilinear"); kk, r = gk(OW / 16 / 9); st = F.conv2d(F.pad(st, (r, r, 0, 0)), kk.view(1, 1, 1, -1)); c = c + F.interpolate(st, hw, mode="bilinear") * col((.30, .55, 1.0)) * .085 * S["fall"]
    c = c * (1 - g + g * vig); c = c * (1 + .34 * g); c = torch.where(c > .62, .62 + .38 * (1 - torch.exp(-(c - .62) / .38)), c).clamp(0, 1) ** (1 / 2.2)
    if g > 0:
        y = (c * col([.2126, .7152, .0722])).sum(1, keepdim=True); d = y + (c - y) * (1 - .06 * g); s_ = d * d * (3 - 2 * d); d = d + (s_ - d) * .55 * g
        d = d + g * (col((-.012, .004, .016)) * (1 - tss(y, .0, .45)) + col((.014, .003, -.014)) * tss(y, .35, .9)); c = d * (1 - .004 * g) + .004 * g
    rx, ry = rng.randint(0, 100), rng.randint(0, 100); gn = grain[i % 5][..., ry:ry + 1080, rx:rx + 1920]; gn = gn if fmt == "wide" else F.pad(gn.transpose(2, 3), (0, 0, 0, 0))
    y = c.mean(1, keepdim=True); c = c + blur(gn, .62) * (.008 + .021 * g) * (.35 + (y * (1 - y)) * 2.6)
    out = 1 - ss(q_, EV["fade"], EV["fade"] + .6); c = c * out
    if fmt == "wide": h = 138 * ss(q_, 1.8, 5.2); m = tss((yy + .5) * OH, h - .5, h + .5) * tss((.5 - yy) * OH, h - .5, h + .5); c = c * (m if h > .6 else 1)
    return (c[0].clamp(0, 1).permute(1, 2, 0) * 65535).cpu().numpy().astype(np.uint16)
def reader(i0, n=None): return subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{i0 / 30 + .001 if i0 else 0:.4f}", "-i", "sr.mov"] + (["-frames:v", str(n)] if n else []) + ["-f", "rawvideo", "-pix_fmt", "rgb48le", "-"], stdout=subprocess.PIPE)
def load(p, i):
    b = p.stdout.read(2560 * 1440 * 6); f = T((np.frombuffer(b, np.uint16).reshape(1440, 2560, 3)).astype(np.float32) / 65535).permute(2, 0, 1)[None]
    q = f"matte2/{i:04d}.jpg"; return f, T(cv2.imread(q, 0).astype(np.float32) / 255)[None, None]
if mode == "still":
    for s in sys.argv[3:]:
        i = min(N - 1, int(float(s) * FPS)); p = reader(i, 1); f, m = load(p, i); o = frame(i, f, m); cv2.imwrite(f"look/{fmt}_{float(s):05.2f}.png", (o[:, :, ::-1] >> 8).astype(np.uint8))
else:
    a, b, out = int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; p = reader(a, b - a); import time; t0 = time.time()
    e = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{OW}x{OH}", "-r", "24", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "prores_videotoolbox", "-profile:v", "hq", "-pix_fmt", "p210le", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", out], stdin=subprocess.PIPE)
    for i in range(a, b): f, m = load(p, i); e.stdin.write(frame(i, f, m).tobytes()); (i % 40 == 0) and print(i, round(time.time() - t0, 1), flush=True)
    e.stdin.close(); e.wait(); print("done", a, b, round(time.time() - t0, 1))
