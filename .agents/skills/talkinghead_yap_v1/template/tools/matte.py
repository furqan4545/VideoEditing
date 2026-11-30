# Person cut-out for the text-behind shots with Robust Video Matting (resnet50, PeterL1n/RobustVideoMatting, GPL-3.0),
# run on the Mac's GPU (MPS). Video matting with a recurrent state, so hair and moving hands stay stable frame to frame.
#   film/frames/<id>/NNNN.jpg  ->  film/frames/<id>_fg/NNNN.webp  (RGBA: his pixels + alpha)
# run: ~/.local/share/rvm/.venv/bin/python tools/matte.py T1 T2 T3b [--ratio 0.375]
import os, sys, time
import numpy as np, torch
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/..")
os.environ.setdefault("TORCH_HOME", os.path.expanduser("~/.local/share/rvm/hub"))
ids = [a for a in sys.argv[1:] if not a.startswith("--")]
ratio = float(sys.argv[sys.argv.index("--ratio") + 1]) if "--ratio" in sys.argv else 0.375
dev = "mps" if torch.backends.mps.is_available() else "cpu"
model = torch.hub.load("PeterL1n/RobustVideoMatting", "resnet50", trust_repo=True).eval().to(dev)
isframe = lambda f: len(f) == 8 and f[:4].isdigit() and f.endswith(".jpg")
for pid in ids:
    src, dst = f"film/frames/{pid}", f"film/frames/{pid}_fg"
    os.makedirs(dst, exist_ok=True)
    files = sorted(f for f in os.listdir(src) if isframe(f)); t = time.time()
    load = lambda f: torch.from_numpy(np.asarray(Image.open(f"{src}/{f}").convert("RGB"), np.float32) / 255).permute(2, 0, 1)[None].to(dev)
    rec = [None] * 4
    with torch.no_grad():
        for f in files[:12][::-1]:                       # warm the recurrent state up before the first frame
            _, _, *rec = model(load(f), *rec, downsample_ratio=ratio)
        for f in files:
            x = load(f); fgr, pha, *rec = model(x, *rec, downsample_ratio=ratio)
            a = pha[0, 0].clamp(0, 1).cpu().numpy()
            rgb = (x[0].permute(1, 2, 0).cpu().numpy() * 255).astype(np.uint8)       # his real pixels, not the model's fgr
            rgba = np.dstack([rgb, (a * 255 + 0.5).astype(np.uint8)])
            Image.fromarray(rgba, "RGBA").save(f"{dst}/{f[:-4]}.webp", quality=94, alpha_quality=100, method=4)
    print(f"{pid}: {len(files)} frames in {time.time() - t:.1f} s")
