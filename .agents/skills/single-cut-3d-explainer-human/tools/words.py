"""words.py OUT.js VOICE.wav@START:TEXT.txt [VOICE2.wav@START:TEXT2.txt ...]
Word times for the captions and for the doors. START = second of the film where that voice begins.
TEXT: what is said; one caption per line, an empty line between two sentences of the script (they count as line 1, 2, 3 ... for Z.say). {spoken|shown} shows other words than the spoken ones.
Example:  python tools/words.py film/timing.js sound/hook.wav@0:sound/hook.txt sound/ai.wav@3.458:sound/script.txt      (use the voices as they are in the film: already sped up)"""
import json, os, subprocess, sys, tempfile
T = os.path.expanduser("~/.agents/skills/tiktok-caption/scripts/timing.py"); out = sys.argv[1]; words, said, lines, L, C = [], [], {}, 0, 0
for a in sys.argv[2:]:
    wav, rest = a.split("@", 1); at, txt = rest.split(":", 1); at = float(at); rows = open(txt, encoding="utf-8").read().split("\n"); owner, new = [], True
    for r in rows:
        if r.strip(): L += new; owner.append(L); new = False
        else: new = True
    with tempfile.TemporaryDirectory() as d: f = d + "/w.json"; subprocess.run([sys.executable, T, wav, txt, f], check=True); q = json.load(open(f))["words"]
    for w in q: k = owner[w["chunk"]]; t0, t1 = round(w["t0"] + at, 3), round(w["t1"] + at, 3); words.append([w["w"], t0, max(t1, t0 + .08), f"c{C + w['chunk']}"]); said.append([w["w"], t0, t1, f"L{k}"]); x = lines.setdefault(f"L{k}", [t0, t1]); x[1] = t1
    C += len(owner)
open(out, "w").write("window.TIMING=" + json.dumps(dict(dur=0, lines=lines, words=words)) + ";\nwindow.SAID=" + json.dumps(said) + ";\n"); [print(k, " ".join(f"{w[0]}[{w[1]:.2f}]" for w in said if w[3] == k)) for k in lines]
