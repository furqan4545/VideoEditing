"""2. His filmed lines -> AI Studio voice. The --camera finish of studio_voice.sh (AI de-reverb + chains/tight.txt), with a clarity EQ
fitted line by line in between, because a covered or clip-on mic comes out dull (approved on the Shopify reel, 27 Dec 2026).
raw take -> -22.6 LUFS -> de-reverb (takes/<n>_dry.wav, one heavy model, once per take) -> EQ -> tight.txt -> -16 LUFS -> takes/<n>_plus.wav"""
from common import *
import re, glob, shutil, tempfile, numpy as np, soundfile as sf
from scipy.signal import firwin2, fftconvolve
VC = os.path.expanduser("~/.local/share/voice-clean"); CH = open(SK / "voicestudio/scripts/chains/tight.txt").read().strip()
def lufs(p): return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])
def rd(p): x, s = sf.read(p); assert s == SR, (p, s); return x if x.ndim == 1 else x.mean(1)
B = np.array([125, 250, 500, 1000, 2000, 3150, 4000, 5000, 6300, 8000, 10000, 12500]); N = 2048; fr = np.fft.rfftfreq(N, 1 / SR)
GOAL = np.array([-8.1, -5.79, -6.08, -16.48, -24.65, -22.6, -19.52, -19.5, -21.79, -27.48, -31.75, -34.69])     # third-octave balance of the approved voice (reel 59 hook, air from his Drama 3 standard)
def ltas(x):
    P = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x, N)[::N // 2] * np.hanning(N), axis=1)) ** 2; e = 10 * np.log10(P.sum(1) + 1e-12); P = P[e > e.max() - 25].mean(0)
    return np.array([10 * np.log10(P[(fr >= b / 2 ** (1 / 3)) & (fr < b * 2 ** (1 / 3))].sum() / P.sum()) for b in B])
print("goal".ljust(18), *[f"{z:6.1f}" for z in GOAL])
for n in dict.fromkeys(f["take"] for f in reel.FACE):
    dry = f"takes/{n}_dry.wav"
    if not os.path.exists(dry):
        t = tempfile.mkdtemp(); ff("-i", f"takes/{n}.wav", "-ac", "1", "-af", f"volume={-22.6 - lufs(f'takes/{n}.wav'):.2f}dB", "-c:a", "pcm_f32le", t + "/in.wav")
        sh(VC + "/.venv/bin/audio-separator", t + "/in.wav", "-m", "dereverb_mel_band_roformer_mono_anvuew.ckpt", "--model_file_dir", VC + "/models", "--output_dir", t, "--output_format", "WAV", capture_output=True)
        ff("-i", [q for q in glob.glob(t + "/*.wav") if "(noreverb)" in q][0], "-ar", SR, "-ac", "1", dry); shutil.rmtree(t)
    d = rd(dry); out = np.zeros(len(d))
    for f in [f for f in reel.FACE if f["take"] == n]:
        a, b = max(0, f["a"] - .08), f["b"] + .08; seg = d[int(a * SR):int(b * SR)]; g = np.zeros(len(B))
        for it in range(5):
            k = np.concatenate([[0], B, [16000, SR / 2]]); h = firwin2(2049, k / (SR / 2), 10 ** (np.concatenate([[0], g, [g[-1] * .5, 0]]) / 20))
            sf.write("takes/_eq.wav", np.concatenate([np.zeros(4800), fftconvolve(seg, h, "same"), np.zeros(4800)]), SR, subtype="FLOAT")
            ff("-i", "takes/_eq.wav", "-af", CH, "-ar", SR, "-ac", "1", "takes/_ch.wav"); ff("-i", "takes/_ch.wav", "-af", f"volume={-16 - lufs('takes/_ch.wav'):.2f}dB,alimiter=limit=0.84:level=false", "takes/_o.wav")
            y = rd("takes/_o.wav")[4800:4800 + len(seg)]; v = ltas(y)
            if it in (0, 4): print(f"{f['id']} pass {it}".ljust(18), *[f"{z:6.1f}" for z in v])
            if it < 4: g = np.clip(g + np.where(B >= 2000, .8 * (GOAL - v), 0), 0, 11); g[B == 2000] = min(g[B == 2000][0], 2)
        out[int(a * SR):int(a * SR) + len(y)] = y
    sf.write(f"takes/{n}_plus.wav", out, SR, subtype="PCM_24")
for q in ("takes/_eq.wav", "takes/_ch.wav", "takes/_o.wav"): os.path.exists(q) and os.remove(q)
print("check with earshot: 'clean dry studio voice' against 'a man talking in a room with echo'. A strong room match = tell Ali.")
