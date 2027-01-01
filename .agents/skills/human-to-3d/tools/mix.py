#!/usr/bin/env python3
"""mix.py : voice, music and effects for a film, from sound/mix.json -> sound/mix.wav

  PY tools/mix.py            # then it prints the levels it reached
{"dur": 13.67,
 "voice": [{"file": "sound/voice_studio.wav", "from": 0.66, "to": 4.66, "at": 0, "speed": 1.1}],
 "music": {"file": "~/.../song.mp3", "from": 0.77, "under": 16, "rise": [[3.66, 0.12]], "lufs": -16, "out": 0.5},
 "fx": [{"file": "~/.../woosh_1.mp3", "at": 3.9}, {"file": "~/.../click.mp3", "at": 8.16}]}
Several voices (his own take, then his studio voice) are brought to the same loudness one by one. His rules are built in: the music stays "under" LU below the voice while he talks and only rises where "rise" says so (time, seconds it takes);
every effect gets the same very low level, 23 dB under his loudest moment; "at" is the effect's loudest moment; -14 LUFS in all, -1 dBTP."""
import json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt
SR = 48000; M = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "sound/mix.json")); N = int(M["dur"] * SR); db = lambda x: 20 * np.log10(max(x, 1e-9))
def rd(f, a=0, d=None, sp=1.0, ch=2):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-i", os.path.expanduser(f)] + (["-t", str(d)] if d else []) + (["-af", f"atempo={sp}"] if sp != 1 else []) + ["-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True); x = np.frombuffer(r.stdout, np.float32).reshape(-1, ch).astype(np.float64)
    if not len(x): sys.exit(f"cannot read {f}: {r.stderr.decode()[:200]}")
    return x
def lufs(x): sf.write("/tmp/_h3d.wav", x, SR, subtype="FLOAT"); r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", "/tmp/_h3d.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", r)[-1])
def loud80(x): w = int(.08 * SR); e = np.convolve((x ** 2).mean(1), np.ones(w) / w, "same"); return float(np.sqrt(e.max())), int(e.argmax())
def put(bus, x, at): i = int(at * SR); j = max(0, -i); i = max(0, i); k = min(len(x) - j, N - i); bus[i:i + k] += x[j:j + k] if k > 0 else 0
V, U, X = (np.zeros((N, 2)) for _ in range(3)); spans = []
for v in M.get("voice", []):
    x = rd(v["file"], v["from"], v["to"] - v["from"], v.get("speed", 1), 1).repeat(2, 1); f = int(.012 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]; x *= 10 ** ((-16 - lufs(x)[0]) / 20); put(V, x, v["at"]); spans.append((v["at"], v["at"] + len(x) / SR))
if spans: V *= 10 ** ((-16 - lufs(V[int(spans[0][0] * SR):int(spans[-1][1] * SR)])[0]) / 20)
m = M.get("music")
if m:
    x = rd(m["file"], m["from"], M["dur"] + .1)[:N]; x = np.pad(x, ((0, N - len(x)), (0, 0))); t = np.arange(N) / SR; talk = spans and lufs(x[int(spans[0][0] * SR):int(spans[-1][1] * SR)])[0]; rest = x[int((m["rise"][0][0] if m.get("rise") else 0) * SR):]; full = m.get("lufs", -16) - lufs(rest)[0]; low = (-16 - m.get("under", 16)) - talk if spans else full
    g = np.full(N, float(low if spans else full)); 
    for a, d in m.get("rise", []): k = np.clip((t - a) / d, 0, 1); g = g + (full - g) * (k * k * (3 - 2 * k))
    x = x * 10 ** (g / 20)[:, None]; o = m.get("out", .5); x *= np.clip((M["dur"] - t) / o, 0, 1)[:, None] ** 1.5; U += x
ref = loud80(V)[0] if spans else 10 ** (-12 / 20)
for c in M.get("fx", []):
    x = rd(c["file"], c.get("from", 0), c.get("len")); x = sosfiltfilt(butter(2, c.get("low", 160), "high", fs=SR, output="sos"), x, axis=0); e, i = loud80(x); x *= ref * 10 ** ((-23 + c.get("more", 0)) / 20) / e; pk = np.abs(x).max(); x *= min(1, e and (ref * 10 ** (-23 / 20) * 5.6) / pk); f = int(.01 * SR); x[-f:] *= np.linspace(1, 0, f)[:, None]; put(X, x, c["at"] - i / SR if not c.get("start") else c["at"])
mix = V + U + X
for _ in range(3):                                      # to -14 LUFS, peaks held at -1.2 dB by a soft gain ride, not by clipping
    mix *= 10 ** ((-14 - lufs(mix)[0]) / 20); w = int(.004 * SR); p = np.abs(mix).max(1); p = np.maximum.reduce([np.roll(p, k) for k in range(-w, w + 1, 8)]); g = np.minimum(1, 10 ** (-1.2 / 20) / np.maximum(p, 1e-9)); g = np.convolve(np.pad(g, w, mode="edge"), np.hanning(2 * w + 1) / np.hanning(2 * w + 1).sum(), "valid"); mix *= g[:, None]
sf.write("sound/mix.wav", mix, SR, subtype="PCM_24"); I, pk = lufs(mix); a = f"{I:.1f} LUFS, peak {pk:.1f} dB"
if spans and m: q = slice(int(spans[0][0] * SR), int(spans[-1][1] * SR)); a += f"; music {lufs(V[q])[0] - lufs(U[q])[0]:.1f} LU under his voice"
print(f"sound/mix.wav: {a}; effects {db(loud80(X)[0]) - db(ref):.0f} dB under his loudest moment")
