"""6. When every word is said. LINES and PROMPT come from reel.py -> comp/timing.js: each script word with its time, the caption chunks,
the line spans, where his filmed lines sit. Marks, captions and moves all hang on these times (W(line, 'word') in film.js)."""
from common import *
import difflib, json, re
from pathlib import Path
LINES, TAIL = reel.LINES, 0.13
spoken = lambda c: re.sub(r"\{([^|}]*)\|[^}]*\}", r"\1", c).replace("/", " ")
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())


def shown_lines(c):
    """the caption's TikTok lines, each a list of shown words (one per spoken-word slot, so times line up)"""
    out = []
    for ln in c.split("/"):
        ws = []
        for tok in re.findall(r"\{[^}]*\}|\S+", ln):
            if tok.startswith("{"):
                sp, sh = re.fullmatch(r"\{([^|}]*)\|([^}]*)\}", tok).groups()
                n = len(sp.split()); shw = sh.split()
                # spread the shown words over the spoken slots (first slot gets the rest)
                if len(shw) >= n: ws += [" ".join(shw[:len(shw) - n + 1])] + shw[len(shw) - n + 1:]
                else: ws += shw + [""] * (n - len(shw))
            else: ws.append(tok)
        out.append(ws)
    return out


def sound_end(p, floor_db=-45.0):
    import numpy as np
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", "48000", "-f", "f32le", "-"],
                                     capture_output=True, check=True).stdout, np.float32)
    n = 480; r = np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1)); on = np.where(20 * np.log10(r + 1e-12) > floor_db)[0]
    return (on[-1] + 1) * n / 48000


def pauses(p, least=.07):
    """(start, end) of every real pause in the voice"""
    import numpy as np, soundfile as sf
    x, sr = sf.read(p); x = x if x.ndim == 1 else x.mean(1); n = sr // 100; r = 20 * np.log10(np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1)) + 1e-9); q = r < np.percentile(r, 80) - 26; out, i = [], 0
    while i < len(q):
        j = i
        while j < len(q) and q[j]: j += 1
        if (j - i) * .01 >= least: out.append((i * .01, j * .01))
        i = max(j, i + 1)
    m = []
    for a, b in out:                     # a click or breath under 60 ms does not end a pause
        if m and a - m[-1][1] < .06: m[-1] = (m[-1][0], b)
        else: m.append((a, b))
    return m


def main():
    wav = Path("vo/vo_final.wav")
    from faster_whisper import WhisperModel
    m = WhisperModel("medium.en", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(str(wav), word_timestamps=True, language="en",
                           initial_prompt=reel.PROMPT or None)
    words = [w for s in segs for w in s.words]
    tr, tt = "", []
    for w in words:
        n = norm(w.word)
        for i, ch in enumerate(n): tr += ch; tt.append(w.start + (w.end - w.start) * i / max(1, len(n)))
    flat = [(li, ci, c) for li, L in enumerate(LINES) if L for ci, c in enumerate(L)]
    sw = []
    for k, (li, ci, c) in enumerate(flat):
        for wd in spoken(c).split(): sw.append((li, k, wd))
    sc, owner = "", []
    for j, (_, _, wd) in enumerate(sw):
        n = norm(wd); sc += n; owner += [j] * len(n)
    sm = difflib.SequenceMatcher(None, sc, tr, autojunk=False); s2t = {}
    for a, b, size in sm.get_matching_blocks():
        for i in range(size): s2t[a + i] = b + i
    wst, wen = {}, {}
    for i, j in enumerate(owner):
        if i in s2t: wst.setdefault(j, tt[s2t[i]]); wen[j] = tt[s2t[i]]
    for j in range(len(sw)):
        if j not in wst:
            p = max([q for q in wst if q < j], default=None); nx = min([q for q in wst if q > j], default=None)
            wst[j] = wen.get(p, 0) if p is not None else 0; wen[j] = wst.get(nx, wst[j] + .2) if nx is not None else wst[j] + .3
            print("unmatched word:", sw[j])
    seen = {}
    for j, (li, k, wd) in enumerate(sw):
        key = (li, norm(wd)); n = seen.get(key, 0); seen[key] = n + 1
    P = pauses(wav)                      # Whisper can start a line half a second off: a line starts where the pause before it really ends
    for li in range(2, len(LINES)):
        j = next(k for k, x in enumerate(sw) if x[0] == li); near = [p for p in P if abs(p[1] - wst[j]) < .65]
        if not near: print(f"line {li}: no pause near {wst[j]:.2f}, check its start"); continue
        a, b = min(near, key=lambda p: abs(p[1] - wst[j]))
        if abs(b - wst[j]) > .08: print(f"line {li}: start moved {wst[j]:.2f} -> {b:.2f}")
        wst[j] = b; k = j + 1
        while k < len(sw) and wst[k] < b: wst[k] = b + .05 * (k - j); k += 1
        k = j - 1
        while k >= 0 and wst[k] >= a: wst[k] = a - .05 * (j - k); k -= 1
        wen[j - 1] = min(wen[j - 1], a) if wen[j - 1] > b else wen[j - 1]
    for j in range(1, len(sw)):          # times never run backwards
        wst[j] = max(wst[j], wst[j - 1]); wen[j] = max(wen[j], wst[j])
    W = [{"li": li, "w": wd, "t0": round(wst[j], 3), "t1": round(wen[j], 3)} for j, (li, k, wd) in enumerate(sw)]
    chunks = []
    for k, (li, ci, c) in enumerate(flat):
        js = [j for j, x in enumerate(sw) if x[1] == k]
        lines, q = [], 0
        for ln in shown_lines(c):
            row = []
            for s in ln: row.append({"s": s, "t0": round(wst[js[q]], 3)}); q += 1
            lines.append(row)
        assert q == len(js), (c, q, len(js))
        chunks.append({"li": li, "t0": wst[js[0]], "t1": wen[js[-1]], "lines": lines})
    for k, ch in enumerate(chunks):
        if k + 1 < len(chunks): ch["t1"] = chunks[k + 1]["t0"]
        else: ch["t1"] = ch["t1"] + 0.6
    spans = [[0.0, 0.0]]
    for li in range(1, len(LINES)):
        cs = [c for c in chunks if c["li"] == li]; ws_ = [w for w in W if w["li"] == li]
        spans.append([ws_[0]["t0"], ws_[-1]["t1"]])
    voEnd = max(w.end for w in words); soundEnd = sound_end(wav)
    T = {"lines": spans, "voEnd": round(voEnd, 3), "soundEnd": round(soundEnd, 3), "dur": round(soundEnd + TAIL, 3),
         "chunks": [{"li": c["li"], "t0": round(c["t0"], 3), "t1": round(c["t1"], 3), "lines": c["lines"]} for c in chunks], "words": W}
    T["title"] = getattr(reel, "TITLE", "")
    T["face"] = json.load(open("vo/face.json"))["face"]
    Path("comp/timing.js").write_text("window.TIMING = " + json.dumps(T, ensure_ascii=False) + ";\n")
    print("transcript:", " ".join(w.word.strip() for w in words))
    for i, (a, b) in enumerate(spans): print(f"line {i}: {a:6.2f} -> {b:6.2f}  ({b - a:.2f} s)")
    print("voEnd", T["voEnd"], "soundEnd", T["soundEnd"], "dur", T["dur"])


main()
