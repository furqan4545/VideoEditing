import asyncio, os, sys, numpy as np, cv2
from playwright.async_api import async_playwright
W, H = 1080, 1920; D = 76
async def ink():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--allow-file-access-from-files']); pg = await b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
        for l in 'kr':
            await pg.goto('file://' + os.path.abspath('ink.html') + '?l=' + l); await pg.evaluate('window.__done'); await pg.screenshot(path=f'ink_{l}.png', omit_background=True)
        await b.close()
asyncio.run(ink())
rd = lambda f, m=cv2.IMREAD_UNCHANGED: cv2.imread(f, m)
paper = rd('paper_white.png', 1).astype(np.float32); img = paper.copy()
over = lambda dst, rgb, a: dst * (1 - a[..., None]) + rgb * a[..., None]
place = lambda src, x, y, s: cv2.warpAffine(src, np.float32([[s, 0, x], [0, s, y]]), (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
def down(src, s):                                        # clean downscale first, then place
    return cv2.resize(src, (int(round(src.shape[1] * s)), int(round(src.shape[0] * s))), interpolation=cv2.INTER_AREA)
def put(src, x, y):
    out = np.zeros((H, W) + src.shape[2:], np.float32); h, w = src.shape[:2]; x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h); out[y0:y1, x0:x1] = src[y0 - y:y1 - y, x0 - x:x1 - x]; return out
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
# warm light of the flame on the paper
gl = np.exp(-(((xx - 540) / 330) ** 2 + ((yy - 1080 - D) / 300) ** 2)); img = img * (1 - gl[..., None] * np.array([.22, .10, .0], np.float32))
# floor shadow, table
sh = rd('shadow.png', 0).astype(np.float32) / 255; img *= (1 - 0.70 * sh[..., None])
tb = rd('table.png').astype(np.float32); img = over(img, tb[..., :3], tb[..., 3] / 255)
# the iMac with the launch on its screen
S = 540 / 1585; IX, IY = 270, 1468 + D - int(round(1514 * S)); im = rd('imac_blank.png'); al = cv2.GaussianBlur(cv2.erode(cv2.morphologyEx(im[..., 3], cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61))), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))), (0, 0), 2.5); im[..., 3] = al; pre = im.astype(np.float32); pre[..., :3] *= pre[..., 3:] / 255
p = put(down(pre, S), IX, IY); ia = p[..., 3] / 255; irgb = p[..., :3] / np.maximum(ia, 1e-3)[..., None]
glass = put(down(rd('imac_glass.png', 0).astype(np.float32) / 255, S), IX, IY); edge = put(down(rd('imac_edge.png', 0).astype(np.float32) / 255, S), IX, IY); refl = put(down(rd('imac_refl.png', 0).astype(np.float32) / 255, S), IX, IY)
at = rd('atlas_clean.png', 1); s = 0.428; OX, OY = int(round(540 - 1086 * s)), 556
A = put(down(at.astype(np.float32), s), OX, OY)
# contact shadow of the iMac on the table
cs = np.exp(-(((xx - 548) / 250) ** 4)) * np.exp(-((yy - 1466 - D) / 13) ** 2) * .62 + np.exp(-(((xx - 570) / 300) ** 2)) * np.exp(-((yy - 1478 - D) / 26) ** 2) * .28
img *= (1 - np.clip(cs, 0, .85) * (tb[..., 3] / 255))[..., None]
ds = cv2.GaussianBlur(ia, (0, 0), 20); ds = np.roll(np.roll(ds, 12, 0), 24, 1) * (1 - tb[..., 3] / 255) * np.clip((1440 + D - yy) / 60, 0, 1); img *= (1 - .42 * ds)[..., None]
rim = np.clip(ia - cv2.GaussianBlur(ia, (0, 0), 5), 0, 1) * 2; irgb = irgb * (1 - .22 * np.clip(rim, 0, 1))[..., None] * .97
img = over(img, irgb, ia)
scr = A * 1.04; scr = scr * (1 - .40 * (edge ** 1.6)[..., None]); scr = scr + (255 - scr) * (refl * .10)[..., None]; img = over(img, np.clip(scr, 0, 255), glass)
# flame light on the bezel
bez = np.clip(ia - glass, 0, 1) * np.exp(-(((xx - 540) / 190) ** 2 + ((yy - 1000 - D) / 120) ** 2)); img = np.clip(img + bez[..., None] * np.array([40, 110, 170], np.float32) * .55, 0, 255)
# the rocket and its flame, out of the screen
m = cv2.resize(rd('atlas_mask.png', 0), (at.shape[1], at.shape[0])).astype(np.float32) / 255
Yp, Xp = np.mgrid[0:at.shape[0], 0:at.shape[1]].astype(np.float32)
lim = np.where(Yp < 1200, 995, 985 - (Yp - 1200) * .16); m *= np.clip((Xp - lim) / 10, 0, 1)            # not the launch tower's arm on the left
f = at.astype(np.float32); m = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3))), (0, 0), 1.6)
R = put(down(m, s), OX, OY); fire = put(down(np.clip((f.min(2) - 150) / 70, 0, 1) * np.exp(-np.clip(np.abs(Xp - 1100) - 60 - np.clip(Yp - 1216, 0, 900) * .20, 0, 900) / 26) * np.clip((Yp - 1150) / 60, 0, 1) * np.clip((1900 - Yp) / 200, 0, 1), s), OX, OY)
# soft shadow of the rocket on the paper
rs = cv2.GaussianBlur(R, (0, 0), 14); rs = np.roll(np.roll(rs, 16, 0), 18, 1) * np.clip((985 + D - yy) / 60, 0, 1); img *= (1 - .34 * rs)[..., None]
# glow round the nozzle on the paper
g2 = np.exp(-(((xx - 540) / 105) ** 2 + ((yy - 1005 - D) / 95) ** 2)); img = img + (np.array([150, 215, 255], np.float32) - img) * (g2 * .62 * (1 - glass * .6))[..., None]
img = over(img, A, np.clip(np.maximum(R, fire * .9), 0, 1))
# smoke rolling out of the screen, over the chin and onto the table
hsv_s = (f.max(2) - f.min(2)) / np.maximum(f.max(2), 1); smoke = np.clip((.30 - hsv_s) / .12, 0, 1) * np.clip((f.mean(2) - 120) / 50, 0, 1)
k = smoke * np.clip((Yp - 1830) / 130, 0, 1) * np.clip((Xp - 330) / 160, 0, 1) * np.clip((1800 - Xp) / 160, 0, 1)
k = cv2.morphologyEx(k, cv2.MORPH_CLOSE, np.ones((25, 25))); k = cv2.GaussianBlur(k, (0, 0), 5)
SM = put(down(k, s), OX, OY)
# it spills over the bottom of the screen and a little over its sides, and thins out before the chin ends
edge_x = 246 - 40 * np.clip((yy - 1330 - D) / 90, 0, 1); lump = 16 * np.sin(xx / 31.0) + 11 * np.sin(xx / 13.0 + 1.3)
fall = np.clip((edge_x - np.abs(xx - 540)) / 46, 0, 1) * np.clip((yy - 1225 - D) / 60, 0, 1) * np.clip((1408 + D + lump - yy) / 46, 0, 1)
SM = SM * fall; ss = cv2.GaussianBlur(SM, (0, 0), 9); img *= (1 - .34 * np.roll(ss, 9, 0) * (1 - SM))[..., None]
img = over(img, np.clip(A * 1.04 + 4, 0, 255), np.clip(SM, 0, 1))
# marker ink, sunk into the paper's tooth
tooth = paper.mean(2); tooth = (tooth - cv2.GaussianBlur(tooth, (0, 0), 6)) / 12
for l, c in (('k', (22, 20, 20)), ('r', (28, 20, 213))):
    L = rd(f'ink_{l}.png').astype(np.float32); a = np.clip(L[..., 3] / 255 * (.955 + .06 * np.clip(-tooth, -2, 2)), 0, 1); img = over(img, np.array(c, np.float32) * (paper / 250), a)
cv2.imwrite('cover.png', np.clip(img, 0, 255).astype(np.uint8)); cv2.imwrite('cover.jpg', np.clip(img, 0, 255).astype(np.uint8), [1, 94]); print('cover written')
