"""Short words for writing carousel.json in the visual look. Keep it in the topic's folder as write.py:

  import sys, pathlib; H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[3] / ".agents/skills/daily-carousels/kit"))
  from slides import T, big, small, screen, save
  save(H, {"title": ..., "idea": ..., "proof": ..., "facts": [...]}, [ {"type": "cover", ...}, screen("Step 1", "See what buyers type", ...) ])

Then: python write.py && python <skill>/scripts/screens.py <folder>. What every field does: the first lines of scripts/screens.py.
Slot 4 uses wall and loop with scripts/motion.py, slot 5 uses kit/pack.py with scripts/pack.py."""
import json, pathlib

TINTS = ["#cdc8ff", "#ffbfd8", "#adf0d2", "#bccaff", "#ffce9e", "#ffbdd6", "#bfe6ff", "#f3e08a"]  # one paper colour per slide, in this order


def T(n, do, say, at, **k): return dict(n=n, do=do, say=say, at=list(at), **k)          # a step tag: number, type|click|get|check, words, place on the slide
def big(src, url, y, **k): return {**dict(src=src, url=url, x=96, y=y, w=888), **k}      # the main window. y: 320 (one window), 512 (two), 470 to 510 (under a prompt)
def small(src, url, **k): return {**dict(src=src, url=url, x=556, y=84, w=428), **k}     # the "before" window, top right
def pair(a, b, y, say=("Before", "After"), **k): return [{**dict(src=x, label=l, x=c, y=y, w=432, bar=62, u=34), **k} for x, l, c in ((a, say[0], 96), (b, say[1], 552))]   # before and after, side by side: use with side=True
def screen(step, title, windows, tags, **k): return dict(type="screen", step=step, title=title, windows=windows, tags=tags, **k)


# Slot 4, every slide moves (scripts/motion.py, films from kit/record.py)
def wall(title, tiles, **k): return dict(type="wall", title=title, tiles=tiles, **k)     # the cover: all films play at once
def loop(step, title, play, **k): return dict(type="loop", step=step, title=title, play=play, **k)   # one film in one big window, with the words to paste above it


def save(folder, meta, slides):
    n = 0
    for s in slides:
        if s["type"] == "screen": s.setdefault("tint", TINTS[n % len(TINTS)]); n += 1
    f = pathlib.Path(folder) / "carousel.json"; f.write_text(json.dumps({"handle": "@build_andlift", **meta, "slides": slides}, ensure_ascii=False, indent=1), encoding="utf8"); print(f.parent.name, len(slides), "slides written")
