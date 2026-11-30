# does a finished line hide a restart ("You can do this thing / You can do this with ...")? Each line is heard in 1.5 s windows, no prompt:
# read the output; the same words twice in a row = cut the first try out. (Reel 41 and reel 50 both shipped or nearly shipped one.)
import json, os, soundfile as sf
from faster_whisper import WhisperModel
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/.."); m = WhisperModel("medium.en", device="cpu", compute_type="int8")
for p in json.load(open("cut/timing.json"))["pieces"]:
    x, sr = sf.read(f"cut/check/{p['id']}.wav"); d = len(x) / sr; out = []; a = 0.0
    while a < d - .4:
        sf.write("cut/_w.wav", x[int(a * sr):int(min(d, a + 1.5) * sr)], sr); s, _ = m.transcribe("cut/_w.wav", beam_size=5, condition_on_previous_text=False); out.append("".join(q.text for q in s).strip()); a += 1.2
    print(p["id"], f"{d:.2f}", " | ".join(out), flush=True)
os.path.exists("cut/_w.wav") and os.remove("cut/_w.wav")
