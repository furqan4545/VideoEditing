# textured paper, never flat:  $PY tools/gen_paper.py film/img/paper.jpg [white|cream|black] [seed]
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter
OUT = sys.argv[1]; KIND = sys.argv[2] if len(sys.argv) > 2 else "cream"; SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 35
BASE, TOOTH, FOLD, MOTT = {"white": ((243, 242, 239), 14, 7, .022), "cream": ((236, 230, 218), 9, 7, .035), "black": ((19, 19, 21), 9, 3, .05)}[KIND]; W, H = 1080, 1920; rng = np.random.default_rng(SEED)
def field(s): f = gaussian_filter(rng.standard_normal((H, W)), s, mode="wrap"); return f / (f.std() + 1e-9)
def lit(h, a): gy, gx = np.gradient(h); sh = -(gx * .75 + gy * .65); return a * sh / (np.percentile(np.abs(sh), 99.5) + 1e-9)
mott = .55 * field(170) + .3 * field(60) + .15 * field(20); tooth = .6 * field(1.4) + .4 * field(3.5); fold = .65 * (1 - np.abs(field(220))) + .35 * (1 - np.abs(field(110)))
img = np.array(BASE, np.float32)[None, None] * (1 + MOTT * mott[..., None]) + (lit(tooth, TOOTH) + lit(gaussian_filter(fold, 2.), FOLD))[..., None] + (rng.standard_normal((H, W)) * (2. if KIND != "black" else 1.2))[..., None]
im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
if KIND != "black":
    fib = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(fib)
    for _ in range(800):
        x, y, a, L, c = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0, 6.28), rng.uniform(8, 34), rng.normal(0, .05); pts = []
        for _k in range(int(L / 2) + 2): pts.append((x, y)); x += 2 * np.cos(a); y += 2 * np.sin(a); a += c
        d.line(pts, fill=(255, 252, 244, int(rng.uniform(50, 110))) if rng.random() < .6 else (140, 122, 98, int(rng.uniform(18, 40))), width=1)
    im = Image.alpha_composite(im, fib.filter(ImageFilter.GaussianBlur(.6)))
im.convert("RGB").save(OUT, quality=94); print("wrote", OUT)
