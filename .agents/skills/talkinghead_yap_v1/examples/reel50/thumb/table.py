# a small oak table, ray traced with numpy (area light + sky light, soft shadows, real oak texture): table.png (RGBA) + shadow.png (floor shadow)
import numpy as np, cv2
W, H, Y0 = 1080, 1920, 1340
tex = lambda n: cv2.cvtColor(cv2.imread(f'tex/oak_veneer_01_{n}.jpg'), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
D, NRM = tex('diff') ** 2.2, tex('nor_gl')
TW, TD, TH, HT = 840, 380, 34, 470                       # top width, depth, thickness, height of the table
CAM = np.array([0., HT + 900, 3600.]); FRONT_Y = 1574     # image y of the top's front edge
boxes = [((-TW/2, HT-TH, -TD/2), (TW/2, HT, TD/2)), ]
for sx in (-1, 1):
    for sz in (-1, 1):
        cx, cz = sx*(TW/2-58), sz*(TD/2-48); boxes.append(((cx-21, 0, cz-21), (cx+21, HT-TH, cz+21)))
boxes.append(((-TW/2+70, HT-TH-62, TD/2-64), (TW/2-70, HT-TH, TD/2-46)))       # front apron
IMAC = ((-235, HT, -110), (235, HT+480, 90))                                   # casts a shadow, not drawn
B = np.array([b for b in boxes]); OCC = np.array(boxes + [IMAC])
# camera: looking slightly down, 1 unit = 1 px at the front edge
tgt = np.array([0., HT, TD/2]); fwd = tgt-CAM; dist = np.linalg.norm(fwd); fwd /= dist; right = np.array([1., 0, 0]); up = np.cross(right, fwd); f = dist
def hit(o, d, bx):
    inv = 1/np.where(np.abs(d) < 1e-9, 1e-9, d); t1 = (bx[0]-o)*inv; t2 = (bx[1]-o)*inv; a = np.minimum(t1, t2); b = np.maximum(t1, t2)
    tn = a.max(-1); tf = b.min(-1); return np.where((tf >= tn) & (tf > 1e-3), tn, np.inf), a.argmax(-1)
def occluded(o, d, tmax=1e9):
    r = np.zeros(len(o), bool)
    for bx in OCC:
        t, _ = hit(o, d, bx); r |= (t > 1e-2) & (t < tmax)
    return r
rng = np.random.default_rng(3); SS = 2
ys, xs = np.mgrid[Y0*SS:H*SS, 0:W*SS]; px = (xs.ravel()+.5)/SS-540; py = (ys.ravel()+.5)/SS-FRONT_Y
d = fwd[None]*f+right[None]*px[:, None]-up[None]*py[:, None]; d /= np.linalg.norm(d, axis=1, keepdims=True); o = np.broadcast_to(CAM, d.shape)
best = np.full(len(d), np.inf); ax = np.zeros(len(d), int); bi = np.full(len(d), -1)
for i, bx in enumerate(B):
    t, a = hit(o, d, bx); m = t < best; best[m] = t[m]; ax[m] = a[m]; bi[m] = i
tf = np.where(d[:, 1] < -1e-6, -CAM[1]/d[:, 1], np.inf); floor = (tf < best); T = np.minimum(best, tf); P = o+d*T[:, None]
N = np.zeros_like(P); idx = np.arange(len(P)); hitb = bi >= 0; N[idx, ax] = -np.sign(d[idx, ax]); N[floor] = (0, 1, 0)
hitb &= ~floor; valid = hitb | (floor & (np.abs(P[:, 0]) < 1400) & (np.abs(P[:, 2]) < 1500))
S = 40; LC = np.array([-900., 2300, 1500]); LR = 520
key = np.zeros(len(P)); amb = np.zeros(len(P)); vi = np.where(valid)[0]; Pv, Nv = P[vi], N[vi]; kacc = np.zeros(len(vi)); aacc = np.zeros(len(vi)); k0 = np.zeros(len(vi)); a0 = np.zeros(len(vi))
for s in range(S):
    th = rng.random(len(vi))*2*np.pi; r = np.sqrt(rng.random(len(vi)))*LR; L = LC[None]+np.stack([r*np.cos(th), 0*r, r*np.sin(th)], 1); l = L-Pv; ld = np.linalg.norm(l, axis=1); l /= ld[:, None]
    nl = np.clip((Nv*l).sum(1), 0, 1); vis = ~occluded(Pv+Nv*.5, l, 1e9); kacc += nl*vis; k0 += nl
    u1, u2 = rng.random(len(vi)), rng.random(len(vi)); z = np.sqrt(1-u1); ph = 2*np.pi*u2; t1 = np.where(np.abs(Nv[:, 1:2]) > .9, [[1., 0, 0]], [[0., 1, 0]]); tx = np.cross(t1, Nv); tx /= np.linalg.norm(tx, axis=1, keepdims=True); ty = np.cross(Nv, tx)
    w = tx*(np.sqrt(u1)*np.cos(ph))[:, None]+ty*(np.sqrt(u1)*np.sin(ph))[:, None]+Nv*z[:, None]
    far = ~occluded(Pv+Nv*.5, w, 900.); sky = np.where(w[:, 1] > -.05, 1.0, 0.55); aacc += far*sky; a0 += sky
key[vi] = kacc/S; amb[vi] = aacc/S; K0 = np.ones(len(P)); A0 = np.ones(len(P)); K0[vi] = k0/S; A0[vi] = a0/S
# wood
col = np.zeros((len(P), 3), np.float32); h, w_ = D.shape[:2]; SC = 2.6
for axis in range(3):
    m = hitb & (ax == axis); leg = bi[m] >= 1; leg &= bi[m] < 5
    if axis == 1: u, v = P[m, 0]*SC, P[m, 2]*SC
    elif axis == 2: u, v = P[m, 0]*SC, P[m, 1]*SC
    else: u, v = P[m, 2]*SC, P[m, 1]*SC
    uu, vv = np.where(leg, v, u), np.where(leg, u, v); uu = uu+bi[m]*317; vv = vv+bi[m]*211
    # oak_veneer grain runs along v of the image: put it along u
    col[m] = D[(uu.astype(int)) % h, (vv.astype(int)) % w_]
E_ = key[:, None]*np.array([1.95, 1.86, 1.72])+amb[:, None]*np.array([.62, .64, .68])
c = col*E_*1.02
# a little sheen on the top
m = hitb & (ax == 1); hv = -d+((LC-P)/np.linalg.norm(LC-P, axis=1, keepdims=True)); hv /= np.linalg.norm(hv, axis=1, keepdims=True); sp = np.clip((hv*N).sum(1), 0, 1)**22*.10*key; c += sp[:, None]
rgb = np.clip(c, 0, 1)**(1/2.2)
A = hitb.astype(np.float32); sh = np.where(floor & valid, 1-np.clip(key/np.maximum(K0, 1e-4)*.6+amb/np.maximum(A0, 1e-4)*.4, 0, 1), 0)
hh, ww = (H-Y0)*SS, W*SS; R = (rgb*A[:, None]).reshape(hh, ww, 3).astype(np.float32); A = A.reshape(hh, ww); sh = sh.reshape(hh, ww).astype(np.float32)
R = cv2.resize(R, (W, H-Y0), interpolation=cv2.INTER_AREA); A = cv2.resize(A, (W, H-Y0), interpolation=cv2.INTER_AREA); sh = cv2.resize(cv2.GaussianBlur(sh, (0, 0), 5), (W, H-Y0), interpolation=cv2.INTER_AREA)
full = np.zeros((H, W, 4), np.float32); full[Y0:, :, :3] = R/np.maximum(A, 1e-4)[..., None]; full[Y0:, :, 3] = A; cv2.imwrite('table.png', cv2.cvtColor((np.clip(full, 0, 1)*255).astype(np.uint8), cv2.COLOR_RGBA2BGRA))
s2 = np.zeros((H, W), np.float32); s2[Y0:] = sh; cv2.imwrite('shadow.png', (np.clip(s2, 0, 1)*255).astype(np.uint8)); print('done', A.max(), sh.max())
