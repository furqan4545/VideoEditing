# the same cut, with the studio-finished take (studio_voice.sh --mic) instead of the raw one; every line keeps its v2 start time
import json, os, subprocess, re, numpy as np, soundfile as sf
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/.."); SR = 48000; SP = 1.10; LAG = 0.005
T = json.load(open("cut/timing.json")); full, _ = sf.read("cut/studio/take_mic.wav"); full = full.astype(np.float32); full = np.concatenate([full[int(LAG * SR):], np.zeros(int(LAG * SR), np.float32)])
_i = lambda t: int(round(t * SR)); th = full[_i(252.635):_i(252.715)].copy() * 1.15; f = int(.008 * SR); th[:f] *= np.linspace(0, 1, f); th[-f:] *= np.linspace(1, 0, f)
full[_i(106.55):_i(106.705)] = 0; full[_i(106.705):_i(106.705) + f] *= np.linspace(0, 1, f); full[_i(106.625):_i(106.625) + len(th)] = th
os.makedirs("cut/check_studio", exist_ok=True)
for p in T["pieces"]:
    zs = []
    for a, b in p["segs"]:
        n = int(round((b - a) / SP * 30)); d = n / 30; b = a + d * SP; y = full[_i(a):_i(b)].copy(); k = int(.010 * SR); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k)
        sf.write("cut/raw/_s.wav", y, SR); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "cut/raw/_s.wav", "-af", f"atempo={SP}", "-ar", str(SR), "-c:a", "pcm_f32le", "cut/raw/_t.wav"], check=True)
        z, _ = sf.read("cut/raw/_t.wav"); z = z.astype(np.float32); m = int(round(d * SR)); zs.append(np.pad(z, (0, max(0, m - len(z))))[:m])
    sf.write(f"cut/check_studio/{p['id']}.wav", np.concatenate(zs), SR, subtype="FLOAT")
print("ok", len(T["pieces"]))
