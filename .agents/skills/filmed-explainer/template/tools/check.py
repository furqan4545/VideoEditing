# 10. Checks on the finished file: still or black moments, loudness, voice pauses, and what Whisper hears against what the captions say.
#     check.py out/v1.mp4       (then look at every sheet from igcheck.py yourself)
from common import *
import re, json, difflib, numpy as np
v = sys.argv[1]; bad = []
def run(*c): return subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", *c, "-f", "null", "-"], capture_output=True, text=True).stderr
e = run("-i", v, "-vf", "freezedetect=n=0.0006:d=0.3,blackdetect=d=0.05:pix_th=0.05", "-an"); fz, bk = re.findall(r"freeze_start: ([\d.]+)", e), re.findall(r"black_start:([\d.]+)", e); print("still for 0.3 s or more:", fz or 0, "| black:", bk or 0); bad += fz + bk
e = run("-i", v, "-vn", "-af", "ebur128=peak=true"); I, P = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+)", e)[-1]); print(f"loudness {I} LUFS, true peak {P} dBTP (want -14, under -1)"); bad += [] if abs(I + 14) < .6 and P <= -.9 else ["loudness"]
for th in (-30, -35, -40, -45):
    e = run("-i", "vo/vo_final.wav", "-af", f"silencedetect=n={th}dB:d=0.2"); s = [x for x in re.findall(r"silence_duration: ([\d.]+)", e)]; print(f"voice pauses over 0.2 s at {th} dB:", len(s)); bad += s
# words: every line on its own, because Whisper skips whole sentences on a long file
T = json.loads(open("comp/timing.js").read().split("=", 1)[1].strip().rstrip(";")); norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ")).split(); n = len(T["lines"]); fs = []
for i in range(1, n):
    a, b = max(0, T["lines"][i][0] - .06), (T["lines"][i + 1][0] - .06 if i + 1 < n else T["dur"]); fs.append(f"out/_l{i}.wav"); ff("-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", v, "-vn", "-ac", "1", "-ar", "16000", "-af", "apad=pad_dur=0.5", fs[-1])
m = os.path.expanduser("~/.yapperboard/models/ggml-large-v3-turbo-q5_0.bin")
if os.path.exists(m): sh("whisper-cli", "-m", m, "-l", "en", "-np", "-nt", "-otxt", *fs, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); heard = [open(q + ".txt").read() for q in fs]; [os.remove(q + ".txt") for q in fs]
else:
    from faster_whisper import WhisperModel
    w = WhisperModel("medium.en", device="cpu", compute_type="int8"); heard = [" ".join(s.text for s in w.transcribe(q, language="en")[0]) for q in fs]
[os.remove(q) for q in fs]; print("words that differ, line by line (listen before you change anything):"); k = 0
for i in range(1, n):
    want, got = norm(" ".join(w["w"] for w in T["words"] if w["li"] == i)), norm(heard[i - 1])
    for t, a, b, c, d in difflib.SequenceMatcher(None, want, got, autojunk=False).get_opcodes():
        if t != "equal": k += 1; print(f"  line {i}: caption '{' '.join(want[a:b]) or '-'}', heard '{' '.join(got[c:d]) or '-'}'")
if not k: print("  none")
print("RESULT:", "fine" if not bad else f"look at {bad}")
