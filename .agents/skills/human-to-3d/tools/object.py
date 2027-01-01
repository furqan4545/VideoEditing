#!/usr/bin/env python3
"""object.py : describe a new object by its size, so pose.py can find it in a picture

  PY tools/object.py airpods "AirPods Pro case" 60.6 45.2 21.7             # width height depth in millimetres; held in a hand
  PY tools/object.py cereal "cereal box" 190 300 60 --stands                # stands on a table or the floor
  ... --model iphone13 --unit 0.001        a GLB from ~/Movies/film3d-assets/glb, and metres per unit of that file

Writes film/objects/NAME.json. Points: tl tr bl br (front), btl btr bbl bbr (back). Edges: top bottom left right, and back_... Take the size from
the maker's page or a ruler: every distance in the film comes from it. A thing with a lid or hinge: copy macbook16.json and change it."""
import argparse, json
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("id"); ap.add_argument("name"); ap.add_argument("w", type=float); ap.add_argument("h", type=float); ap.add_argument("d", type=float); ap.add_argument("--stands", action="store_true"); ap.add_argument("--model"); ap.add_argument("--unit", type=float)
a = ap.parse_args(); x, y, z = a.w / 2000, a.h / 2000, a.d / 2000; up = y if a.stands else 0; P = {p + v + h: [sx * x, sy * y + up, s * z] for p, s in (("", 1), ("b", -1)) for v, sy in (("t", 1), ("b", -1)) for h, sx in (("l", -1), ("r", 1))}
o = dict(name=a.name, about="x right, y up, z out of the front; metres; 0 is " + ("the middle of its foot" if a.stands else "its middle"), size=[a.w / 1000, a.h / 1000, a.d / 1000], points=P, edges=dict(top=["tl", "tr"], bottom=["bl", "br"], left=["tl", "bl"], right=["tr", "br"], back_top=["btl", "btr"], back_left=["btl", "bbl"], back_right=["btr", "bbr"], side_tl=["tl", "btl"], side_tr=["tr", "btr"], side_br=["br", "bbr"]), faces=dict(front=["bl", "br", "tr", "tl"], lid=["tl", "tr", "btr", "btl"], right=["br", "bbr", "btr", "tr"], left=["bbl", "bl", "tl", "btl"]) if a.d > 12 else dict(front=["bl", "br", "tr", "tl"]), parts={})
if a.stands: o["faces"]["deck"] = ["bbl", "bbr", "br", "bl"]
if a.model: o.update(model=a.model, unit=a.unit or 1.0)
json.dump(o, open(f"film/objects/{a.id}.json", "w"), indent=1); print(f"film/objects/{a.id}.json: {', '.join(P)}")
