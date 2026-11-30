# every try in the take, each transcribed on its own (Whisper skips repeats when it hears the whole file at once)
# run: $PY cut/takes.py            -> cut/takes.txt
import json, os, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
from faster_whisper import WhisperModel
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/..")
x, sr = sf.read("audio/take.wav"); x = x.astype("f4"); y = sosfilt(butter(4, 90, "hp", fs=sr, output="sos"), x); h = int(sr * .01); n = len(y) // h
db = 20 * np.log10(np.sqrt((y[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-7); on = db > np.percentile(db, 10) + 16; segs = []; i = 0
while i < n:
    if on[i]:
        j = k = i; gap = 0
        while k < n and gap < 45:
            if on[k]: j = k; gap = 0
            else: gap += 1
            k += 1
        if j - i >= 20 and db[i:j].max() > db.max() - 24: segs.append((i * .01, (j + 1) * .01))
        i = k
    else: i += 1
m = WhisperModel("medium.en", device="cpu", compute_type="int8"); out = open("cut/takes.txt", "w")
for a, b in segs:
    sf.write("cut/_seg.wav", x[int(max(0, a - .25) * sr):int((b + .25) * sr)], sr); s, _ = m.transcribe("cut/_seg.wav", beam_size=5, condition_on_previous_text=False); line = f"{a:7.2f}-{b:7.2f} ({b - a:4.1f}s) {''.join(q.text for q in s).strip()}"; print(line, flush=True); out.write(line + "\n")
os.path.exists("cut/_seg.wav") and os.remove("cut/_seg.wav")
