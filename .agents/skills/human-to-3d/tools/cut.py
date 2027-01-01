#!/usr/bin/env python3
"""cut.py : cut the person out of a clip and measure how far away everything is, around the join frames

  PYT tools/cut.py me 284 --around 26 --all    # PYT = ~/.local/share/film-depth/.venv/bin/python
  PYT tools/cut.py me 284,400 --around 0       # only the join frames themselves (he stands still there)

Writes a/NNNN.png (the person, hair included) and z/NNNN.npy (nearness, no units yet). Models, both already on this Mac:
Robust Video Matting (GPL-3.0 tool) and Depth Anything V2 Small (Apache-2.0). About 0.6 s a frame."""
import argparse, json, os, sys, time
import cv2, numpy as np, torch

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("name"); ap.add_argument("frames"); ap.add_argument("--around", type=int, default=26); ap.add_argument("--all", action="store_true", help="cut him out of every frame (0.1 s each): needed for path.py")
a = ap.parse_args(); D = f"film/clips/{a.name}"; C = json.load(open(D + "/clip.json")); N = C["n"]; t0 = time.time()
want = sorted({i for k in map(int, a.frames.split(",")) for i in range(max(0, k - a.around), min(N, k + a.around + 1))})
for s in "az": os.makedirs(f"{D}/{s}", exist_ok=True)
dev = "mps" if torch.backends.mps.is_available() else "cpu"
rd = lambda i: cv2.imread(f"{D}/c/{i:04d}.jpg")[:, :, ::-1].copy()
ten = lambda x: torch.from_numpy(x).to(dev).permute(2, 0, 1)[None].float() / 255

todo = [i for i in (range(N) if a.all else want) if not os.path.exists(f"{D}/a/{i:04d}.png")]
if todo:                                              # the cut-out remembers earlier frames, so start 12 frames before each run
    os.environ.setdefault("TORCH_HOME", os.path.expanduser("~/.local/share/rvm/hub"))
    m = torch.hub.load("PeterL1n/RobustVideoMatting", "resnet50", trust_repo=True, skip_validation=True, verbose=False).eval().to(dev); rec, last = [None] * 4, -99
    with torch.no_grad():
        for i in todo:
            if i != last + 1:
                rec = [None] * 4
                for j in range(max(0, i - 12), i): _, _, *rec = m(ten(rd(j)), *rec, downsample_ratio=0.25)
            _, al, *rec = m(ten(rd(i)), *rec, downsample_ratio=0.25); last = i
            cv2.imwrite(f"{D}/a/{i:04d}.png", (al[0, 0].clamp(0, 1) * 255 + .5).byte().cpu().numpy())
    del m
todo = [i for i in want if not os.path.exists(f"{D}/z/{i:04d}.npy")]
if todo:
    from transformers import AutoModelForDepthEstimation
    m = AutoModelForDepthEstimation.from_pretrained("depth-anything/Depth-Anything-V2-Small-hf").to(dev).eval()
    mu, sd = torch.tensor([.485, .456, .406], device=dev).view(1, 3, 1, 1), torch.tensor([.229, .224, .225], device=dev).view(1, 3, 1, 1)
    with torch.no_grad():
        for i in todo:
            x = ten(cv2.resize(rd(i), (1036, 1848), interpolation=cv2.INTER_AREA))
            np.save(f"{D}/z/{i:04d}.npy", m(pixel_values=(x - mu) / sd).predicted_depth[0].float().cpu().numpy().astype(np.float16))
print(f"{D}: {len(want)} frames cut out and measured ({want[0]} to {want[-1]}), {time.time() - t0:.0f} s")
