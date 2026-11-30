"""A textured paper background (1080x1920): warm cream, cloudy mottling, soft creases lit from the top left, visible
fibres and fine grain. Usage: python tools/gen_paper.py film/paper_tex.png [seed]"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter

OUT = sys.argv[1]; SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 35
W, H = 1080, 1920; rng = np.random.default_rng(SEED)
def field(sigma):   # smooth noise, unit std
    f = gaussian_filter(rng.standard_normal((H, W)), sigma, mode='wrap'); return f / (f.std() + 1e-9)

base = np.array([243, 242, 239], np.float32)                 # warm cream
mott = 0.55 * field(170) + 0.3 * field(60) + 0.15 * field(20)  # cloudy patches
# the paper's tooth (cold-press bumps) and soft fold lines, each shaded by a light from the top left on its own scale
def lit(h, amp):
    gy, gx = np.gradient(h); sh = -(gx * 0.75 + gy * 0.65); return amp * sh / (np.percentile(np.abs(sh), 99.5) + 1e-9)
tooth = 0.6 * field(1.4) + 0.4 * field(3.5)
fold = 0.65 * (1.0 - np.abs(field(220))) + 0.35 * (1.0 - np.abs(field(110)))   # ridges along the zero lines: crumple folds
shade = lit(tooth, 14.0) + lit(gaussian_filter(fold, 2.0), 7.0)
img = base[None, None, :] * (1 + 0.022 * mott[..., None]) + shade[..., None]
img += (rng.standard_normal((H, W)) * 2.0)[..., None]         # fine grain
img = np.clip(img, 0, 255).astype(np.uint8)

# fibres: few, fine, curved, sunk into the paper (low contrast)
fib = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(fib)
for _ in range(800):
    x, y = rng.uniform(0, W), rng.uniform(0, H); a = rng.uniform(0, np.pi * 2); L = rng.uniform(8, 34); c = rng.normal(0, 0.05)
    pts = []
    for k in range(int(L / 2) + 2):
        pts.append((x, y)); x += 2 * np.cos(a); y += 2 * np.sin(a); a += c
    light = rng.random() < 0.6
    col = (255, 252, 244, int(rng.uniform(50, 110))) if light else (140, 122, 98, int(rng.uniform(18, 40)))
    d.line(pts, fill=col, width=1)
fib = fib.filter(ImageFilter.GaussianBlur(0.6))
out = Image.alpha_composite(Image.fromarray(img).convert('RGBA'), fib)
# a few flecks
fl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(fl)
for _ in range(140):
    x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.6, 1.6); d.ellipse((x - r, y - r, x + r, y + r), fill=(120, 100, 80, int(rng.uniform(40, 110))))
out = Image.alpha_composite(out, fl.filter(ImageFilter.GaussianBlur(0.3))).convert('RGB')
out.save(OUT); print('wrote', OUT, out.size)
