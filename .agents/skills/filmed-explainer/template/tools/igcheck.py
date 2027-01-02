# frames of the render cropped to what Instagram fullscreen shows (x 97-983), every half second: look at ALL of them before sending
# run: $PY tools/igcheck.py out/draft.mp4 look/ig      -> look/ig1.jpg, ig2.jpg, ...
import subprocess, io, sys, os
from PIL import Image, ImageDraw
src, out = sys.argv[1], sys.argv[2]; os.makedirs(os.path.dirname(out) or ".", exist_ok=True); dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout); ims, t = [], 0.
while t < dur - .02:
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", src, "-frames:v", "1", "-vf", "crop=886:1920:97:0,scale=200:-1", "-f", "image2pipe", "-c:v", "mjpeg", "-q:v", "3", "-"], capture_output=True).stdout
    if b: im = Image.open(io.BytesIO(b)).convert("RGB"); d = ImageDraw.Draw(im); d.rectangle((0, 0, 44, 14), fill=0); d.text((2, 1), f"{t:.1f}", fill=(255, 255, 0)); ims.append(im)
    t += .5
w, h = ims[0].size
for p in range(0, len(ims), 30):
    S = Image.new("RGB", (10 * w, 3 * h)); [S.paste(im, ((i % 10) * w, (i // 10) * h)) for i, im in enumerate(ims[p:p + 30])]; S.save(f"{out}{p // 30 + 1}.jpg", quality=86); print(f"{out}{p // 30 + 1}.jpg")
