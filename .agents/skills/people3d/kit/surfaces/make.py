#!/usr/bin/env python3
"""Makes the eight surface pictures of the 3D style from Poly Haven scans (CC0, see manifest.json).

    uv run --with numpy --with pillow python make.py <folder with <scan>.Diffuse.jpg and <scan>.nor_gl.jpg, 1k>

A picture has no colour of its own: red and green say how the surface leans, blue says how light or dark it is against
its surroundings (128 = neither). So a film keeps its own colours. Upside down, because a texture starts at the bottom.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

# Name in the kit: the scan, and how wide a change of tone may be and still count as detail (pixels).
SURFACES = {
    'jersey': ('jogging_melange', 60), 'denim': ('denmin_fabric_02', 60), 'linen': ('rough_linen', 40), 'oak': ('oak_veneer_01', 160),
    'leather': ('leather_white', 60), 'concrete': ('concrete_floor_02', 70), 'rock': ('rock_face_03', 150), 'asphalt': ('asphalt_04', 60),
}


def blur(a, r):
    """A soft blur that goes around the edges, because the scans repeat."""
    for axis in (0, 1, 0, 1):
        p = np.concatenate([np.take(a, range(-r - 1, 0), axis), a, np.take(a, range(r), axis)], axis)
        c = np.cumsum(p, axis, dtype=np.float64)
        n = a.shape[axis]
        a = (np.take(c, range(2 * r + 1, 2 * r + 1 + n), axis) - np.take(c, range(n), axis)) / (2 * r + 1)
    return a


src, out = Path(sys.argv[1]), Path(__file__).parent
for name, (scan, wide) in SURFACES.items():
    colour = np.asarray(Image.open(src / f'{scan}.Diffuse.jpg').convert('RGB'), np.float64) / 255
    light = (colour**2.2) @ np.array([0.2126, 0.7152, 0.0722])
    tone = np.clip(light / np.maximum(blur(light, wide), 1e-3) / 2, 0, 1)
    lean = np.asarray(Image.open(src / f'{scan}.nor_gl.jpg').convert('RGB'), np.float64)[..., :2] / 255
    if name in ('denim', 'jersey', 'linen'):  # folds of the scanned cloth would look like dents on a sleeve
        lean = lean - np.dstack([blur(lean[..., k], 5) for k in (0, 1)])
    mid = 128 / 255
    rgb = np.dstack([lean - lean.mean((0, 1)) + mid, tone - tone.mean() + mid])[::-1].clip(0, 1)
    file = out / f'{name}.jpg'
    Image.fromarray((rgb * 255 + 0.5).astype(np.uint8)).save(file, quality=88, subsampling=0, optimize=True)
    print(f'{name:9} tone varies {rgb[..., 2].std():.3f}  leans {np.abs(rgb[..., :2] - mid).mean() * 2:.3f}  {file.stat().st_size / 1e6:.2f} MB')
