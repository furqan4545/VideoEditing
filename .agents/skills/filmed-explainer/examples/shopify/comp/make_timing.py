"""Word times for the free-tool explainer (his five filmed lines + his AI voice). python make_timing.py ../vo/vo_final.wav
LINES: one entry per script line (index = line number); each line is a list of caption chunks; '/' breaks a chunk into
its TikTok-style lines; {spoken|shown} lets a caption differ from the words said. Writes every script word with its
time (marks and captions land on the spoken word), the line spans, voEnd, soundEnd and dur (0.2 s after the last sound)."""
import difflib, json, re, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
TAIL = 0.13
LINES = [
    None,
    ["Shopify sells", "online stores,", "so why does it", "give away", "business names", "{for|y:for} {free?|y:free?}"],   # 1 his take
    ["The reason is clever,", "and you can", "copy it too."],                                   # 2 his take
    ["This is Maya.", "She bakes cookies", "at home,", "and she wants to", "sell them online."],   # 3
    ["Soon she will need", "an online store.", "But first,", "her business", "needs a {name.|y:name.}"],    # 4
    ["So she types", "business name generator", "into Google."],                                # 5
    ["She finds Shopify's", "{free|y:free} {tool,|y:tool,}", "types in", "homemade cookies,", "and gets a", "list of names."],     # 6
    ["She picks", "Sunday Oven Cookies.", "And right under", "the names,", "Shopify asks her,", "“Ready to start selling?”"],  # 7
    ["See what happened?", "Shopify helped her", "with {the|y:the} {name,|y:name,}", "so she was already there", "when she needed", "{the|g:the} {store.|g:store.}"],   # 8
    ["And the tool keeps", "bringing in", "more people", "like Maya."],                          # 9
    ["People share", "free tools,", "so other websites", "{link|y:link} {to|y:to} {it.|y:it.}", "And Google looks at", "those links", "when it decides", "who to {show|y:show} {first.|y:first.}"],   # 10
    ["One study found", "that this one tool", "got about", "{half|y:half} as many visits", "as Shopify's", "whole blog."],   # 11
    ["So how do you do this", "for {your|y:your} {business?|y:business?}", "Ask yourself,", "what does", "my customer need", "{right|y:right} {before|y:before}", "they need me?"],   # 12
    ["If you take", "wedding photos,", "your customer plans", "{a|y:a} {budget|y:budget} {first.|y:first.}", "So put a free", "wedding budget calculator", "on your website."],   # 13
    ["If you run", "a moving company,", "your customer", "packs {boxes|y:boxes} {first.|y:first.}", "So give them a free", "moving box calculator."],   # 14
    ["Just like Shopify,", "you help people", "{one|y:one} {step|y:step} {early.|y:early.}", "And when they need you,", "they're already", "on {your|y:your} {website.|y:website.}"],   # 15 his take
    ["Follow for more", "SEO tips like this."],   # 16 his take
]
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


def main():
    wav = Path(sys.argv[1])
    from faster_whisper import WhisperModel
    m = WhisperModel("medium.en", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(str(wav), word_timestamps=True, language="en",
                           initial_prompt="Shopify, Maya, business name generator, Google, homemade cookies, Sunday Oven Cookies, wedding budget calculator, moving box calculator, SEO tips.")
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
    FIX = {}
    seen = {}
    for j, (li, k, wd) in enumerate(sw):
        key = (li, norm(wd)); n = seen.get(key, 0); seen[key] = n + 1
        f = FIX.get((li, norm(wd), n))
        if f: wst[j] = f[0]; wen[j] = f[1] if f[1] else max(wen[j], f[0] + .1)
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
    T["face"] = json.load(open(HERE / "../vo/face.json"))["face"]
    (HERE / "timing.js").write_text("window.TIMING = " + json.dumps(T, ensure_ascii=False) + ";\n")
    print("transcript:", " ".join(w.word.strip() for w in words))
    for i, (a, b) in enumerate(spans): print(f"line {i}: {a:6.2f} -> {b:6.2f}  ({b - a:.2f} s)")
    print("voEnd", T["voEnd"], "soundEnd", T["soundEnd"], "dur", T["dur"])


main()
