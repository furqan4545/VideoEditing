"""Put the cut into the Wants & Needs template and render it.      cd PROJECT; $PY <skill>/scripts/render.py out/NAME_v1.mp4 [--music SONG --from SEC]

Frames him with his eyes on y 668 and the reference's head size, lays the captions and visuals.json into their places, voice at -14 LUFS with the
music 15 LU under it. Prints what breaks the template and writes look/sheet.jpg: every line with the template drawn on top. Look at it.

visuals.json: [{"src": "visuals/a.png", "zone": "top", "from": "a website", "to": "bunch of"}]
  zone: top | bottom (default) | top-wide | bottom-wide | full (whole screen, for a page he has to read; his captions stay)      from / to: seconds, or words he says (to = until those words; left out = end of the line)
"""
import argparse, json, os, re, subprocess, sys
from multiprocessing import Pool
import cv2, numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from captions import cuts, script
TPL = json.load(open(HERE + "/../template.json")); W, H = TPL["frame"]; FPS = 30; E = TPL["eyes"]; Z = TPL["zones"]; FACE = os.path.expanduser("~/.local/share/wants-and-needs/face")
T = json.load(open("cut/timing.json")); P = T["pieces"]; CAP = json.load(open("captions.json")); CUT = cuts(); N = int(round(T["dur"] * FPS)); PLACE = {}; CP, VIS = {}, []


def ycc(kr, kb): kg = 1 - kr - kb; return np.array([[kb, kg, kr], [.5, -kg / 2 / (1 - kb), -kr / 2 / (1 - kb)], [-kb / 2 / (1 - kr), -kg / 2 / (1 - kr), .5]])
M709 = np.linalg.inv(ycc(.2126, .0722)) @ ycc(.299, .114)          # the JPEG frames hold BT.709 video, OpenCV reads them as BT.601: this puts his skin back


def place(V):
    """Eyes near (540, 668), the frame always covered. Exact template when the take is wide enough (one head size for the whole reel).
    Close take: eyes on the line, the captions straight under his chin (one place for the whole reel) and every picture right under the captions.
    No room there (arm's length)? Then pictures fill the screen, and only a "top" one shows the whole take to fit above his head.
    Returns how far the captions moved down."""
    F = {}; tmp = "look/_face"
    for p in P:
        os.makedirs(tmp, exist_ok=True); [os.remove(f"{tmp}/{f}") for f in os.listdir(tmp)]
        for k in range(p["pad"], p["frames"] - p["pad"], 5): os.symlink(os.path.abspath(f"film/frames/{p['id']}/{k:04d}.jpg"), f"{tmp}/{k:04d}.jpg")
        q = list(json.loads(subprocess.run([FACE, tmp], capture_output=True, text=True, check=True).stdout).values())
        if not q: sys.exit(f"{p['id']}: no face found")
        F[p["id"]] = q
    h, w = cv2.imread(f"film/frames/{P[0]['id']}/0000.jpg").shape[:2]; med = {i: (np.median([f["eye"][0] for f in q]) * w, np.median([f["eye"][1] for f in q]) * h) for i, q in F.items()}
    dist = np.median([f["dist"] for q in F.values() for f in q]) * w; S = E["dist"] / dist; full = max(W / w, H / h)
    need = lambda x, y: max(full, 500 / x, 500 / (w - x), 630 / y, (H - 706) / (h - y)); S = max([S] + [need(*m) for m in med.values()])
    close = dist * S > 135; base = TPL["caption"]["baseline"]; ends = Z["bottom-wide"][3]

    def put(native):
        chins, ins, hair = [], [], []
        for p in P:
            i = p["id"]; x, y = med[i]; d = np.median([f["dist"] for f in F[i]]) * w; s = full if i in native else max(need(x, y), E["dist"] / d) if close else S
            tx = float(np.clip(W / 2, W - s * (w - x), s * x)); ty = float(np.clip(E["line"], H - s * (h - y), s * y)); PLACE[i] = (s, x, y, tx, ty)
            if i in native: hair.append(ty - 2.3 * d * s)
            for f in F[i]: ins.append(E["band"][1] <= ty + (f["eye"][1] * h - y) * s <= E["band"][3]); chins.append(ty + (f["chin"] * h - y) * s * 1.03)
        return float(np.percentile(chins, 95)), 100 * np.mean(ins), min(hair, default=H)
    chin, ins, hair = put(()); low = min(1500, max(base, chin + 80)) if close else base; how = "exact template"
    if close and ends - low - 83 >= 220:
        how = "CLOSE TAKE, pictures under the captions"; Z["under"] = [163, round(low) + 83, 917, ends]
        for v in V: v["zone"] = "full" if v["zone"] == "full" else "under"
    elif close:
        how = "CLOSE TAKE, no room under the captions"; native = {p["id"] for i, p in enumerate(P) if any(v["zone"].startswith("top") and v["a"] < (CUT + [T["dur"]])[i + 1] and v["b"] > CUT[i] for v in V)}
        chin, ins, hair = put(native); low = min(1500, max(base, chin + 80))
        for v in V: v["zone"] = "top" if v["zone"].startswith("top") else "full"
        if native:
            Z["top"][3] = round(min(Z["top"][3], hair - 12))
            if Z["top"][3] - Z["top"][1] < 90: sys.exit("no room above his hair for a top picture in this take: use zone full")
    print(f"framing: {how} | head {dist * max(full, 1) / E['dist']:.1f}x the template's, eyes in the green band on {ins:.0f}% of frames, chin at y {chin:.0f}, captions at y {low:.0f}")
    if close: print(f"  tell him: phone about {max(1.5, round(dist * full / E['dist'] * 2) / 2):g}x further away next time, then the exact template fits")
    if chin + 10 > low - 55: print("WARNING the captions touch his chin")
    return round(low) - base


def when(v, default, start):
    if v is None: return default
    if isinstance(v, (int, float)): return float(v)
    ws = [(re.sub(r"\W", "", w).lower(), a) for p, q in zip(T["words"], P) for w, a, _ in script({**p, "text": q["text"]})]; q = [re.sub(r"\W", "", x).lower() for x in v.split()]
    for i in range(len(ws) - len(q) + 1):
        if ws[i][1] >= start - .01 and [x[0] for x in ws[i:i + len(q)]] == q: return round(ws[i][1] * FPS) / FPS
    sys.exit(f"visuals.json: he never says '{v}'")


def fit(im, zone):
    if zone == "full":
        if im.width / im.height > .7: sys.exit(f"a {im.width}x{im.height} picture cannot fill the screen without cutting its text: capture it upright (1080x1920, text inside x 150-930)")
        s = max(W / im.width, H / im.height); im = im.convert("RGB").resize((round(im.width * s), round(im.height * s)), Image.LANCZOS); x = (im.width - W) // 2; return np.asarray(im.crop((x, 0, x + W, H))), None, None
    x0, y0, x1, y1 = Z[zone]; s = min((x1 - x0) / im.width, (y1 - y0) / im.height); w, h = round(im.width * s), round(im.height * s)
    if s > 1.05: print(f"note: a picture is blown up {s:.1f}x in {zone}: capture it at twice the size")
    im = im.convert("RGBA").resize((w, h), Image.LANCZOS); m = Image.new("L", (w * 4, h * 4), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), TPL["corner"] * 4, fill=255)
    a = np.asarray(im).copy(); a[..., 3] = (a[..., 3].astype(int) * np.asarray(m.resize((w, h), Image.LANCZOS)) // 255).astype(np.uint8); return a, round((x0 + x1 - w) / 2), round((y0 + y1 - h) / 2)


def plan():
    V = json.load(open("visuals.json")) if os.path.exists("visuals.json") else []
    for v in V:
        v["a"] = when(v.get("from", 0.0), 0, 0); v["a"] = next((c for c in CUT if abs(c - v["a"]) < .13), v["a"]); v["b"] = when(v.get("to"), next((t for t in CUT if t > v["a"] + .3), T["dur"]), v["a"]); v.setdefault("zone", "bottom")
    return V


def load(V):
    for c in CAP["captions"]: CP[c["png"]] = np.asarray(Image.open(c["png"]).convert("RGBA"))
    for v in V:
        a, b, z, fr = v["a"], v["b"], v["zone"], []
        if re.search(r"\.(mp4|mov|webm|m4v)$", v["src"], re.I):
            vc = cv2.VideoCapture(v["src"]); f = vc.get(cv2.CAP_PROP_FPS); k = -1
            for n in range(int(round((b - a) * FPS))):
                im = None
                while k < int(n / FPS * f):
                    ok, g = vc.read()
                    if not ok: break
                    im = g; k += 1
                fr.append(fit(Image.fromarray(im[..., ::-1]), z) if im is not None else fr[-1])
        else: fr = [fit(Image.open(v["src"]), z)]
        VIS.append((round(a * FPS), round(b * FPS), fr)); print(f"visual {v['src']}: {a:.2f}-{b:.2f} s in {z}")
        if any(u is not v and u["zone"][:3] == z[:3] and u["a"] < b and u["b"] > a for u in V): print("WARNING two pictures share one place at the same time")


def over(im, a, x, y): h, w = a.shape[:2]; k = a[..., 3:].astype(np.float32) / 255; im[y:y + h, x:x + w] = (im[y:y + h, x:x + w] * (1 - k) + a[..., 2::-1] * k + .5).astype(np.uint8)


def frame(n):
    t = n / FPS; i = max(k for k, c in enumerate(CUT) if t >= c - 1e-6); p = P[i]; k = int(np.clip(n - round(p["t0"] * FPS) + p["pad"], 0, p["frames"] - 1)); im = cv2.imread(f"film/frames/{p['id']}/{k:04d}.jpg")
    a, b = CUT[i], CUT[i + 1] if i + 1 < len(CUT) else T["dur"]; u = (t - a) / (b - a); z = 1 + .03 * (u if i % 2 == 0 else 1 - u)          # a slow zoom round his eyes: the eye line never moves
    S, x, y, tx, ty = PLACE[p["id"]]; s = S * z; im = cv2.warpAffine(cv2.transform(im, M709), np.float32([[s, 0, tx - x * s], [0, s, ty - y * s]]), (W, H), flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    for f0, f1, fr in VIS:
        if not f0 <= n < f1: continue
        v = fr[min(n - f0, len(fr) - 1)]
        if v[1] is None: q = 1 + .04 * (n - f0) / (f1 - f0); im = cv2.warpAffine(v[0][..., ::-1], np.float32([[q, 0, W / 2 * (1 - q)], [0, q, H * .4 * (1 - q)]]), (W, H), flags=cv2.INTER_CUBIC)
        else: over(im, *v)
    c = next((c for c in CAP["captions"] if c["t0"] - 1e-3 <= t < c["t1"] - 1e-3), None)
    if c: over(im, CP[c["png"]], 0, CAP["y"] + CP["move"])
    return im


def share(p, c, v): PLACE.update(p); CP.update(c); VIS[:] = v; cv2.setNumThreads(1)
def raw(n): return frame(n).tobytes()


def guide(im):
    """the template drawn over a frame (red = never, green = eyes and pictures, yellow = words)"""
    o = im.copy(); x0, y0, x1, y1 = TPL["never"]["edges"]
    for a, b, c, d in ((0, 0, W, y0), (0, y1, W, H), (0, y0, x0, y1), (x1, y0, W, y1)): cv2.rectangle(o, (a, b), (c, d), (30, 20, 200), -1)
    a, b, c, d = E["band"]; cv2.rectangle(o, (a, b), (c, d), (60, 200, 60), -1); a, b, c, d = TPL["caption"]["band"]; cv2.rectangle(o, (a, b), (c, d), (90, 200, 220), 4); im = cv2.addWeighted(o, .35, im, .65, 0)
    for z in ("top", "bottom"): a, b, c, d = Z[z]; cv2.rectangle(im, (a, b), (c, d), (60, 255, 60), 6)
    return im


def lufs(f): return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", f, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("out"); ap.add_argument("--music"); ap.add_argument("--from", dest="at", type=float, default=0); a = ap.parse_args()
    os.makedirs("look", exist_ok=True); os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True); V = plan(); CP["move"] = place(V); load(V); D = T["dur"]; inp = ["-i", "cut/voice.wav"]; g = -14.3 - lufs("cut/voice.wav"); fc = f"[1:a]volume={g:.2f}dB,aformat=channel_layouts=stereo[v]"
    if a.music: inp += ["-ss", str(a.at), "-t", str(D), "-i", a.music]; subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a.at), "-t", str(D), "-i", a.music, "look/_m.wav"], check=True); fc += f";[2:a]aformat=channel_layouts=stereo,volume={-29.3 - lufs('look/_m.wav'):.2f}dB,afade=t=out:st={D - .5:.2f}:d=0.5[m];[v][m]amix=2:normalize=0:duration=first[x]"
    fc += (";[x]" if a.music else ";[v]") + "alimiter=limit=0.84:level=false,aresample=48000[a]"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *inp, "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k", "-t", f"{D:.4f}", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    with Pool(8, share, (PLACE, CP, VIS)) as pool:
        for b in pool.imap(raw, range(N), chunksize=4): ff.stdin.write(b)
    ff.stdin.close()
    if ff.wait(): sys.exit("ffmpeg failed")
    pick = [round((CUT[i] + (CUT[i + 1] if i + 1 < len(CUT) else D)) / 2 * FPS) for i in range(len(CUT))]; pick = [pick[i] for i in np.linspace(0, len(pick) - 1, min(12, len(pick))).round().astype(int)]
    ims = [cv2.resize(guide(frame(n)), (360, 640), interpolation=cv2.INTER_AREA) for n in pick]; ims += [np.zeros_like(ims[0])] * (-len(ims) % 6 if len(ims) > 6 else 0); cv2.imwrite("look/sheet.jpg", np.vstack([np.hstack(ims[i:i + 6]) for i in range(0, len(ims), 6)]))
    print(f"wrote {a.out}: {D:.1f} s, {lufs(a.out):.1f} LUFS | look at look/sheet.jpg")


if __name__ == "__main__": main()
