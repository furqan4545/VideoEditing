# the sound: room, city by day, rain, one car, distant thunder, and (if scene.json names a song) music that lands on the lightning
# and stops when the laptop goes dark. Recordings come from snd/ (tools/sounds.sh copies them); a missing one is left out.
import os, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/.."); C = json.load(open("scene.json")); EV = C["events"]; R = 48000
LEN = C["frames"] / 24; k = LEN / (530 / 24); DUR = round(LEN + .92, 2); N = int(R * DUR); t = np.arange(N) / R      # k: story time -> film time
def L(f, ss, d):
    if not os.path.exists(f): print("no", f, "- left out"); return np.zeros((int(R * d), 2)) + 1e-9
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-stream_loop", "-1", "-ss", str(ss), "-t", str(d), "-i", f, "-ac", "2", "-ar", str(R), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(float)
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=R, output="sos"), x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=R, output="sos"), x, axis=0)
def db(x): return 10 ** (np.asarray(x) / 20)
def env(p): return np.interp(t, [a for a, _ in p], [b for _, b in p])[:, None]
def put(x, at):
    y = np.zeros((N, 2)); i = int(at * R); x = x[max(0, -i):]; i = max(0, i); n = min(len(x), N - i); y[i:i + n] = x[:n]; return y
def lev(x, target): r = np.sqrt((x ** 2).mean()); return x * db(target) / r if r > 1e-7 else x * 0
end = DUR; off = (EV["screen_off"] + .1) * k; car0, fl = EV["car"] * k, EV["lightning"] * k
room = lev(lp(L("snd/room.wav", 20, DUR), 1200), -50) * env([(0, 1), (end - 1.1, 1), (end, 0)])
city = put(lev(lp(L("snd/city.wav", 40, 9), 2600), -40), 0) * env([(0, 1), (3.5 * k, .9), (7.5 * k, 0), (end, 0)])
rain = lev(hp(lp(L("snd/rain.wav", 2, DUR), 5200, 1), 110), -33) * db(env([(0, -80), (5 * k, -46), (6.4 * k, -16), (9.5 * k, -3), (16 * k, -2.5), (off, -1.5), (off + .5, 1), (end - .9, 0), (end - .05, -40), (end, -80)]))
car = put(lev(lp(hp(L("snd/car.wav", 0, 9.5), 70), 900), -42), car0 + 1.5 - 5.4) * env([(0, 0), (max(.01, car0 - 2.5), 0), (car0 + .5, 1), (car0 + 3, .8), (car0 + 5, 0), (end + 9, 0)])
th = put(lev(lp(L("snd/thunder.wav", 73.5, 9), 420), -37), fl + .95) * env([(0, 1), (end - 1.5, 1), (end - .1, 0), (end, 0)])
sfx = room + city + rain + car + th; sf.write("snd/sfx.wav", sfx, R, subtype="PCM_24"); M = C.get("music") or {}
if M.get("file"):
    f = os.path.expanduser(M["file"]); at = M["hit"] - fl; assert at >= 0, "the song's big moment must come later than the lightning"
    dry = put(L(f, at, off + .3), 0) * env([(0, 0), (.6, 1), (off - .03, 1), (off + .15, 0), (end, 0)]) * db(env([(0, 9), (8 * k, 6.5), (fl - 1, 1.5), (fl, 0), (end, 0)]))
    r = np.random.RandomState(1); n = int(R * 2.2); ir = lp(r.randn(n, 2) * np.exp(-np.arange(n) / R / .42)[:, None], 2600); ir /= np.sqrt((ir ** 2).sum(0))
    wet = np.stack([fftconvolve(dry[:, c] * (t > off - 1), ir[:, c])[:N] for c in (0, 1)], 1) * env([(0, 0), (off - .25, 0), (off + .1, .5), (end, .5)]) * env([(0, 1), (end - 1, 1), (end - .05, 0), (end, 0)])
    sf.write("snd/with_music.wav", (dry + wet) * db(-9) + sfx * db(7), R, subtype="PCM_24")
elif os.path.exists("snd/with_music.wav"): os.remove("snd/with_music.wav")
print("sound", DUR, "s", "with music" if M.get("file") else "no song in scene.json")
