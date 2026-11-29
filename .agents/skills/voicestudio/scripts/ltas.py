"""Long-term speech spectrum in 1/3-octave bands (voiced frames only), normalised to 1 kHz = 0 dB.
ltas.py A.wav [B.wav ...] prints a table; used by match_eq.py."""
import sys, subprocess, numpy as np
BANDS = [63, 80, 100, 125, 160, 200, 250, 315, 400, 500, 630, 800, 1000, 1250, 1600, 2000, 2500, 3150, 4000,
         5000, 6300, 8000, 10000, 12500]
def load(f, sr=48000):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-af", "pan=mono|c0=c0", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32), sr
def ltas(f):
    x, sr = load(f); n = 4096; hop = 2048
    fr = np.lib.stride_tricks.sliding_window_view(x, n)[::hop] * np.hanning(n)
    e = 10 * np.log10((fr ** 2).mean(1) + 1e-12); v = e > e.max() - 30
    P = (np.abs(np.fft.rfft(fr[v], axis=1)) ** 2).mean(0); fq = np.fft.rfftfreq(n, 1 / sr)
    out = []
    for c in BANDS:
        lo, hi = c / 2 ** (1 / 6), c * 2 ** (1 / 6); m = (fq >= lo) & (fq < hi)
        out.append(10 * np.log10(P[m].mean() + 1e-20))
    out = np.array(out); return out - out[BANDS.index(1000)]
if __name__ == "__main__":
    rows = [(f.split("/")[-1][:26], ltas(f)) for f in sys.argv[1:]]
    print("Hz     " + " ".join(f"{r[0]:>26s}" for r in rows))
    for i, b in enumerate(BANDS): print(f"{b:6d} " + " ".join(f"{r[1][i]:26.1f}" for r in rows))
