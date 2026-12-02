#!/usr/bin/env python3
"""The film3d asset library (~/Movies/film3d-assets, outside iCloud): real 3D models, rigged people, light maps. All free.

  assets.py base                      download the starter set (models of reel 53, 20 people, 44 motions, light maps, floors)
  assets.py find "espresso machine"   search Sketchfab for models that are in Objaverse (so they can be downloaded without a login)
  assets.py get NAME UID              download one model as glb/NAME.glb and remember where it came from
  assets.py people NAME ...           more Rocketbox people (Male_Adult_01 ... Business_Female_05) or motions (m_..., f_...)
  assets.py list                      what is here
  assets.py credits NAME ...          title, author and licence per model, for the description (CC BY needs the author's name)
  assets.py credits --film DIR        the same for every model a film's sets use

Sources: Objaverse on Hugging Face (Sketchfab models, licence per model), Microsoft Rocketbox (MIT), Poly Haven (CC0).
Run it with onetake's Python for `people` and `base` (they resize textures with Pillow):
  ~/.local/share/onetake/.venv/bin/python .agents/skills/film3d/scripts/assets.py base
"""
import concurrent.futures as cf, gzip, io, json, os, pathlib, re, sys, urllib.parse, urllib.request
LIB = pathlib.Path.home() / "Movies/film3d-assets"; IX = LIB / "index"; HERE = pathlib.Path(__file__).resolve().parent.parent
UA = {"User-Agent": "Mozilla/5.0"}
def get(u, t=120): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
def picked(): f = IX / "picked.json"; return json.loads(f.read_text()) if f.exists() else {}
def paths():
    IX.mkdir(parents=True, exist_ok=True); f = IX / "paths.json.gz"
    if not f.exists(): print("downloading the Objaverse index (once)"); f.write_bytes(get("https://huggingface.co/datasets/allenai/objaverse/resolve/main/object-paths.json.gz", 600))
    return json.load(gzip.open(f))
def model(name, uid, P):
    f = LIB / "glb" / f"{name}.glb"; f.parent.mkdir(parents=True, exist_ok=True)
    if f.exists() and f.stat().st_size > 1000: return name, f.stat().st_size
    f.write_bytes(get("https://huggingface.co/datasets/allenai/objaverse/resolve/main/" + P[uid], 600)); return name, f.stat().st_size
def tree():
    IX.mkdir(parents=True, exist_ok=True); f = IX / "rb.json"
    if not f.exists(): f.write_bytes(get("https://api.github.com/repos/microsoft/Microsoft-Rocketbox/git/trees/master?recursive=1"))
    return [x["path"] for x in json.loads(f.read_text())["tree"] if x["type"] == "blob"]
def people(names):
    from PIL import Image
    t = tree(); O = LIB / "people"; O.mkdir(parents=True, exist_ok=True); B = "https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/master/"; jobs = []
    for n in names:
        if re.match(r"[mf]_", n):
            c = sorted((x for x in t if x.endswith("/" + n + ".max.fbx")), key=lambda x: "static" not in x)
            jobs += [(c[0], O / f"anim_{n}.fbx", None)] if c else []; None if c else print("no motion", n); continue
        a = [x for x in t if x.startswith("Assets/Avatars/") and f"/{n}/Export/{n}.fbx" in x]; None if a else print("no person", n); jobs += [(x, O / f"{n}.fbx", None) for x in a]
        for x in t:
            if x.startswith("Assets/Avatars/") and f"/{n}/Textures/" in x and ("color" in x or "normal" in x):
                b = x.split("/")[-1]; k = next((q for q in ("body", "head", "opacity") if q in b), None); m = "n" if "normal" in b else "c"
                if k and not (k == "opacity" and m == "n"): jobs.append((x, O / f"{n}_{k}_{m}.{'png' if k == 'opacity' else 'jpg'}", k))
    def go(j):
        u, f, k = j
        if f.exists(): return
        d = get(B + urllib.parse.quote(u))
        if k is None: f.write_bytes(d); return
        im = Image.open(io.BytesIO(d)).convert("RGBA" if k == "opacity" else "RGB").resize((512, 512) if k == "opacity" else (1024, 1024), Image.LANCZOS); im.save(f, quality=90)
    with cf.ThreadPoolExecutor(8) as ex: list(ex.map(go, jobs))
    print(len(jobs), "files ready in", O)
def haven(hdris, texs):
    for n in hdris:
        f = LIB / "hdri" / f"{n}.hdr"; f.parent.mkdir(parents=True, exist_ok=True)
        if not f.exists(): f.write_bytes(get(f"https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/1k/{n}_1k.hdr"))
    for n in texs:
        for m in ("diff", "nor_gl", "rough"):
            f = LIB / "tex" / f"{n}_{m}.jpg"; f.parent.mkdir(parents=True, exist_ok=True)
            if not f.exists(): f.write_bytes(get(f"https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/{n}/{n}_{m}_1k.jpg"))
def credits(names):
    p = picked(); out = []
    for n in names:
        if n not in p: print(f"{n}: not from the index"); continue
        d = json.loads(get("https://api.sketchfab.com/v3/models/" + p[n], 30)); lic = (d.get("license") or {}).get("label", "?"); out.append(d["user"]["displayName"])
        print(f"{n:12s} {d['name']} | {d['user']['displayName']} | {lic} | https://sketchfab.com/3d-models/{p[n]}{'' if 'Attribution' == lic.replace('CC ', '') or 'CC0' in lic else '   <-- check this licence'}")
    if out: print("\nFor the description: 3D models (CC BY, Sketchfab): " + ", ".join(dict.fromkeys(out)) + ". People: Microsoft Rocketbox. Textures: Poly Haven.")
def main():
    a = sys.argv[1:]; c = a[0] if a else ""
    if c == "base":
        B = json.loads((HERE / "references/base_assets.json").read_text()); P = paths(); m = {**B["models"], **picked()}
        with cf.ThreadPoolExecutor(6) as ex:
            for n, s in ex.map(lambda kv: model(*kv, P), m.items()): print(f"{n} {s / 1e6:.1f} MB")
        (IX / "picked.json").write_text(json.dumps(m)); people(B["people"] + B["motions"]); haven(B["hdris"], B["textures"])
    elif c == "find":
        P = paths()
        for q in a[1:]:
            out, u = [], "https://api.sketchfab.com/v3/search?type=models&downloadable=true&count=24&sort_by=-likeCount&q=" + urllib.parse.quote(q)
            for _ in range(6):
                if not u: break
                d = json.loads(get(u, 30)); u = d.get("next"); out += [(x["likeCount"], x["faceCount"], (x.get("license") or {}).get("label", "?"), x["uid"], x["name"][:50]) for x in d["results"] if x["uid"] in P]
            print("##", q, len(out)); [print("  likes %5d  faces %7d  %-24s %s  %s" % o) for o in out[:12]]
    elif c == "get": n, s = model(a[1], a[2], paths()); p = picked(); p[n] = a[2]; (IX / "picked.json").write_text(json.dumps(p)); print(n, f"{s / 1e6:.1f} MB")
    elif c == "people": people(a[1:])
    elif c == "list":
        for d, e in (("glb", ".glb"), ("people", ".fbx"), ("hdri", ".hdr"), ("tex", "_diff.jpg")): print(d + ":", ", ".join(sorted(f.name[:-len(e)] for f in (LIB / d).glob("*" + e))))
    elif c == "credits":
        n = a[1:]
        if n[:1] == ["--film"]:
            s = "".join(f.read_text() for f in pathlib.Path(n[1]).glob("film/sets/*.js")); idx = re.findall(r"SET_FILES\s*=\s*(\[.*?\])", s); n = sorted(set(re.findall(r"K\.(?:model|gltf)\('([\w]+)'", s)) | ({"mbp16", "mbp16hi"} if "K.mac(" in s else set()) | ({"glap"} if "K.pc(" in s else set()))
        credits(n)
    else: print(__doc__)
if __name__ == "__main__": main()
