"""geom.py : what the tools know about the place: the object's flat faces (exact) and the surfaces round it (the desk it stands on, the wall behind)"""
import json, numpy as np
from scipy.spatial.transform import Rotation as Rot

class Place:
    def __init__(s, D):
        s.P = json.load(open(D + "/pose.json")); s.M = json.load(open(D + "/marks.json")); s.O = O = json.load(open(f"film/objects/{s.P['object']}.json")); s.f, s.W, s.H = s.P["f"], s.P["W"], s.P["H"]; A = s.P["angles"]
        def pt(n):
            if n in O["points"]: return np.array(O["points"][n], float)
            for k, q in O["parts"].items():
                if n in q["points"]: return Rot.from_rotvec(np.radians(A[k] - q["rest"]) * np.array(q["axis"], float)).as_matrix() @ np.array(q["frame"]) @ np.array(q["points"][n]) + np.array(q["pivot"])
        s.faces = [np.array([pt(n) for n in v]) for v in O["faces"].values()]; s.planes = []                     # (point, normal) in object space
        r = s.M.get("room", {}); s.stand = r.get("stand", "deck" in O["faces"] and not s.M.get("held"))
        if s.stand: s.planes.append((np.zeros(3), np.array([0., 1, 0])))                                         # it stands on y = 0
        if "wall" in r:                                                                                       # one pixel where the wall meets the desk, "behind": metres further back (a window sill, a skirting), "turn": degrees if it is not parallel to the object
            n, (u, v) = r["wall"]["frame"], r["wall"]["at"]; R, t = s.at(n); c = -R.T @ t; d = R.T @ s.ray(np.array([[u, v]], float))[0]; p = c - d * c[1] / d[1]; a = np.radians(r["wall"].get("turn", 0)); nn = np.array([np.sin(a), 0, np.cos(a)]); s.planes.append((p - nn * r["wall"].get("behind", 0), nn))
    def at(s, n): q = s.P["frames"][str(n)]; return np.array(q["R"]), np.array(q["t"])
    def ray(s, uv): return np.stack([(uv[..., 0] - s.W / 2) / s.f, (uv[..., 1] - s.H / 2) / s.f, np.ones(uv.shape[:-1])], -1)
    def depth(s, uv, R, t, faces=True, box=True):       # distance along the view axis at these pixels, and which surface it is (0.. faces, 100.. planes, -1 nothing)
        r = s.ray(uv); Z, who = np.full(r.shape[:-1], np.inf), np.full(r.shape[:-1], -1)
        if faces:
            for i, F in enumerate(s.faces):
                q = F @ R.T + t; n = np.cross(q[1] - q[0], q[2] - q[0]); z = (n @ q[0]) / (r @ n); p = r * z[..., None]; sg = [np.einsum("...i,i->...", np.cross(q[(k + 1) % len(q)] - q[k], p - q[k]), n) for k in range(len(q))]; k = (np.all([g >= 0 for g in sg], 0) | np.all([g <= 0 for g in sg], 0)) & (z > .05) & (z < Z); Z, who = np.where(k, z, Z), np.where(k, i, who)
        if box:
            for i, (p0, n0) in enumerate(s.planes):
                n = R @ n0; z = (n @ (R @ p0 + t)) / (r @ n); k = (z > .05) & (z < Z - .002); Z, who = np.where(k, z, Z), np.where(k, 100 + i, who)
        return Z, who
