# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["faster-whisper==1.2.1", "av<16", "opencv-python-headless>=4.10,<5", "numpy", "scipy", "pillow", "soundfile"]
# ///
"""Edit a talking-head video in one fixed screen template. Needs only uv and ffmpeg.

  uv run --script talk.py start TAKE PROJECT        1. the take, its cleaned voice, every try written out in tries.txt
     (fill PROJECT/lines.json: the last full try of every line)
  uv run --script talk.py cut PROJECT               2. cuts the lines tight, finds the time of every word, lists what to check
  uv run --script talk.py captions PROJECT          3. captions.txt (edit it, run again) -> the caption pictures
     (optional: PROJECT/pictures.json and PROJECT/sounds.json)
  uv run --script talk.py render PROJECT [--music NAME|FILE] [--land "WORDS"]      4. final.mp4 + check.jpg

pictures.json: [{"src": "site.png", "place": "bottom", "from": "a website", "to": "and it"}]     sounds.json: [{"sound": "click", "at": "a website"}]
  place: top, bottom, top-wide, bottom-wide, full       from / to / at: words that are said, or seconds
"""
import argparse, difflib, json, os, re, shutil, subprocess, sys, urllib.request
from multiprocessing import Pool

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import butter, sosfilt

if sys.argv[1:2] == ["render"]: import cv2        # not next to Whisper: both bring their own copy of ffmpeg

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(os.path.expanduser("~"), ".cache", "talking-head-editor")
TPL = json.load(open(os.path.join(SKILL, "template.json"), encoding="utf-8"))
SOUND = json.load(open(os.path.join(SKILL, "sound.json"), encoding="utf-8"))
W, H = TPL["frame"]
EYES, CAP, ZONES = TPL["eyes"], TPL["caption"], TPL["zones"]
FPS, SR, PAD = 30, 48000, 12        # PAD: spare frames on both sides of a line
GAP = 0.155                         # between two lines, end of speech to start of speech
KEEP = 0.15                         # what stays of a pause that is closed inside a line
CAP_Y, CAP_H = 990, 140             # the strip a caption picture covers


# ---------------------------------------------------------------- small helpers
def ff(*args):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-y", *map(str, args)], capture_output=True, text=True)
    if r.returncode: sys.exit("ffmpeg failed:\n" + r.stderr[-1500:])


def probe(path, entries, stream="v:0"):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", stream, "-show_entries", f"stream={entries}", "-of", "json", path], capture_output=True, text=True)
    return (json.loads(r.stdout or "{}").get("streams") or [{}])[0]


def lufs(path):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True)
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])


def load(path, default=None):
    if not os.path.exists(path): return default
    return json.load(open(path, encoding="utf-8"))


def save(path, data): json.dump(data, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
def highpass(hz): return butter(4, hz, "hp", fs=SR, output="sos")
def letters(s): return re.sub(r"\W", "", s).lower()


def fetch(url):
    """download once, keep in the cache"""
    path = os.path.join(CACHE, url.rsplit("/", 1)[1])
    if not os.path.exists(path):
        os.makedirs(CACHE, exist_ok=True)
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})) as r, open(path + ".part", "wb") as f: shutil.copyfileobj(r, f)
        os.replace(path + ".part", path)
    return path


def whisper(language):
    from faster_whisper import WhisperModel
    print("loading Whisper medium (1.5 GB, downloaded once) ...", flush=True)
    return WhisperModel("medium.en" if language == "en" else "medium", device="cpu", compute_type="int8")


# ---------------------------------------------------------------- 1. start
VOICE = ("highpass=f=70:poles=2,afftdn=nr=10:nf=-45:tn=1,agate=threshold=0.025:ratio=3.5:range=0.12:attack=3:release=110:knee=2,"
         "equalizer=f=120:t=q:w=0.9:g=3,equalizer=f=230:t=q:w=1.0:g=1.5,equalizer=f=450:t=q:w=1.2:g=-2.5,equalizer=f=3200:t=q:w=1.0:g=1.5,"
         "equalizer=f=11000:t=h:w=0.7:g=1.5,deesser=i=0.35:m=0.5:f=0.5,acompressor=threshold=0.1:ratio=3:attack=8:release=120:makeup=1.5:knee=3")


def to_sdr(take, out):
    """phones film in HDR, which looks grey or too bright on Instagram: turn it into normal colour"""
    if probe(take, "color_transfer").get("color_transfer") not in ("arib-std-b67", "smpte2084"): shutil.copyfile(take, out); return
    print("HDR take: converting it to normal colour ...", flush=True)
    if shutil.which("avconvert"):
        r = subprocess.run(["avconvert", "--source", take, "--output", out, "--preset", "PresetHighestQuality", "--replace"], capture_output=True, text=True)
        if r.returncode: sys.exit("avconvert failed:\n" + r.stderr)
    elif " zscale " in subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout:
        ff("-i", take, "-vf", "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p", "-c:v", "libx264", "-crf", 14,
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "copy", out)
    else: sys.exit("This take is HDR and your ffmpeg cannot convert it. Install the full ffmpeg build (gyan.dev 'full' on Windows), or turn HDR off in the camera settings.")


def start(a):
    P = a.project; os.makedirs(P + "/audio", exist_ok=True); take = P + "/take.mov"
    if not os.path.exists(take): to_sdr(a.take, take)
    raw, voice, tmp = P + "/audio/raw.wav", P + "/audio/voice.wav", P + "/audio/_tmp.wav"
    ff("-i", take, "-vn", "-ac", 1, "-ar", SR, raw)
    if a.voice: ff("-i", a.voice, "-ac", 1, "-ar", SR, tmp)
    else: ff("-i", raw, "-af", f"volume={-22.6 - lufs(raw):.2f}dB,{VOICE}", "-ac", 1, "-ar", SR, "-c:a", "pcm_f32le", tmp)
    ff("-i", tmp, "-af", f"volume={-16 - lufs(tmp):.2f}dB,alimiter=limit=0.84:level=false", "-ar", SR, voice); os.remove(tmp)

    x, _ = sf.read(raw, dtype="float32"); y = sosfilt(highpass(90), x); h = SR // 100; n = len(y) // h        # every stretch of speech, heard on its own:
    db = 20 * np.log10(np.sqrt((y[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-7); on = db > np.percentile(db, 10) + 16      # Whisper skips repeats in a whole file
    parts, i = [], 0
    while i < n:
        if not on[i]: i += 1; continue
        last = k = i; quiet = 0
        while k < n and quiet < 45: quiet = 0 if on[k] else quiet + 1; last = k if on[k] else last; k += 1
        if last - i >= 20 and db[i:last].max() > db.max() - 24: parts.append((i * .01, (last + 1) * .01))
        i = k
    m = whisper(a.language)
    with open(P + "/tries.txt", "w", encoding="utf-8") as f:
        for s, e in parts:
            sf.write(tmp, x[int(max(0, s - .25) * SR):int((e + .25) * SR)], SR)
            text = "".join(q.text for q in m.transcribe(tmp, language=a.language, beam_size=5, condition_on_previous_text=False)[0]).strip()
            print(f"{s:7.2f} - {e:7.2f}  {text}", flush=True); f.write(f"{s:7.2f} - {e:7.2f}  {text}\n")
    os.remove(tmp)
    if not os.path.exists(P + "/lines.json"): save(P + "/lines.json", {"language": a.language, "speed": 1.10, "lines": []})
    for f in ("pictures", "sounds"):
        if not os.path.exists(f"{P}/{f}.json"): save(f"{P}/{f}.json", [])
    print(f'\nready. Next: fill {P}/lines.json from tries.txt, one entry per line, the LAST full try only:\n  "lines": [{{"from": 2.40, "to": 5.20, "text": "The line, spelled the way it should read."}}]')


# ---------------------------------------------------------------- 2. cut
def split(y, a, b):
    """closes every pause over 0.2 s inside a line"""
    h = SR // 100; n = int((b - a) * 100); i0 = int(a * SR); quiet = [20 * np.log10(np.sqrt((y[i0 + k * h:i0 + (k + 1) * h] ** 2).mean()) + 1e-9) < -33 for k in range(n)]
    out, s, k = [], a, 0
    while k < n:
        if not quiet[k]: k += 1; continue
        j = k
        while j < n and quiet[j]: j += 1
        if (j - k) * .01 > .2 and k > 0 and j < n: out.append((s, a + k * .01 + KEEP / 2)); s = a + j * .01 - KEEP / 2
        k = j
    return out + [(s, b)]


def speech_edges(z):
    y = sosfilt(highpass(90), z); h = SR // 200; d = np.array([20 * np.log10(np.sqrt((y[i:i + h] ** 2).mean()) + 1e-9) for i in range(0, len(y) - h, h)]); on = np.where(d > np.percentile(d, 97) - 27)[0]
    return on[0] * .005, (on[-1] + 1) * .005


def cut(a):
    os.chdir(a.project); L = load("lines.json"); speed = L.get("speed", 1.1)
    if not L["lines"]: sys.exit("lines.json has no lines yet")
    full, _ = sf.read("audio/voice.wav", dtype="float32"); y = sosfilt(highpass(90), full); os.makedirs("audio/lines", exist_ok=True); m = whisper(L.get("language", "en")); lang = L.get("language", "en")
    q = probe("take.mov", "color_space,height"); matrix = {"smpte170m": "bt601", "bt470bg": "bt601", "bt2020nc": "bt2020"}.get(q.get("color_space"), "bt709"); pieces, prev = [], None
    for i, ln in enumerate(L["lines"]):
        pid = f"L{i + 1:02d}"; wav = f"audio/lines/{pid}.wav"; frames = f"frames/{pid}"; zs, spans = [], []
        for s, e in split(y, ln["from"], ln["to"]):
            n = max(1, round((e - s) / speed * FPS)); x = full[round(s * SR):round((s + n / FPS * speed) * SR)].copy(); f = SR // 100; x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
            sf.write("audio/_a.wav", x, SR, subtype="FLOAT"); ff("-i", "audio/_a.wav", "-af", f"atempo={speed}", "-ar", SR, "-c:a", "pcm_f32le", "audio/_b.wav"); z, _ = sf.read("audio/_b.wav", dtype="float32")
            k = round(n / FPS * SR); zs.append(np.pad(z, (0, max(0, k - len(z))))[:k]); spans.append((s, n))
        z = np.concatenate(zs); s0, s1 = speech_edges(z); t0 = .05 - s0 if prev is None else prev + GAP - s0; prev = t0 + s1; sf.write(wav, z, SR, subtype="FLOAT")
        key = json.dumps([spans, speed])
        if not os.path.exists(frames + "/key") or open(frames + "/key").read() != key:
            shutil.rmtree(frames, ignore_errors=True); os.makedirs(frames); k = 0
            for j, (s, n) in enumerate(spans):
                before, after = PAD if j == 0 else 0, PAD if j == len(spans) - 1 else 0; count = n + before + after
                ff("-ss", f"{max(0, s - before / FPS * speed):.6f}", "-t", f"{count / FPS * speed + .3:.6f}", "-i", "take.mov", "-vf", f"setpts=(PTS-STARTPTS)/{speed},fps={FPS},scale=in_color_matrix={matrix}:out_color_matrix=bt601:out_range=pc",
                   "-frames:v", count, "-q:v", 1, "-qmin", 1, "-start_number", k, f"{frames}/%04d.jpg"); k = len(os.listdir(frames))
            open(frames + "/key", "w").write(key)
        words = [[w.word.strip(), round(t0 + w.start, 3), round(t0 + w.end, 3)] for g in m.transcribe(wav, language=lang, word_timestamps=True, beam_size=5, condition_on_previous_text=False, initial_prompt=ln["text"])[0] for w in g.words]
        heard = []; t = 0.0                                                          # 1.5 s at a time, without the text: a hidden false start shows up here
        while t < len(z) / SR - .4:
            sf.write("audio/_a.wav", z[int(t * SR):int((t + 1.5) * SR)], SR); heard.append("".join(g.text for g in m.transcribe("audio/_a.wav", language=lang, beam_size=5, condition_on_previous_text=False)[0]).strip()); t += 1.2
        pieces.append({"id": pid, "t0": round(t0, 4), "s0": round(t0 + s0, 4), "s1": round(t0 + s1, 4), "frames": len(os.listdir(frames)) - 1, "text": ln["text"], "words": words})
        print(f"{pid} {t0 + s0:6.2f} - {t0 + s1:6.2f}  {ln['text']}\n      heard: {' | '.join(heard)}", flush=True)
    dur = round((prev + .17) * FPS) / FPS; v = np.zeros(int((dur + .5) * SR), np.float32)
    for p in pieces: z, _ = sf.read(f"audio/lines/{p['id']}.wav", dtype="float32"); i = round(p["t0"] * SR); j = max(0, i); z = z[j - i:][:len(v) - j]; v[j:j + len(z)] += z
    sf.write("audio/cut.wav", v[:int(dur * SR)], SR); save("cut.json", {"dur": dur, "pieces": pieces}); [os.path.exists(f) and os.remove(f) for f in ("audio/_a.wav", "audio/_b.wav")]
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", "audio/cut.wav", "-af", "silencedetect=noise=-38dB:d=0.2", "-f", "null", "-"], capture_output=True, text=True).stderr
    pauses = re.findall(r"silence_start: ([\d.]+)", r) or "none"; print(f"\n{dur:.1f} s | pauses over 0.2 s: {pauses}\nCheck the 'heard' rows: the same words twice in a row = a false start, move that line's 'from' past it.")


# ---------------------------------------------------------------- 3. captions
PROXIMA = SKILL + "/fonts/ProximaNova-Semibold.ttf"        # a paid font: if you own it, put it there. TikTok Sans is the free one.
FONT, SIZE = (PROXIMA, CAP["size"]) if os.path.exists(PROXIMA) else (SKILL + "/fonts/TikTokSans-SemiBold.ttf", CAP["size"] * 66.5 / 72)
WEAK = set("a an the my your his her our their its to of and or but so if is are was were be with for in on at by from as that this it i i'm it's you we they not no".split())
OPEN = set("and or but so because then if when while who which that to of for from with in on at by the a an your my this these".split())
NAMES = set("google claude chatgpt instagram youtube tiktok reddit github apple openai anthropic cursor gemini figma shopify wordpress american english".split())


def line_words(p):
    """the words that were heard in one line, spelled like the line in lines.json"""
    ws = []
    for w, s, e in p["words"]:
        if w.startswith("-") and ws: ws[-1][0] += w; ws[-1][2] = e
        else: ws.append([w, s, e])
    text = p["text"].split(); blocks = difflib.SequenceMatcher(None, [letters(w[0]) for w in ws], [letters(x) for x in text], autojunk=False).get_matching_blocks()
    for i, j, k in blocks:
        for q in range(k): ws[i + q][0] = text[j + q]
    end = next((i + k for i, j, k in blocks if k and j + k == len(text)), len(ws)); return ws[:end]       # after the last word Whisper only hears breath


def picture_cuts(C):
    """the frame where each line starts: the picture cuts and the first caption changes on that same frame"""
    P = C["pieces"]; return [0.0] + [round((a["s1"] + b["s0"]) / 2 * FPS) / FPS for a, b in zip(P, P[1:])]


def shown(words):
    """lowercase, no punctuation. Names, acronyms and I keep their capitals"""
    names = {letters(w["w"]) for i, w in enumerate(words) if i and not w["first"] and w["w"][:1].isupper() and not re.search(r"[.?!]$", words[i - 1]["w"])} | NAMES; out = []
    for w in words: s = re.sub(r"^[^\w$#@]+|[^\w%]+$", "", w["w"].replace("’", "'")); out.append(s if re.search(r".[A-Z]", s) or letters(s) in names or re.match(r"I(\b|')", s) else s.lower())
    return out


def chunks(words):
    """groups of 1 to 3 words, 17 letters at most, broken where the speaker breathes and before and / or / because / the / your"""
    s = shown(words); n = len(words); best = [(0, 0)] + [(1e9, 0)] * n; stop = lambda k: bool(re.search(r"[.,?!;:]$", words[k]["w"])); breath = lambda k: words[k + 1]["t0"] - words[k]["t1"] > .25
    for j in range(1, n + 1):
        for i in range(max(0, j - CAP["max_words"]), j):
            part = s[i:j]
            if j - i > 1 and len(" ".join(part)) > CAP["max_chars"]: continue
            if any(stop(k) or breath(k) or words[k + 1]["first"] for k in range(i, j - 1)): continue
            ends = j == n or stop(j - 1) or words[j]["first"]; alone = not i or stop(i - 1) or words[i]["first"] or breath(i - 1)
            c = .25 + {1: (.2 if alone else .6) if ends else .75, 2: .1, 3: .15 if len(" ".join(part)) < 15 else .35}[j - i]
            if not ends and part[-1].lower() in WEAK: c += .3
            if not ends and s[j].lower() in OPEN: c -= .15
            if (words[j]["t0"] if j < n else words[j - 1]["t1"]) - words[i]["t0"] < .27: c += .6
            if best[i][0] + c < best[j][0]: best[j] = (best[i][0] + c, i)
    out = []; j = n
    while j: i = best[j][1]; out.append(" ".join(s[i:j])); j = i
    return out[::-1]


def time_captions(lines, words):
    """when each caption starts: its letters are matched to the letters that were heard, so edited spelling keeps its time"""
    heard, when = "", []
    for w in words: k = letters(w["w"]); heard += k; when += [w["t0"] + (w["t1"] - w["t0"]) * i / max(1, len(k)) for i in range(len(k))]
    text, owner = "", []
    for i, l in enumerate(lines): k = letters(re.sub(r"\{([^|}]*)\|[^}]*\}", r"\1", l)); text += k; owner += [i] * len(k)
    t = [None] * len(lines)
    for x, y, size in difflib.SequenceMatcher(None, text, heard, autojunk=False).get_matching_blocks():
        for q in range(size):
            if t[owner[x + q]] is None: t[owner[x + q]] = when[y + q]
    if None in t: sys.exit(f"captions.txt: these words are not in the video: {[l for l, q in zip(lines, t) if q is None]}")
    return t


def draw(text, path):
    k = 4; f = ImageFont.truetype(FONT, SIZE * k); w = f.getlength(text) / k; f = ImageFont.truetype(FONT, SIZE * k * CAP["max_width"] / w) if w > CAP["max_width"] else f
    im = Image.new("RGBA", (W * k, CAP_H * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); at = (CAP["cx"] * k, (CAP["baseline"] - CAP_Y) * k)
    d.text(at, text, font=f, anchor="ms", fill=CAP["outline_color"], stroke_width=CAP["outline"] * k, stroke_fill=CAP["outline_color"]); d.text(at, text, font=f, anchor="ms", fill=CAP["color"]); im.resize((W, CAP_H), Image.LANCZOS).save(path)


def captions(a):
    os.chdir(a.project); C = load("cut.json"); words = [{"w": w, "t0": s, "t1": e, "first": not k} for p in C["pieces"] for k, (w, s, e) in enumerate(line_words(p))]
    if not os.path.exists("captions.txt"): open("captions.txt", "w", encoding="utf-8").write("\n".join(chunks(words)) + "\n"); print("wrote captions.txt: read it, fix names and breaks, run this again")
    lines = [l.strip() for l in open("captions.txt", encoding="utf-8") if l.strip()]; t = [round(x * FPS) / FPS for x in time_captions(lines, words)]; first = [w["t0"] for w in words if w["first"]]
    for c, f in zip(picture_cuts(C), first):
        k = min(range(len(t)), key=lambda i: abs(t[i] - f))
        if abs(t[k] - f) < .13: t[k] = c
        else: print(f"WARNING a caption runs over the cut at {c:.2f} s: start a new line there in captions.txt")
    shutil.rmtree("captions", ignore_errors=True); os.makedirs("captions"); out = []
    for k, l in enumerate(lines):
        text = re.sub(r"\{[^|}]*\|([^}]*)\}", r"\1", l); end = t[k + 1] if k + 1 < len(t) else C["dur"]; draw(text, f"captions/{k:03d}.png"); out.append({"t0": round(t[k], 4), "t1": round(end, 4), "text": text, "png": f"captions/{k:03d}.png"})
        print(f"{t[k]:6.2f} - {end:6.2f}  {text}" + "   <- too long, split it" * (len(text) > CAP["max_chars"] and " " in text) + "   <- under 0.2 s, join it" * (end - t[k] < .2))
    save("captions.json", out); print(f"{len(out)} captions, font {os.path.basename(FONT)}")


# ---------------------------------------------------------------- 4. render
class Film: pass
F = Film()


def when(v, C, start=0.0):
    """seconds, or the moment these words are said"""
    if isinstance(v, (int, float)): return float(v)
    ws = [(letters(w), s) for p in C["pieces"] for w, s, _ in line_words(p)]; q = [letters(x) for x in v.split()]
    for i in range(len(ws) - len(q) + 1):
        if ws[i][1] >= start - .01 and [x[0] for x in ws[i:i + len(q)]] == q: return round(ws[i][1] * FPS) / FPS
    sys.exit(f"these words are not said: '{v}'")


def faces(C):
    """{line: [(eye x, eye y, distance between the eyes, chin y), ...]} in take pixels"""
    det = cv2.FaceDetectorYN.create(SKILL + "/assets/face_detection_yunet_2023mar.onnx", "", (320, 320), .6); out = {}
    for p in C["pieces"]:
        q = []
        for k in range(PAD, p["frames"] - PAD, 5):
            im = cv2.imread(f"frames/{p['id']}/{k:04d}.jpg"); s = 640 / max(im.shape[:2]); im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); det.setInputSize((im.shape[1], im.shape[0])); r = det.detect(im)[1]
            if r is not None: r = max(r, key=lambda f: f[2]) / s; ex, ey, mouth = (r[4] + r[6]) / 2, (r[5] + r[7]) / 2, (r[11] + r[13]) / 2; q.append((ex, ey, abs(r[4] - r[6]) * .96, ey + 1.65 * (mouth - ey)))
        if not q: sys.exit(f"{p['id']}: no face found in this line")
        out[p["id"]] = np.array(q)
    return out


def framing(C, pics):
    """Eyes on the line and the head at the template's size. A take filmed too close keeps the eye line; its captions move down under the chin."""
    A = faces(C); h, w = cv2.imread(f"frames/{C['pieces'][0]['id']}/0000.jpg").shape[:2]; med = {i: np.median(q, 0) for i, q in A.items()}; dist = np.median(np.concatenate([q[:, 2] for q in A.values()])); fill = max(W / w, H / h)
    need = lambda x, y: max(fill, 500 / x, 500 / (w - x), 630 / y, (H - 706) / (h - y)); S = max([EYES["dist"] / dist] + [need(m[0], m[1]) for m in med.values()]); close = dist * S > 135; base = CAP["baseline"]; end = ZONES["bottom-wide"][3]

    def put(whole):
        chins, inside, hair = [], [], []
        for i, q in A.items():
            x, y, d, _ = med[i]; s = fill if i in whole else max(need(x, y), EYES["dist"] / d) if close else S; tx = float(np.clip(W / 2, W - s * (w - x), s * x)); ty = float(np.clip(EYES["line"], H - s * (h - y), s * y)); F.place[i] = (s, x, y, tx, ty)
            if i in whole: hair.append(ty - 2.3 * d * s)
            inside += list((ty + (q[:, 1] - y) * s >= EYES["band"][1]) & (ty + (q[:, 1] - y) * s <= EYES["band"][3])); chins += list(ty + (q[:, 3] - y) * s * 1.03)
        return np.percentile(chins, 95), 100 * np.mean(inside), min(hair, default=H)
    chin, ins, hair = put(()); low = min(1500, max(base, chin + 80)) if close else base; how = "the exact template"; cuts = F.cuts + [C["dur"]]
    if close and end - low - 83 >= 220:
        how = "take filmed close: pictures go under the captions"; F.zones["under"] = [163, round(low) + 83, 917, end]
        for v in pics: v["place"] = "full" if v["place"] == "full" else "under"
    elif close:
        how = "take filmed very close: pictures fill the screen, only 'top' ones sit above the head"; whole = {p["id"] for i, p in enumerate(C["pieces"]) if any(v["place"].startswith("top") and v["a"] < cuts[i + 1] and v["b"] > cuts[i] for v in pics)}; chin, ins, hair = put(whole); low = min(1500, max(base, chin + 80))
        for v in pics: v["place"] = "top" if v["place"].startswith("top") else "full"
        if whole:
            F.zones["top"][3] = round(min(F.zones["top"][3], hair - 12))
            if F.zones["top"][3] - F.zones["top"][1] < 90: sys.exit("no room above the hair for a 'top' picture in this take: use place 'full'")
    print(f"framing: {how}. Eyes in the green band on {ins:.0f}% of frames, captions at y {low:.0f}")
    if close: print(f"  next time put the phone about {max(1.5, round(dist * fill / EYES['dist'] * 2) / 2):g}x further away: then the exact template fits")
    F.shift = round(low) - base


def fit(im, place):
    if place == "full":
        if im.width / im.height > .7: sys.exit(f"a {im.width}x{im.height} picture cannot fill the screen without losing its sides: capture it upright (1080x1920)")
        s = max(W / im.width, H / im.height); im = im.convert("RGB").resize((round(im.width * s), round(im.height * s)), Image.LANCZOS); x = (im.width - W) // 2; return np.asarray(im.crop((x, 0, x + W, H))), None, None
    x0, y0, x1, y1 = F.zones[place]; s = min((x1 - x0) / im.width, (y1 - y0) / im.height); w, h = round(im.width * s), round(im.height * s)
    if s > 1.05: print(f"note: a picture is blown up {s:.1f}x: capture it at twice the size")
    m = Image.new("L", (w * 4, h * 4), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), TPL["corner"] * 4, fill=255); a = np.array(im.convert("RGBA").resize((w, h), Image.LANCZOS)); a[..., 3] = (a[..., 3].astype(int) * np.asarray(m.resize((w, h), Image.LANCZOS)) // 255).astype(np.uint8)
    return a, round((x0 + x1 - w) / 2), round((y0 + y1 - h) / 2)


def load_pictures(pics):
    for v in pics:
        shots = []
        if re.search(r"\.(mp4|mov|webm|m4v)$", v["src"], re.I):
            vc = cv2.VideoCapture(v["src"]); rate = vc.get(cv2.CAP_PROP_FPS); k = -1
            for n in range(round((v["b"] - v["a"]) * FPS)):
                im = None
                while k < int(n / FPS * rate):
                    ok, g = vc.read()
                    if not ok: break
                    im = g; k += 1
                shots.append(fit(Image.fromarray(im[..., ::-1]), v["place"]) if im is not None else shots[-1])
        else: shots = [fit(Image.open(v["src"]), v["place"])]
        F.pics.append((round(v["a"] * FPS), round(v["b"] * FPS), shots)); print(f"picture {v['src']}: {v['a']:.2f} - {v['b']:.2f} s, {v['place']}")


def over(im, a, x, y): h, w = a.shape[:2]; k = a[..., 3:].astype(np.float32) / 255; im[y:y + h, x:x + w] = (im[y:y + h, x:x + w] * (1 - k) + a[..., 2::-1] * k + .5).astype(np.uint8)


def frame(n):
    t = n / FPS; i = max(k for k, c in enumerate(F.cuts) if t >= c - 1e-6); p = F.cut["pieces"][i]; k = int(np.clip(n - round(p["t0"] * FPS) + PAD, 0, p["frames"] - 1)); im = cv2.imread(f"frames/{p['id']}/{k:04d}.jpg")
    a, b = F.cuts[i], (F.cuts + [F.cut["dur"]])[i + 1]; u = (t - a) / (b - a); s, x, y, tx, ty = F.place[p["id"]]; s *= 1 + .03 * (u if i % 2 == 0 else 1 - u)        # a slow zoom round the eyes, so the eye line never moves
    im = cv2.warpAffine(im, np.float32([[s, 0, tx - x * s], [0, s, ty - y * s]]), (W, H), flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    for f0, f1, shots in F.pics:
        if not f0 <= n < f1: continue
        g, gx, gy = shots[min(n - f0, len(shots) - 1)]
        if gx is None: im = g[..., ::-1].copy()
        else: over(im, g, gx, gy)
    c = next((c for c in F.caps if c["t0"] - 1e-3 <= t < c["t1"] - 1e-3), None)
    if c: over(im, F.png[c["png"]], 0, CAP_Y + F.shift)
    return im


def worker(state): F.__dict__.update(state); cv2.setNumThreads(1)
def raw_frame(n): return frame(n).tobytes()


def guide(im):
    """the template drawn over a frame: red = keep empty, green = eyes and pictures, yellow = words"""
    o = im.copy(); x0, y0, x1, y1 = TPL["never"]["edges"]
    for a, b, c, d in ((0, 0, W, y0), (0, y1, W, H), (0, y0, x0, y1), (x1, y0, W, y1)): cv2.rectangle(o, (a, b), (c, d), (30, 20, 200), -1)
    a, b, c, d = EYES["band"]; cv2.rectangle(o, (a, b), (c, d), (60, 200, 60), -1); a, b, c, d = CAP["band"]; cv2.rectangle(o, (a, b), (c, d), (90, 200, 220), 4); im = cv2.addWeighted(o, .35, im, .65, 0)
    for z in ("top", "bottom"): a, b, c, d = TPL["zones"][z]; cv2.rectangle(im, (a, b), (c, d), (60, 255, 60), 6)
    return im


def loudest(x):
    """dB of the loudest 80 ms, without rumble"""
    y = sosfilt(highpass(120), np.pad(x, 4000)); h = int(.08 * SR); c = np.cumsum(np.concatenate([[0], y ** 2])); return 10 * np.log10(((c[h:] - c[:-h]) / h).max() + 1e-12)


def decode(path, start=0.0, dur=None):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{start:.4f}", "-i", path, *(["-t", f"{dur:.4f}"] if dur else []), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True); return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()


def mix(C, a):
    """voice at -14 LUFS, music one steady level 15 LU under it, every sound at one very low level (23 dB under the voice's loudest moment)"""
    n = int(C["dur"] * SR)        # the voice is one channel: on two speakers it is 3 dB louder, so -17.3 here is -14.3 in the video
    v, _ = sf.read("audio/cut.wav", dtype="float32"); v = np.pad(v, (0, max(0, n - len(v))))[:n] * 10 ** ((-17.3 - lufs("audio/cut.wav")) / 20); out = np.stack([v, v], 1); used = []
    if a.music:
        song = SOUND["music"].get(a.music); path = fetch(song["url"]) if song else a.music; drop = a.drop if a.drop is not None else song["drop"] if song else None
        if not song and not os.path.exists(path): sys.exit(f"no song called '{a.music}': use a file, or one of {', '.join(SOUND['music'])}")
        at = a.start if a.start is not None else 0.0 if drop is None else drop - (when(a.land, C) if a.land else 4.5); lead = max(0, round(-at * SR)); m = decode(path, max(0, at), C["dur"]); m = np.concatenate([np.zeros((lead, 2), np.float32), m])[:n]
        sf.write("audio/_m.wav", m, SR); m *= 10 ** ((-29.3 - lufs("audio/_m.wav")) / 20); os.remove("audio/_m.wav"); k = min(len(m), SR // 2); m[-k:] *= np.linspace(1, 0, k)[:, None]; out[:len(m)] += m
        used.append(f"Music: \"{song['title']}\" by {song['artist']} ({song['license']})" if song else f"Music: {os.path.basename(path)}"); print(f"music from {max(0, at):.2f} s of the song" + (f", it kicks in at {drop - at:.2f} s of the video" if drop is not None else ""))
    level = loudest(v) - 23
    for q in load("sounds.json", []):
        s = SOUND["sounds"].get(q["sound"]) or sys.exit(f"no sound called '{q['sound']}': use one of {', '.join(SOUND['sounds'])}"); x = decode(fetch(s["url"])).mean(1); x = sosfilt(highpass(160), x).astype(np.float32); d = int(s["dur"] * SR)
        p = int(np.abs(x).argmax()) if s["at"] == "peak" else 0; i0 = max(0, p - d // 2) if s["at"] == "peak" else int(np.argmax(np.abs(x) > np.abs(x).max() * .1)); x = x[i0:i0 + d].copy(); f = min(len(x) // 4, SR // 100); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); x *= 10 ** ((level - loudest(x)) / 20)
        t = when(q["at"], C); i = max(0, round(t * SR) - (p - i0 if s["at"] == "peak" else 0)); x = x[:n - i]; out[i:i + len(x)] += x[:, None]; print(f"sound {q['sound']} at {t:.2f} s"); used.append(f"Sound: \"{s['title']}\" by {s['artist']} ({s['license']}, {s['page']})")
    sf.write("audio/mix.wav", out, SR, subtype="FLOAT"); open("credits.txt", "w", encoding="utf-8").write("\n".join(dict.fromkeys(used)) + "\n")


def render(a):
    os.chdir(a.project); C = F.cut = load("cut.json"); F.caps = load("captions.json"); F.cuts = picture_cuts(C); F.place, F.pics, F.shift, F.zones = {}, [], 0, json.loads(json.dumps(ZONES)); pics = load("pictures.json", [])
    for v in pics:
        v["a"] = when(v.get("from", 0.0), C); v["a"] = next((c for c in F.cuts if abs(c - v["a"]) < .13), v["a"]); v["b"] = when(v["to"], C, v["a"]) if "to" in v else next((c for c in F.cuts if c > v["a"] + .3), C["dur"]); v["b"] = next((c for c in F.cuts if abs(c - v["b"]) < .13), v["b"]); v.setdefault("place", "bottom")
    framing(C, pics); load_pictures(pics); F.png = {c["png"]: np.asarray(Image.open(c["png"]).convert("RGBA")) for c in F.caps}; mix(C, a); N = round(C["dur"] * FPS)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "audio/mix.wav", "-map", "0:v", "-map", "1:a", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-af", "alimiter=limit=0.84:level=false,aresample=48000",
        "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k", "-t", f"{C['dur']:.4f}", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    with Pool(min(8, os.cpu_count() or 4), worker, (F.__dict__,)) as pool:
        for b in pool.imap(raw_frame, range(N), chunksize=4): enc.stdin.write(b)
    enc.stdin.close()
    if enc.wait(): sys.exit("ffmpeg failed")
    ends = F.cuts + [C["dur"]]; pick = [min(N - 1, round((x + y) / 2 * FPS)) for x, y in zip(ends, ends[1:])]; pick = [pick[i] for i in np.linspace(0, len(pick) - 1, min(12, len(pick))).round().astype(int)]; ims = [cv2.resize(guide(frame(n)), (360, 640), interpolation=cv2.INTER_AREA) for n in pick]
    ims += [np.zeros_like(ims[0])] * (-len(ims) % 6 if len(ims) > 6 else 0); cv2.imwrite("check.jpg", np.vstack([np.hstack(ims[i:i + 6]) for i in range(0, len(ims), 6)])); print(f"\nwrote {a.out}: {C['dur']:.1f} s, {lufs(a.out):.1f} LUFS. Look at check.jpg. Credits for the description: credits.txt")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest="step", required=True)
    s = sub.add_parser("start"); s.add_argument("take"); s.add_argument("project"); s.add_argument("--voice", help="a voice track you already cleaned, same length as the take"); s.add_argument("--language", default="en"); s.set_defaults(run=start)
    s = sub.add_parser("cut"); s.add_argument("project"); s.set_defaults(run=cut)
    s = sub.add_parser("captions"); s.add_argument("project"); s.set_defaults(run=captions)
    s = sub.add_parser("render"); s.add_argument("project"); s.add_argument("--out", default="final.mp4"); s.add_argument("--music", help=f"a file, or one of: {', '.join(SOUND['music'])}"); s.add_argument("--land", help="words: the song kicks in when they are said")
    s.add_argument("--drop", type=float, help="your own song: the second where it kicks in"); s.add_argument("--start", type=float, help="start the song at this second instead"); s.set_defaults(run=render)
    a = ap.parse_args()
    for t in ("ffmpeg", "ffprobe"):
        if not shutil.which(t): sys.exit("ffmpeg is missing. Mac: brew install ffmpeg   Windows: winget install Gyan.FFmpeg   Linux: sudo apt install ffmpeg")
    a.run(a)


if __name__ == "__main__": main()
