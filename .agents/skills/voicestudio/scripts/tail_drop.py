"""Room-tail meter: median dB drop 50-250 ms after each phrase ends (higher = drier).
Ali's memo 18.9, raw Drama 3 take 19.3, approved standard (take3_final_tight) 37.9."""
import sys, subprocess, numpy as np
def load(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16) / 32768
def tail_drop(f):
    x = load(f); hop, n = 160, 400
    e = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) + 1e-9 for i in range(0, len(x) - n, hop)])
    sm = np.convolve(20 * np.log10(e), np.ones(5) / 5, "same"); thr = sm.max() - 25
    ends, run = [], 0
    for i in range(1, len(sm)):
        run = run + 1 if sm[i - 1] > thr else 0
        if sm[i - 1] > thr and sm[i] <= thr and run >= 15: ends.append(i)
    tails = [np.median(sm[max(0, i - 20):i]) - np.mean(sm[i + 5:i + 25])
             for i in ends if i + 30 < len(sm) and not np.any(sm[i + 5:i + 30] > thr)]
    return (float(np.median(tails)), len(tails)) if tails else (None, 0)
for f in sys.argv[1:]:
    d, k = tail_drop(f)
    print(f"{f}: tail drop {d:.1f} dB over {k} phrase ends" if d is not None else f"{f}: too few clean phrase ends")
