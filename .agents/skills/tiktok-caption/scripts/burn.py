"""Burn the TikTok caption onto a finished video (talking head, screen recording, anything).

  ~/.local/share/onetake/.venv/bin/python .agents/skills/tiktok-caption/scripts/burn.py IN.mp4 CHUNKS.json OUT.mp4 [--y 1440] [--width 650] [--crf 17]

CHUNKS.json: what timing.py writes ({"chunks": [...]}), a bare chunk list, or a film's timing.js (window.TIMING = {...}).
The caption is drawn by the same tiktok_caption.js the HTML films use, in headless Chromium (transparent screenshots of the
caption band only), then laid over the video with ffmpeg. Words fade in over 0.2 s, so every video frame inside a fade gets
its own image; a still caption is drawn once. The band is scaled to the input width (1080 = 1:1). The sound is copied
untouched; fps, frame count and duration stay the same. Encode: libx264 -crf 17 -pix_fmt yuv420p.
"""
import argparse, asyncio, base64, io, json, math, os, subprocess, sys
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("src"); ap.add_argument("chunks"); ap.add_argument("out")
ap.add_argument("--y", type=float, default=1440, help="caption block centre in a 1080 x 1920 frame (reel 59: 1440)")
ap.add_argument("--width", type=float, default=650, help="every line is sized to this width (reel 59: 650)")
ap.add_argument("--crf", type=int, default=17)
A = ap.parse_args()

HERE = os.path.dirname(os.path.abspath(__file__)); SK = os.path.join(HERE, "..")
JS = open(os.path.join(SK, "tiktok_caption.js"), encoding="utf-8").read().replace("</script>", "<\\/script>")   # inlined into a script tag
FONT = "data:font/ttf;base64," + base64.b64encode(open(os.path.join(SK, "fonts", "MontserratVF.ttf"), "rb").read()).decode()

raw = open(A.chunks, encoding="utf-8").read().strip()
if raw.startswith("window."): raw = raw.split("=", 1)[1].strip().rstrip(";")          # a film's timing.js
C = json.loads(raw); C = C["chunks"] if isinstance(C, dict) else C
if not C: sys.exit("burn.py: no caption chunks")

pr = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
    "stream=width,height,r_frame_rate,nb_frames,start_time,color_space,color_transfer,color_primaries:stream_side_data=rotation:format=duration",
    "-of", "json", A.src]))
st = pr["streams"][0]; vw, vh = st["width"], st["height"]
if any(abs(int(float(sd.get("rotation", 0)))) in (90, 270) for sd in st.get("side_data_list", [])): vw, vh = vh, vw   # ffmpeg turns it upright
rate = st["r_frame_rate"]; num, den = rate.split("/"); fps = float(num) / float(den)
dur = float(pr["format"]["duration"]); vstart = float(st.get("start_time") or 0)
N = int(st["nb_frames"]) if st.get("nb_frames", "").isdigit() else int(math.ceil(dur * fps))
if st.get("color_transfer") in ("arib-std-b67", "smpte2084"): print("burn.py: WARNING the input is HDR; tone-map it to SDR first (avconvert), captions are drawn in SDR white")
S = vw / 1080.0; FH = vh / S                                          # frame height in 1080-wide units

HTML = f"""<!doctype html><html><head><meta charset="utf-8"><style>html,body{{margin:0;background:transparent}}#o{{position:absolute;left:0;top:0;width:1080px;height:1920px}}</style></head>
<body><div id="o"></div><script>{JS}</script><script>
TikTokCaption.mount(document.getElementById('o'), {{ font: '{FONT}' }});
window.__ready = TikTokCaption.ready.then(() => TikTokCaption.build({json.dumps(C, ensure_ascii=False)}, {{ cy: {A.y}, width: {A.width} }}));
</script></body></html>"""


async def render(ff):
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=S)
        await pg.set_content(HTML); await pg.evaluate("window.__ready")
        if not await pg.evaluate("document.fonts.check('800 100px \"TikTokCaptionMON\"')"): sys.exit("burn.py: Montserrat did not load")
        bd = await pg.evaluate("TikTokCaption.bounds()")
        if not bd: sys.exit("burn.py: the chunks have no words")
        y0, y1 = bd["y0"], min(bd["y1"], 1920)
        if y1 > FH: print(f"burn.py: WARNING the caption band (y {y0}-{y1}) runs past the bottom of this {vw}x{vh} picture; move it with --y")
        clip = {"x": 0, "y": y0, "width": 1080, "height": y1 - y0}
        await pg.evaluate("TikTokCaption.draw(0, { hidden: true })")
        bw, bh = Image.open(io.BytesIO(await pg.screenshot(clip=clip, omit_background=True))).size
        oy = int(round(y0 * S)); blank = bytes(bw * bh * 4)
        times = [n / fps for n in range(N)]
        keys = await pg.evaluate("ts => ts.map(t => TikTokCaption.key(t))", times)
        proc = subprocess.Popen(ff(bw, bh, oy), stdin=subprocess.PIPE)
        prev, img, drawn = None, blank, 0
        try:
            for n, t in enumerate(times):
                k = keys[n]
                if k != prev:
                    if k == "": img = blank
                    else:
                        await pg.evaluate(f"TikTokCaption.draw({t!r})")
                        im = Image.open(io.BytesIO(await pg.screenshot(clip=clip, omit_background=True))).convert("RGBA")
                        if im.size != (bw, bh): sys.exit(f"burn.py: caption band size changed {im.size} != {(bw, bh)}")
                        img = im.tobytes(); drawn += 1
                    prev = k
                proc.stdin.write(img)
        except BrokenPipeError: pass
        try: proc.stdin.close()
        except BrokenPipeError: pass
        rc = proc.wait(); await b.close()
        if rc: sys.exit(f"burn.py: ffmpeg failed ({rc})")
        return drawn, len({k for k in keys if k}), (y0, y1), (bw, bh, oy)


def ffcmd(bw, bh, oy):
    shift = f"setpts=PTS-STARTPTS+{vstart}/TB," if vstart else ""
    colour = []
    for opt, key in (("-color_primaries", "color_primaries"), ("-color_trc", "color_transfer"), ("-colorspace", "color_space")):
        if st.get(key) and st[key] != "unknown": colour += [opt, st[key]]
    return ["ffmpeg", "-v", "error", "-y", "-i", A.src, "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{bw}x{bh}", "-r", rate, "-i", "-",
            "-filter_complex", f"[1:v]{shift}null[c];[0:v][c]overlay=0:{oy}:format=auto:eof_action=repeat[v]",
            "-map", "[v]", "-map", "0:a?", "-c:a", "copy", "-c:v", "libx264", "-crf", str(A.crf), "-pix_fmt", "yuv420p", *colour,
            "-movflags", "+faststart", A.out]


drawn, states, band, (bw, bh, oy) = asyncio.run(render(ffcmd))
po = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
    "stream=r_frame_rate,nb_read_packets:format=duration", "-of", "json", A.out]))
print(f"wrote {A.out}: {len(C)} chunks, {drawn} caption images ({states} distinct states) in band y {band[0]}-{band[1]} "
      f"({bw}x{bh} at y {oy}); in {N} frames @ {rate}, {dur:.3f} s -> out {po['streams'][0]['nb_read_packets']} frames @ "
      f"{po['streams'][0]['r_frame_rate']}, {float(po['format']['duration']):.3f} s")
