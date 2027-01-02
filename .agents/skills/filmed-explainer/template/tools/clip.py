# A stock or own clip as frames, and (with a box) the movement of one thing in it, so a label, a price or a search box can sit on it.
#   clip.py NAME FILE START LENGTH WxH[@0..1] [x0 y0 x1 y1]     @0 keeps the left of the clip, @1 the right (default the middle); plays 1.25x; box in the pixels of the new frames; must hold plenty of texture and no hands
# -> comp/clips/NAME/NNNN.jpg and CLIPTRACK.NAME (one affine per frame, against frame 1) in comp/track.js
from common import *
import cv2, json, glob, numpy as np
name, src, a, d, size, *box = sys.argv[1:]; size, _, at = size.partition("@"); at = float(at or .5); W, H = map(int, size.split("x")); D = f"comp/clips/{name}"; os.makedirs(D, exist_ok=True); [os.remove(q) for q in glob.glob(D + "/*")]
ff("-ss", a, "-t", d, "-i", src, "-an", "-vf", f"setpts=(PTS-STARTPTS)/1.25,fps=30,scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}:(iw-ow)*{at}:(ih-oh)/2,unsharp=5:5:0.5:3:3:0", "-q:v", "2", D + "/%04d.jpg")
fs = sorted(glob.glob(D + "/*.jpg")); print(name, len(fs), "frames")
if box:
    x0, y0, x1, y1 = map(int, box); prev = cv2.imread(fs[0], 0); mask = np.zeros_like(prev); mask[y0:y1, x0:x1] = 255; acc = np.eye(3); out = [acc[:2].ravel().tolist()]
    for f in fs[1:]:
        g = cv2.imread(f, 0); p = cv2.goodFeaturesToTrack(prev, 300, .01, 12, mask=mask); q, s, _ = cv2.calcOpticalFlowPyrLK(prev, g, p, None, winSize=(31, 31)); ok = s.ravel() == 1
        M, _ = cv2.estimateAffinePartial2D(p[ok], q[ok], method=cv2.RANSAC, ransacReprojThreshold=2); acc = np.vstack([M, [0, 0, 1]]) @ acc; out.append(acc[:2].ravel().tolist()); prev = g
    s = open("comp/track.js").read(); i = s.index("window.CLIPTRACK="); c = json.loads(s[i:].split("=", 1)[1].split(";\n")[0]); c[name] = [[round(v, 5) for v in o] for o in out]; open("comp/track.js", "w").write(s[:i] + "window.CLIPTRACK=" + json.dumps(c) + ";\n"); print("tracked; moves", [round(out[-1][2]), round(out[-1][5])], "px by the end")
