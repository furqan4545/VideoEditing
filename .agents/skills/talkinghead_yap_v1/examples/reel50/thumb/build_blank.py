"""The thumbnail's picture: a real old iMac (iMac G3, 1998; CC0 photo) cut out with Apple Vision, with a real rocket
lift-off (Apollo 11, NASA, public domain) put on its screen in the screen's own perspective and shape.
   ~/.local/share/onetake/.venv/bin/python build_imac.py      -> imac_rocket.png (RGBA) + screen quad printed
   build_imac.py PHOTO left,top,width OUT   tries another photo / crop (fractions of the photo; the crop is 4:3)"""
import cv2, numpy as np
from PIL import Image
im = cv2.imread('imac_g3_cc0.jpg'); H, W = im.shape[:2]
mask = cv2.resize(cv2.imread('imac_mask.png', 0), (W, H))
ys, xs = np.where(mask > 128); x0, y0, x1, y1 = xs.min(), ys.min(), xs.max(), ys.max()
# the glass: the big dark, low-saturation area in the middle of the front (the bezel around it is near white)
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); v = hsv[..., 2]
cand = ((v < 172) & (mask > 128)).astype(np.uint8) * 255
cand[:, :x0 + int(0.03 * (x1 - x0))] = 0; cand[int(y0 + 0.80 * (y1 - y0)):, :] = 0        # not the dark side wall, not the speakers
cand = cv2.morphologyEx(cand, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(cand, 8); big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
blob = (lab == big).astype(np.uint8) * 255
cnt = max(cv2.findContours(blob, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0], key=cv2.contourArea); hull = cv2.convexHull(cnt)
glass = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(glass, hull, 255)
P = hull.reshape(-1, 2).astype(np.float32)
quad = np.float32([P[np.argmin(P[:, 0] + P[:, 1])], P[np.argmax(P[:, 0] - P[:, 1])], P[np.argmax(P[:, 0] + P[:, 1])], P[np.argmin(P[:, 0] - P[:, 1])]])   # TL TR BR BL
c = quad.mean(0); quad = c + (quad - c) * 1.035                                                # the rounded corners sit inside the true corners
print('glass area', int(cv2.contourArea(hull)), 'quad', quad.round().tolist())
# the rocket: Apollo 11 lifting off, a 4:3 window on the whole rocket
import sys
SRC = 'atlas.jpg'; BOX = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else [0, 0.045, 1]   # left, top (fractions), width (fraction of the photo)
OUT = sys.argv[3] if len(sys.argv) > 3 else 'imac_rocket'
rk = cv2.imread(SRC); rh0, rw0 = rk.shape[:2]; rw = int(rw0 * BOX[2]); ch = int(rw * 3 / 4); left = int(rw0 * BOX[0]); top = int(rh0 * BOX[1]); rk = rk[top:top + ch, left:left + rw]
rk = cv2.convertScaleAbs(rk, alpha=1.08, beta=4)
M = cv2.getPerspectiveTransform(np.float32([[0, 0], [rw, 0], [rw, ch], [0, ch]]), quad)
warped = cv2.warpPerspective(rk, M, (W, H), flags=cv2.INTER_AREA)
g = cv2.GaussianBlur(cv2.erode(glass, np.ones((7, 7), np.uint8)), (0, 0), 2.2).astype(np.float32)[..., None] / 255
out = im.astype(np.float32) * (1 - g) + warped.astype(np.float32) * g
# keep a little of the real glass: its brightest reflections, faint, and a soft dark edge like a CRT
refl = np.clip((v.astype(np.float32) - 150) / 105, 0, 1)[..., None] * g; out = out + (255 - out) * refl * 0.16
dist = cv2.distanceTransform(glass, cv2.DIST_L2, 5); edge = np.clip(1 - dist / 46, 0, 1)[..., None] * g; out = out * (1 - 0.42 * edge ** 1.6)
out = im.astype(np.uint8)
a = cv2.GaussianBlur(cv2.erode(mask, np.ones((9, 9), np.uint8)), (0, 0), 1.4)
# stand it square: the photo was taken from the left, so map its screen (a slanted quad) onto an upright 4:3 rectangle
q0 = c + (quad - c) / 1.035; wd = (np.linalg.norm(q0[1] - q0[0]) + np.linalg.norm(q0[2] - q0[3])) / 2; hd = wd * 3 / 4; PAD = 500
dst = np.float32([[c[0] - wd / 2, c[1] - hd / 2], [c[0] + wd / 2, c[1] - hd / 2], [c[0] + wd / 2, c[1] + hd / 2], [c[0] - wd / 2, c[1] + hd / 2]]) + PAD
R = cv2.getPerspectiveTransform(q0, dst); size = (W + 2 * PAD, H + 2 * PAD)
G2 = cv2.warpPerspective((g[..., 0] * 255).astype(np.uint8), R, size, flags=cv2.INTER_LINEAR); E2 = cv2.warpPerspective((edge[..., 0] * 255).astype(np.uint8), R, size, flags=cv2.INTER_LINEAR); F2 = cv2.warpPerspective((refl[..., 0] * 255).astype(np.uint8), R, size, flags=cv2.INTER_LINEAR)
out = cv2.warpPerspective(out, R, size, flags=cv2.INTER_LANCZOS4); a = cv2.warpPerspective(a, R, size, flags=cv2.INTER_LINEAR)
ys, xs = np.where(a > 128); x0, y0, x1, y1 = xs.min(), ys.min(), xs.max(), ys.max()
# a sliver of the blue shop sign behind its right side came along with the cut-out: drop blue pixels near that edge
inside = cv2.distanceTransform((a > 128).astype(np.uint8), cv2.DIST_L2, 5); bb, gg, rr_ = [out[..., k].astype(np.int32) for k in range(3)]
yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
fringe = (inside < 60) & (bb - rr_ > 26) & (xx > x0 + 0.8 * (x1 - x0)) & (yy < y0 + 0.72 * (y1 - y0))
a = np.where(cv2.dilate(fringe.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0, 0, a).astype(np.uint8); a = cv2.GaussianBlur(a, (0, 0), 1.0)
rgba = np.dstack([cv2.cvtColor(out, cv2.COLOR_BGR2RGB), a])[max(0, y0 - 6):y1 + 7, max(0, x0 - 6):x1 + 7]

sl = np.s_[max(0, y0 - 6):y1 + 7, max(0, x0 - 6):x1 + 7]
Image.fromarray(rgba, 'RGBA').save('imac_blank.png'); cv2.imwrite('imac_glass.png', G2[sl]); cv2.imwrite('imac_edge.png', E2[sl]); cv2.imwrite('imac_refl.png', F2[sl])
ys, xs = np.where(G2[sl] > 128); print('imac', rgba.shape, 'glass box', xs.min(), xs.max(), ys.min(), ys.max())
