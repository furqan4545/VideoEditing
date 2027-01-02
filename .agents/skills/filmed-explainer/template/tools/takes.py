# 1. raw takes -> takes/<name>.mov (SDR 1080x1920) + takes/<name>.wav, and every try transcribed on its own -> takes/tries.txt
#    (Whisper skips repeats when it hears a whole file at once.)   takes.py /path/IMG_1.MOV /path/IMG_2.MOV ...
from common import *
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
from faster_whisper import WhisperModel
os.makedirs("takes", exist_ok=True); m = None; log = open("takes/tries.txt", "a")
for p in sys.argv[1:]:
    n = pathlib.Path(p).stem; mov, wav = f"takes/{n}.mov", f"takes/{n}.wav"
    if not os.path.exists(mov):
        tr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer", "-of", "csv=p=0", p], capture_output=True, text=True).stdout
        if "arib" in tr or "smpte2084" in tr: sh("avconvert", "-s", p, "-p", "Preset1920x1080", "-o", mov, "--replace", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)    # HLG phone take -> SDR
        else: ff("-i", p, "-c", "copy", mov)
    if not os.path.exists(wav): ff("-i", p, "-vn", "-ac", "1", "-ar", SR, wav)
    x, sr = sf.read(wav); x = x.astype("f4"); y = sosfilt(butter(4, 90, "hp", fs=sr, output="sos"), x); h = int(sr * .01); k_ = len(y) // h
    db = 20 * np.log10(np.sqrt((y[:k_ * h].reshape(k_, h) ** 2).mean(1)) + 1e-7); on = db > np.percentile(db, 10) + 16; segs = []; i = 0
    while i < k_:
        if on[i]:
            j = k = i; gap = 0
            while k < k_ and gap < 45:
                if on[k]: j = k; gap = 0
                else: gap += 1
                k += 1
            if j - i >= 20 and db[i:j].max() > db.max() - 24: segs.append((i * .01, (j + 1) * .01))
            i = k
        else: i += 1
    m = m or WhisperModel("medium.en", device="cpu", compute_type="int8")
    for a, b in segs:
        sf.write("takes/_seg.wav", x[int(max(0, a - .25) * sr):int((b + .25) * sr)], sr); s, _ = m.transcribe("takes/_seg.wav", beam_size=5, condition_on_previous_text=False)
        line = f"{n}  a={a:6.2f} b={b:6.2f}  {''.join(q.text for q in s).strip()}"; print(line, flush=True); log.write(line + "\n")
os.path.exists("takes/_seg.wav") and os.remove("takes/_seg.wav")
print("now fill FACE in reel.py with the LAST full try of each line; look at the frames before you trust a try")
