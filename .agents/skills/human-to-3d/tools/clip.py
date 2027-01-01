#!/usr/bin/env python3
"""clip.py : a phone clip -> numbered frames the film can use (normal colour, upright, un-mirrored)

  PY tools/clip.py ~/Downloads/IMG_4955.MOV me --flip              # the whole clip
  PY tools/clip.py ~/Downloads/IMG_4955.MOV me --flip --from 1.5 --to 6

Writes film/clips/NAME/c/0000.jpg ..., clip.json and sound.wav. --flip is for the front camera: those clips are mirrored, so a
screen or a word behind him would read backwards in 3D. HDR phone clips are made normal first (Apple's own avconvert)."""
import argparse, json, os, subprocess, sys, tempfile
import cv2, numpy as np

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("clip"); ap.add_argument("name"); ap.add_argument("--flip", action="store_true")
ap.add_argument("--from", dest="a", type=float, default=0.0); ap.add_argument("--to", dest="b", type=float, default=1e9)
a = ap.parse_args(); src = os.path.expanduser(a.clip); out = f"film/clips/{a.name}"; os.makedirs(out + "/c", exist_ok=True)
pr = lambda f, *e: json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-of", "json", *e, f]))
v = pr(src, "-select_streams", "v:0", "-show_entries", "stream=color_transfer")["streams"][0]
if v.get("color_transfer") in ("arib-std-b67", "smpte2084"):
    sdr = f"{out}/sdr.mov"
    if not os.path.exists(sdr): subprocess.run(["avconvert", "-s", src, "-o", sdr, "-p", "PresetHighestQuality", "--replace"], check=True, stdout=subprocess.DEVNULL)
else: sdr = src
s = pr(sdr, "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:stream_side_data=rotation:format=duration")
st = s["streams"][0]; W, H = st["width"], st["height"]; rot = [int(x.get("rotation", 0) or 0) for x in st.get("side_data_list", [])]
if rot and abs(rot[0]) % 180 == 90: W, H = H, W
n, d = map(int, st["r_frame_rate"].split("/")); fps = round(n / d); dur = float(s["format"]["duration"]); b = min(a.b, dur)
if H < W: sys.exit("this clip is filmed sideways; these films are vertical. Film upright, or crop it first.")
sc = max(1080 / W, 1920 / H); w2, h2 = round(W * sc / 2) * 2, round(H * sc / 2) * 2
vf = f"fps={fps},scale={w2}:{h2}:flags=lanczos+accurate_rnd+full_chroma_int,crop=1080:1920" + (",hflip" if a.flip else "")
p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(a.a), "-i", sdr, "-t", str(b - a.a), "-vf", vf, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
k, sharp = 0, []
while len(buf := p.stdout.read(1080 * 1920 * 3)) == 1080 * 1920 * 3:
    im = np.frombuffer(buf, np.uint8).reshape(1920, 1080, 3)
    cv2.imwrite(f"{out}/c/{k:04d}.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 97, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    sharp.append(float(cv2.Laplacian(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.CV_32F).var())); k += 1
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a.a), "-i", src, "-t", str(b - a.a), "-vn", "-ac", "1", "-ar", "48000", f"{out}/sound.wav"])
lens = None                                             # the lens value iPhone writes into the video track
try:
    code = 'import AVFoundation\nlet s=DispatchSemaphore(value:0);Task{let a=AVURLAsset(url:URL(fileURLWithPath:CommandLine.arguments[1]));for t in (try? await a.load(.tracks)) ?? []{for m in (try? await t.load(.metadata)) ?? []{if let i=m.identifier?.rawValue,let v=try? await m.load(.value),i.contains("35mm"){print(v)}}};s.signal()};s.wait()'
    with tempfile.TemporaryDirectory() as td:
        open(td + "/l.swift", "w").write(code); r = subprocess.run(["swift", td + "/l.swift", src], capture_output=True, text=True, timeout=60).stdout.split(); lens = float(r[0]) if r else None
except Exception: pass
json.dump(dict(src=src, flip=a.flip, fps=fps, n=k, start=a.a, W=1080, H=1920, lens35=lens, sharp=[round(x) for x in sharp]), open(f"{out}/clip.json", "w"))
best = sorted(range(k), key=lambda i: -sharp[i])[:8]
print(f"{out}: {k} frames at {fps} a second, lens {lens} mm, sharpest frames {sorted(best)}")
