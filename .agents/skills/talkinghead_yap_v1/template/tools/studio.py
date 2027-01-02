# His raw mic take -> studio level, ALWAYS (rule, 30 Nov 2026): voicestudio's studio_voice.sh --camera (the AI Studio finish: AI de-reverb +
# his AI voice's chain; 9 Dec 2026, reel 59: --mic has no AI step and left the phone room in), then put back in sync.
# run: $PY tools/studio.py         audio/take.wav -> audio/take_studio.wav (mono 48 kHz, same length and timing)
import os, shutil, subprocess, sys, numpy as np, soundfile as sf
from scipy.signal import correlate, butter, sosfilt
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/..")
SCRIPT = next((p for p in (os.path.expanduser("~/.claude/skills/voicestudio/scripts/studio_voice.sh"), os.path.expanduser("~/.agents/skills/voicestudio/scripts/studio_voice.sh")) if os.path.exists(p)), None)
if not SCRIPT: sys.exit("voicestudio skill not found: run ./setup.sh in the VideoEditing repo")
src = "sdr/take.mov" if os.path.exists("sdr/take.mov") else "audio/take.wav"          # the original channels: the script takes the live one of a one-sided lav
r = subprocess.run([SCRIPT, src, "audio/_studio.wav", "--camera"], capture_output=True, text=True); print(r.stdout.strip()); r.returncode and sys.exit(r.stderr)
a, sr = sf.read("audio/take.wav"); b, s2 = sf.read("audio/_studio.wav"); assert sr == s2 == 48000; bp = butter(4, [200, 3000], "bp", fs=sr, output="sos")
e = np.convolve(sosfilt(bp, a) ** 2, np.ones(sr), "same"); spots = []
for t in np.argsort(-e[::sr])[:40]:
    if all(abs(t - q) > 6 for q in spots): spots.append(int(t))
    if len(spots) == 5: break
lags = []
for t in spots:
    i = max(0, t * sr - sr); x, y = sosfilt(bp, a[i:i + 2 * sr]), sosfilt(bp, b[i:i + 2 * sr]); m = min(len(x), len(y)); c = correlate(y[:m], x[:m], "full", method="fft"); lags.append(int(c.argmax() - (m - 1)))
lag = int(np.median(lags)); assert max(lags) - min(lags) < 48, f"the studio file drifts: {lags}"
b = np.concatenate([b[lag:], np.zeros(max(0, lag), b.dtype)]) if lag >= 0 else np.concatenate([np.zeros(-lag, b.dtype), b]); b = np.pad(b, (0, max(0, len(a) - len(b))))[:len(a)]
sf.write("audio/take_studio.wav", b, sr, subtype="PCM_24"); os.remove("audio/_studio.wav"); print(f"in sync (was {lag / sr * 1000:.1f} ms late) -> audio/take_studio.wav")
