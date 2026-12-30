# THE CUT: one entry per spoken line, his LAST complete try only (cut/takes.txt lists every try), in take seconds.
# Pauses over 0.2 s inside a try are closed by split(). Never join two tries.
import os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
RAW = [
 # ("L1", (6.25, 8.75), "Whenever I make a website, AI writes the copy."),
]
SPEED = 1.10            # his voice, pitch kept
GAP = 0.155             # between two lines, speech edge to speech edge (no pause over 0.2 s anywhere)
KEEP = 0.15             # what is left of a pause that is closed inside a try
def split(a, b, _c={}):
    if "y" not in _c:
        x, sr = sf.read(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio/take_studio.wav")); _c["y"] = sosfilt(butter(4, 90, "hp", fs=sr, output="sos"), x); _c["sr"] = sr
    y, sr = _c["y"], _c["sr"]; h = int(.01 * sr); i0 = int(a * sr); n = int((b - a) / .01)
    db = np.array([20 * np.log10(np.sqrt((y[i0 + k * h:i0 + (k + 1) * h] ** 2).mean()) + 1e-9) for k in range(n)]); quiet = db < -33
    segs, s, k = [], a, 0
    while k < n:
        if quiet[k]:
            j = k
            while j < n and quiet[j]: j += 1
            t0, t1 = a + k * .01, a + j * .01
            if t1 - t0 > 0.20 and k > 0 and j < n: segs.append((round(s, 3), round(t0 + KEEP / 2, 3))); s = t1 - KEEP / 2
            k = j
        else: k += 1
    segs.append((round(s, 3), b)); return segs
LINES = [(i, split(*ab), t) for i, ab, t in RAW]
def patch(full, sr): return full
