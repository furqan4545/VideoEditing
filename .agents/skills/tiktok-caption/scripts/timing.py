"""Word times for the TikTok caption: the finished voice + the caption script -> chunks.json for tiktok_caption.js / burn.py.

  ~/.local/share/onetake/.venv/bin/python .agents/skills/tiktok-caption/scripts/timing.py VOICE.wav SCRIPT.txt OUT.json [--prompt "names"]
  ~/.local/share/onetake/.venv/bin/python .agents/skills/tiktok-caption/scripts/timing.py - SCRIPT.txt OUT.json --words WORDS.json

SCRIPT.txt: one caption chunk per line, written the way it should read on screen. '/' breaks a chunk into its stacked
lines. {spoken|shown} shows other words than the ones said ("Comment {human|“HUMAN”} / and I'll send you / all three links.").
Blank lines are ignored.

Word times come from one Whisper medium.en pass (faster-whisper, int8, cpu) on VOICE.wav, or from --words WORDS.json
(a list of {w, t0, t1}, e.g. an earlier transcript) to skip Whisper. The heard words are mapped onto the script's spelling
letter by letter (difflib, the way reel 59's make_timing.py did it), so the caption keeps the script's words, numbers and
names even where Whisper mishears them.

OUT.json: {"chunks": [{t0, t1, text, lines: [[{s, t0}, ...], ...]}, ...], "words": [{chunk, w, t0, t1}, ...]}.
A chunk shows until the next one starts; the last one stays 0.6 s after its last word.
"""
import argparse, difflib, json, re, sys
from pathlib import Path

HOLD = 0.6
BRACE = re.compile(r"\{([^|}]*)\|([^}]*)\}")
spoken = lambda c: BRACE.sub(r"\1", c).replace("/", " ")
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())


def shown_lines(c):
    """the chunk's stacked lines, each a list of shown words (one per spoken-word slot, so times line up)"""
    out = []
    for ln in c.split("/"):
        ws = []
        for tok in re.findall(r"\{[^}]*\}\S*|\S+", ln):
            m = re.fullmatch(r"\{([^|}]*)\|([^}]*)\}(\S*)", tok)
            if not m: ws.append(tok); continue
            sp, sh, tail = m.groups()
            n = len(sp.split()); shw = (sh + tail).split()
            if n == 0: sys.exit(f"timing.py: '{tok}' in '{c}': a {{spoken|shown}} needs at least one spoken word")
            # spread the shown words over the spoken slots (first slot gets the rest)
            if len(shw) >= n: ws += [" ".join(shw[:len(shw) - n + 1])] + shw[len(shw) - n + 1:]
            else: ws += shw + [""] * (n - len(shw))
        out.append(ws)
    return out


def heard_words(a):
    """[(word, start, end)] from --words or from one Whisper pass"""
    if a.words:
        W = json.load(open(a.words)); W = W["words"] if isinstance(W, dict) else W
        return [(w["w"], float(w["t0"]), float(w["t1"])) if isinstance(w, dict) else (w[0], float(w[1]), float(w[2])) for w in W]
    from faster_whisper import WhisperModel
    m = WhisperModel("medium.en", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(str(a.voice), word_timestamps=True, language="en", initial_prompt=a.prompt or None)
    return [(w.word, w.start, w.end) for s in segs for w in s.words]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("voice", help="the finished voice track (any ffmpeg-readable audio); '-' with --words")
    ap.add_argument("script"); ap.add_argument("out")
    ap.add_argument("--prompt", default="", help="names and terms Whisper should know (initial prompt)")
    ap.add_argument("--words", help="WORDS.json: [{w, t0, t1}, ...] to use instead of Whisper")
    a = ap.parse_args()
    if not a.words and not Path(a.voice).exists(): sys.exit(f"timing.py: no voice file {a.voice}")

    chunks_txt = [ln.strip() for ln in Path(a.script).read_text(encoding="utf-8").splitlines() if ln.strip()]
    if not chunks_txt: sys.exit("timing.py: the script has no lines")
    words = heard_words(a)
    if not words: sys.exit("timing.py: no words heard")

    # the heard transcript, letter by letter, each letter with a time inside its word
    tr, tt = "", []
    for w, st, en in words:
        n = norm(w)
        for i, ch in enumerate(n): tr += ch; tt.append(st + (en - st) * i / max(1, len(n)))
    # the script's spoken words, letter by letter
    sw = [(k, wd) for k, c in enumerate(chunks_txt) for wd in spoken(c).split()]
    sc, owner = "", []
    for j, (_, wd) in enumerate(sw):
        n = norm(wd); sc += n; owner += [j] * len(n)
    sm = difflib.SequenceMatcher(None, sc, tr, autojunk=False); s2t = {}
    for x, y, size in sm.get_matching_blocks():
        for i in range(size): s2t[x + i] = y + i
    wst, wen = {}, {}
    for i, j in enumerate(owner):
        if i in s2t: wst.setdefault(j, tt[s2t[i]]); wen[j] = tt[s2t[i]]
    missed = []
    for j in range(len(sw)):
        if j not in wst:
            p = max([q for q in wst if q < j], default=None); nx = min([q for q in wst if q > j], default=None)
            wst[j] = wen.get(p, 0) if p is not None else 0; wen[j] = wst.get(nx, wst[j] + .2) if nx is not None else wst[j] + .3
            missed.append(sw[j][1])
    for j in range(1, len(sw)):          # times never run backwards
        wst[j] = max(wst[j], wst[j - 1]); wen[j] = max(wen[j], wst[j])

    W = [{"chunk": k, "w": wd, "t0": round(wst[j], 3), "t1": round(wen[j], 3)} for j, (k, wd) in enumerate(sw)]
    chunks = []
    for k, c in enumerate(chunks_txt):
        js = [j for j, x in enumerate(sw) if x[0] == k]
        if not js: sys.exit(f"timing.py: line '{c}' has no spoken words")
        lines, q = [], 0
        for ln in shown_lines(c):
            row = []
            for s in ln: row.append({"s": s, "t0": round(wst[js[q]], 3)}); q += 1
            lines.append(row)
        assert q == len(js), (c, q, len(js))
        chunks.append({"t0": wst[js[0]], "t1": wen[js[-1]], "text": c, "lines": lines})
    for k, ch in enumerate(chunks):
        ch["t1"] = chunks[k + 1]["t0"] if k + 1 < len(chunks) else ch["t1"] + HOLD
    out = {"chunks": [{"t0": round(c["t0"], 3), "t1": round(c["t1"], 3), "text": c["text"], "lines": c["lines"]} for c in chunks], "words": W}
    Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

    print("heard:", " ".join(w[0].strip() for w in words))
    for c in out["chunks"]: print(f"{c['t0']:7.2f} -> {c['t1']:7.2f}  {c['text']}")
    if missed: print(f"NOT HEARD ({len(missed)}, times filled in from the neighbours, check them):", ", ".join(missed))
    print(f"wrote {a.out}: {len(chunks)} chunks, {len(W)} words")


main()
