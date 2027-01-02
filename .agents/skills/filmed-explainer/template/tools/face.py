# 5. His picture: comp/face/<id>/NNNN.jpg (1.10x, 30 fps, with handles), eyes and fingertip per frame (Apple Vision), a head cut-out for
#    lines with cut=True -> comp/track.js.   face.py            all lines        face.py h2 c1      only these
from common import *
import json, glob, numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import median_filter, gaussian_filter1d
BIN = os.path.expanduser("~/.local/share/fingertip/"); MASK = os.path.expanduser("~/.local/share/text-behind/personmask"); only = sys.argv[1:]
def fill(a):
    n = len(next(x for x in a if x)); a = np.array([[np.nan] * n if x is None else x for x in a], float)
    for j in range(n): v = a[:, j]; ok = ~np.isnan(v); a[:, j] = np.interp(np.arange(len(v)), np.where(ok)[0], v[ok])
    return a
TR = json.loads(open("comp/track.js").read().split("window.TRACK=", 1)[1].split(";\n")[0]) if os.path.exists("comp/track.js") else {}
CL = "{}" if not os.path.exists("comp/track.js") else open("comp/track.js").read().split("window.CLIPTRACK=", 1)[1].split(";\n")[0]
for i, f in enumerate(reel.FACE):
    k = f["id"]; d = f"comp/face/{k}"
    if only and k not in only: continue
    os.makedirs(d, exist_ok=True); [os.remove(q) for q in glob.glob(d + "/*")]
    ff("-ss", f"{f0(i):.3f}", "-to", f"{f1(i):.3f}", "-i", f"takes/{f['take']}.mov", "-an", "-vf", f"setpts=(PTS-STARTPTS)/{HIS},fps=30,scale=1080:1920:flags=lanczos", "-q:v", "2", d + "/%04d.jpg")
    n = len(glob.glob(d + "/*.jpg")); out = subprocess.run([BIN + "eyes", d], capture_output=True, text=True).stdout.split("\n"); e = [json.loads(l) for l in out if l.strip()]
    assert any(e), f"{k}: no eyes found, is this the right part of the take?"
    e = gaussian_filter1d(median_filter(fill(e), (5, 1)), 2, axis=0); o = {"n": n, "last": min(n, f.get("last") or n), "cut": bool(f.get("cut")), "eyes": [[round(float(v)) for v in r[:4]] for r in e]}; msg = ""
    if f.get("finger"):
        h = [json.loads(l)["hands"] for l in subprocess.run([BIN + "hands", d], capture_output=True, text=True).stdout.split("\n") if l.strip()]; right = f["finger"] == "right"
        p = [next((q["itip"][:2] for q in hs if "itip" in q and (q["itip"][0] > 540) == right), None) for hs in h]; miss = sum(q is None for q in p)
        assert miss < len(p), f"{k}: no fingertip on the {f['finger']} side"
        t = gaussian_filter1d(median_filter(fill(p), (9, 1)), 3, axis=0); o["tip"] = [[round(float(v)) for v in q] for q in t]; o["side"] = f["finger"]; msg = f", fingertip missed in {miss}/{len(p)} frames"
    if f.get("cut"):
        m, c = d + "_mask", d + "_cut"; [os.makedirs(q, exist_ok=True) for q in (m, c)]; [os.remove(q) for q in glob.glob(m + "/*") + glob.glob(c + "/*")]; sh(MASK, d, m, "--mode", "person", stdout=subprocess.DEVNULL)
        for q in sorted(glob.glob(m + "/*")):
            s = pathlib.Path(q).stem; a = Image.open(q).convert("L").resize((1080, 1920), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.2)); im = Image.open(f"{d}/{s}.jpg").convert("RGB"); im.putalpha(a); im.save(f"{c}/{s}.webp", quality=92, method=2)
        msg += ", cut out"
    TR[k] = o; print(f"{k}: {n} frames, eyes at {o['eyes'][n // 2]}{msg}", flush=True)
TR = {f["id"]: TR[f["id"]] for f in reel.FACE if f["id"] in TR}
open("comp/track.js", "w").write("window.TRACK=" + json.dumps(TR) + ";\nwindow.CLIPTRACK=" + CL + ";\n")
