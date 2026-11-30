# ten face crops per line: is he looking at the lens the whole time? (a line he reads goes in lines.py COVERED)   $PY tools/strip.py -> look/strip*.jpg
import json, os
from PIL import Image, ImageDraw
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/.."); os.makedirs("look", exist_ok=True); T = json.load(open("cut/timing.json")); E = json.load(open("cut/eyetrack.json")); rows = []
for p in T["pieces"]:
    ims = []
    for k in range(10):
        i = p["pad"] + round(k * (p["n"] - 1) / 9); x, y, d = E[p["id"]][min(i, len(E[p["id"]]) - 1)]; r = d * 2.4; im = Image.open(f"film/frames/{p['id']}/{i:04d}.jpg").crop((int(x - r), int(y - r * .8), int(x + r), int(y + r * 1.2))).resize((190, 190)); D = ImageDraw.Draw(im); D.rectangle((0, 0, 70, 14), fill=0); D.text((2, 1), f"{p['id']} {i}", fill=(255, 255, 0)); ims.append(im)
    rows.append(ims)
for s in range(0, len(rows), 9):
    S = Image.new("RGB", (1900, 190 * len(rows[s:s + 9]))); [S.paste(im, (c * 190, r * 190)) for r, ims in enumerate(rows[s:s + 9]) for c, im in enumerate(ims)]; S.save(f"look/strip{s // 9 + 1}.jpg", quality=85); print(f"look/strip{s // 9 + 1}.jpg")
