"""Short words for slot 5, the single picture. Keep it in the topic's folder as write.py:

  import sys, pathlib; H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[3] / ".agents/skills/daily-carousels/kit"))
  from pack import group, pack, rank, screens, save
  save(H, {"title": ..., "idea": ..., "proof": ..., "facts": [...]}, pack(["Google like", "a ==detective.=="], "27 things to type. [Blue] = change it.",
       left=[group("The filters", [["after:[2026]", "newer pages only"], ...])], right=[group("Watch a rival", [...], long=True)],
       source="Checked on 2 January 2027", box={"icon": "google", "text": "site:[rival.com] filetype:pdf"}, hero="magnifier"))

Then: python write.py && python <skill>/scripts/pack.py <folder>. What every field does: the first lines of scripts/pack.py."""
import json, pathlib


def group(name, rows, **k): return dict(name=name, rows=[list(r) for r in rows], **k)                       # a heading and its lines
def pack(title, sub, left, right, source, **k): return dict(type="pack", title=title, sub=sub, left=left, right=right, source=source, **k)
def rank(title, sub, rows, source, **k): return dict(type="rank", title=title, sub=sub, rows=[list(r) for r in rows], source=source, **k)
def screens(title, sub, windows, source, **k): return dict(type="screens", title=title, sub=sub, windows=windows, source=source, **k)


def save(folder, meta, slide):
    f = pathlib.Path(folder) / "carousel.json"; f.write_text(json.dumps({"handle": "@build_andlift", **meta, "slides": [slide]}, ensure_ascii=False, indent=1), encoding="utf8"); print(f.parent.name, "written")
