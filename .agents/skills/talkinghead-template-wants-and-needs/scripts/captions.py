"""The Wants & Needs captions: 1-3 lowercase words, white Proxima Nova Semibold 72 px, 7 px black outline, one fixed place under the chin.

  cd PROJECT; $PY <skill>/scripts/captions.py            cut/words.json -> captions.txt (first run only) -> captions.json + caps/*.png
  $PY <skill>/scripts/captions.py --words W.json --out DIR       any other finished video: W.json = [{"w", "t0", "t1"}, ...]

captions.txt: one caption per line, every spoken word in order. Edit it and run again: it is never overwritten, only re-timed.
{spoken|shown} shows other words than the ones said. captions.json: [{"t0", "t1", "text", "png"}], the PNGs are 1080 px wide and
sit at y = "y" (990), so any film (HTML, HyperFrames, ffmpeg) can lay them over and look the same.
"""
import argparse, difflib, json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); TPL = json.load(open(HERE + "/../template.json")); C = TPL["caption"]; FPS = 30
PROXIMA = os.path.expanduser("~/.local/share/wants-and-needs/ProximaNova-Semibold.ttf")
FONT, SIZE = (PROXIMA, C["size"]) if os.path.exists(PROXIMA) else (HERE + "/../fonts/TikTokSans-SemiBold.ttf", C["size"] * 66.5 / 72)     # fallback: same height
Y0, H, SS = 990, 140, 4
WEAK = set("a an the my your his her our their its to of and or but so if is are was were be with for in on at by from as that this it i i'm it's you we they not no".split())
NAMES = set("google claude instagram youtube tiktok reddit github apple openai anthropic cursor codex gemini figma shopify wordpress american english".split())
OPEN = set("and or but so because then if when while who which that to of for from with in on at by the a an your my this these".split())


def draw(text, path):
    f = ImageFont.truetype(FONT, SIZE * SS); w = f.getlength(text) / SS
    if w > C["max_width"]: f = ImageFont.truetype(FONT, SIZE * SS * C["max_width"] / w)
    im = Image.new("RGBA", (1080 * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); at = (C["cx"] * SS, (C["baseline"] - Y0) * SS)
    d.text(at, text, font=f, anchor="ms", fill=C["outline_color"], stroke_width=C["outline"] * SS, stroke_fill=C["outline_color"])
    d.text(at, text, font=f, anchor="ms", fill=C["color"]); im.resize((1080, H), Image.LANCZOS).save(path)
    return min(w, C["max_width"])


def clean(words):
    """lowercase, no punctuation; names, acronyms and I keep their capitals"""
    names = {re.sub(r"\W", "", w["w"]).lower() for i, w in enumerate(words) if i and w["w"][:1].isupper() and not re.search(r"[.?!]$", words[i - 1]["w"]) and not w.get("first")} | NAMES
    out = []
    for w in words:
        s = re.sub(r"^[^\w$#@]+|[^\w%]+$", "", w["w"].replace("’", "'")); k = re.sub(r"\W", "", s).lower()
        keep = re.search(r".[A-Z]", s) or k in names or re.match(r"I(\b|')", s)
        out.append(s if keep else s.lower())
    return out


def chunk(words):
    """[(first, last+1)]: at most 3 words and 17 letters, breaks where he breathes and before and / or / because / the / your"""
    s = clean(words); n = len(words); best = [(0, 0)] + [(1e9, 0)] * n
    for j in range(1, n + 1):
        for i in range(max(0, j - C["max_words"]), j):
            part = s[i:j]
            if j - i > 1 and len(" ".join(part)) > C["max_chars"]: continue
            if any(re.search(r"[.,?!;:]$", words[k]["w"]) or words[k + 1]["t0"] - words[k]["t1"] > .25 or words[k + 1].get("first") for k in range(i, j - 1)): continue
            ends = j == n or re.search(r"[.,?!;:]$", words[j - 1]["w"]) or words[j].get("first")
            alone = not i or re.search(r"[.,?!;:]$", words[i - 1]["w"]) or words[i].get("first") or words[i]["t0"] - words[i - 1]["t1"] > .25
            c = {1: (.2 if alone else .6) if ends else .75, 2: .1, 3: .15 if len(" ".join(part)) < 15 else .35}[j - i]
            if not ends and part[-1].lower() in WEAK: c += .3
            if not ends and s[j].lower() in OPEN: c -= .15
            if (words[j]["t0"] if j < n else words[j - 1]["t1"]) - words[i]["t0"] < .27: c += .6
            c += .25                                                             # every extra caption costs a little
            if best[i][0] + c < best[j][0]: best[j] = (best[i][0] + c, i)
    out = []; j = n
    while j: i = best[j][1]; out.append((i, j)); j = i
    return out[::-1], s


def script(p, say=False):
    """Whisper's words of one line, spelled and punctuated like the line in cut/lines.py"""
    ws = []
    for w, a, b in p["words"]:
        if w.startswith("-") and ws: ws[-1][0] += w; ws[-1][2] = b
        else: ws.append([w, a, b])
    n = lambda q: re.sub(r"\W", "", q).lower(); tx = p["text"].split()
    for i, j, k in difflib.SequenceMatcher(None, [n(w[0]) for w in ws], [n(x) for x in tx], autojunk=False).get_matching_blocks():
        for q in range(k): ws[i + q][0] = tx[j + q]
        if k and j + k == len(tx) and ws[i + k:]:
            if say: print(f"{p.get('id', '')}: Whisper heard {[w[0] for w in ws[i + k:]]} after the last word of the line: left out (breath or noise)")
            ws = ws[:i + k]; break
    return ws


def cuts():
    """the frame where each spoken line starts: the picture cuts and the first caption swaps on that same frame"""
    if not os.path.exists("cut/timing.json"): return []
    P = json.load(open("cut/timing.json"))["pieces"]
    return [0.0] + [round((a["s1"] + b["s0"]) / 2 * FPS) / FPS for a, b in zip(P, P[1:])]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--words"); ap.add_argument("--out", default="."); a = ap.parse_args()
    if a.words: W = json.load(open(a.words)); CUT = []
    else:
        CUT = cuts(); W = []
        text = {p["id"]: p["text"] for p in json.load(open("cut/timing.json"))["pieces"]}
        for p in json.load(open("cut/words.json")): W += [{"w": w, "t0": t0, "t1": t1, "first": not k} for k, (w, t0, t1) in enumerate(script({**p, "text": text[p["id"]]}, True))]
    os.makedirs(a.out + "/caps", exist_ok=True); txt = a.out + "/captions.txt"
    if not os.path.exists(txt):
        ch, s = chunk(W); open(txt, "w").write("\n".join(" ".join(s[i:j]) for i, j in ch) + "\n"); print(f"wrote {txt}: read it once, fix names and breaks, run again")
    json.dump(W, open(a.out + "/caps/_words.json", "w"))
    r = subprocess.run([sys.executable, HERE + "/../../tiktok-caption/scripts/timing.py", "-", txt, a.out + "/caps/_timed.json", "--words", a.out + "/caps/_words.json"], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr)
    miss = [l for l in r.stdout.splitlines() if l.startswith("NOT HEARD")]; miss and print(miss[0])
    T = json.load(open(a.out + "/caps/_timed.json"))["chunks"]; caps = []
    for c in T: caps.append({"t0": round(c["t0"] * FPS) / FPS, "text": " ".join(w["s"] for l in c["lines"] for w in l if w["s"])})
    first = [w["t0"] for w in W if w.get("first")]
    for k, t in enumerate(CUT):
        c = min(caps, key=lambda c: abs(c["t0"] - first[k]))
        if abs(c["t0"] - first[k]) < .13: c["t0"] = t
        else: print(f"WARNING a caption runs over the cut at {t:.2f} s: start a new one there")
    end = json.load(open("cut/timing.json"))["dur"] if CUT else W[-1]["t1"] + .6
    for f in os.listdir(a.out + "/caps"): f.endswith(".png") and os.remove(f"{a.out}/caps/{f}")
    for k, c in enumerate(caps):
        c["t0"] = round(c["t0"], 4); c["t1"] = round(caps[k + 1]["t0"] if k + 1 < len(caps) else end, 4); c["png"] = f"caps/{k:03d}.png"; w = draw(c["text"], f"{a.out}/{c['png']}")
        flag = " <- too long, split it" * (len(c["text"]) > C["max_chars"] and " " in c["text"]) + " <- under 0.2 s, join it" * (c["t1"] - c["t0"] < .2); print(f"{c['t0']:6.2f}-{c['t1']:6.2f}  {c['text']}{flag}")
    json.dump({"y": Y0, "captions": caps}, open(a.out + "/captions.json", "w"), indent=1, ensure_ascii=False); print(f"{len(caps)} captions | font {os.path.basename(FONT)}")


if __name__ == "__main__": main()
