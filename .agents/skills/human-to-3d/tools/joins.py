#!/usr/bin/env python3
"""joins.py out/film.mp4 : does anything jump where his clip becomes 3D, and where it comes back? Prints the change from frame to frame and
writes look/joins.jpg (seven frames round each join). A join is good when its own step is no bigger than the steps next to it."""
import asyncio, pathlib, subprocess, sys
import cv2, numpy as np
from playwright.async_api import async_playwright
f = sys.argv[1]; GPU = ["--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist", "--allow-file-access-from-files", "--disable-web-security"]
async def plan():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=GPU); pg = await b.new_page(); await pg.goto(pathlib.Path("film/comp.html").resolve().as_uri()); await pg.evaluate("window.__ready"); r = await pg.evaluate("H3D.F.list.map(s => [s.kind, s.t0, s.t1])"); await b.close(); return r
L = asyncio.run(plan()); J = [(L[i][2], f"{L[i][0]} to {L[i + 1][0]}") for i in range(len(L) - 1) if "live" in (L[i][0], L[i + 1][0])]; rows, bad = [], 0
for t, what in J:
    k = round(t * 30); raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, (k - 4) / 30 - .001):.4f}", "-i", f, "-frames:v", "9", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout; x = np.frombuffer(raw, np.uint8).reshape(-1, 1920, 1080, 3); s = [cv2.resize(q, (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32) for q in x]; d = [float(np.abs(s[i + 1] - s[i]).mean()) for i in range(len(s) - 1)]; ok = d[3] <= 1.6 * max(d[2], d[4]) + .5; bad += not ok
    print(f"{what} at {t:.2f} s: steps {' '.join(f'{v:.1f}' for v in d)}  -> {'smooth' if ok else 'JUMP: look at look/joins.jpg'}"); rows.append(np.hstack([cv2.resize(q, (300, 533), interpolation=cv2.INTER_AREA) for q in x[1:8]]))
cv2.imwrite("look/joins.jpg", np.vstack(rows)); sys.exit(bad)
