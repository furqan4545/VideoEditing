# word times of every finished line -> cut/words.json (then run cut/build.py --words)
import json, os
from faster_whisper import WhisperModel
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/..")
T = json.load(open("cut/timing.json")); m = WhisperModel("medium.en", device="cpu", compute_type="int8"); out = []
for p in T["pieces"]:
    segs, _ = m.transcribe(f"cut/check/{p['id']}.wav", word_timestamps=True, beam_size=5, condition_on_previous_text=False, initial_prompt=p["text"])
    ws = [[w.word.strip(), round(p["t0"] + w.start, 3), round(p["t0"] + w.end, 3)] for s in segs for w in s.words]
    out.append({"id": p["id"], "words": ws}); print(p["id"], " ".join(f"{w}@{a:.2f}" for w, a, b in ws), flush=True)
json.dump(out, open("cut/words.json", "w"), indent=1)
