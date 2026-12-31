# static layers: clean room plate (what is behind him), room depth, window key, screen mask, daylight map
import os, json, subprocess, numpy as np, torch, cv2
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/.."); os.makedirs("st", exist_ok=True)
os.environ.setdefault("TORCH_HOME", os.path.expanduser("~/.local/share/rvm/hub"))
W, H = 2560, 1440; C = json.load(open("scene.json")); N = C["frames"]; WIN, SCR, LAT = C.get("window"), C.get("screen"), C.get("later")
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", "sr.mov", "-vf", "select=not(mod(n\\,20))", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-"], stdout=subprocess.PIPE)
fr, mk = [], []; k = 0
while True:
    b = p.stdout.read(W * H * 6)
    if len(b) < W * H * 6: break
    fr.append((np.frombuffer(b, np.uint16).reshape(H, W, 3) >> 8).astype(np.uint8))
    m = cv2.imread(f"matte/{k:04d}.png", 0); m = cv2.dilate(m, np.ones((9, 9), np.uint8)); mk.append(cv2.resize(m, (W, H)) < 8); k += 20
fr = np.stack(fr); mk = np.stack(mk); print(fr.shape)
seen = mk.sum(0); plate = np.zeros((H, W, 3), np.float32)
for y in range(0, H, 90):                                   # median of the frames where he is not in the way
    a = fr[:, y:y + 90].astype(np.float32); a[~mk[:, y:y + 90]] = np.nan
    with np.errstate(all="ignore"):
        import warnings; warnings.simplefilter("ignore"); plate[y:y + 90] = np.nanmedian(a, 0)
ok = seen >= 2
# later in the clip he leans away: use those frames for the curtain behind his head
f2 = os.path.expanduser(C["clip"]); LX0, LY0, LX1, LY1 = LAT["box"] if LAT else (0, 0, 2, 2)
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(LAT["from"] if LAT else 0), "-t", "45", "-i", f2, "-vf", "fps=2,scale=1280:720", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
ex = np.frombuffer(raw, np.uint8).reshape(-1, 720, 1280, 3)
net = torch.hub.load("PeterL1n/RobustVideoMatting", "resnet50", trust_repo=True).eval().to("mps"); rec = [None] * 4; em = []
with torch.no_grad():
    for f in ex:
        _, a, *rec = net(torch.from_numpy(f.copy()).permute(2, 0, 1)[None].float().div(255).to("mps"), *rec, downsample_ratio=0.4)
        em.append(cv2.dilate((a[0, 0].cpu().numpy() * 255).astype(np.uint8), np.ones((13, 13), np.uint8)) < 8)
em = np.stack(em); e = ex.astype(np.float32).copy(); e[~em] = np.nan; e = e[:, LY0:LY1, LX0:LX1]
e = np.nanmedian(e, 0); full = np.full((720, 1280, 3), np.nan, np.float32); full[LY0:LY1, LX0:LX1] = e if LAT else np.nan
f2x = cv2.resize(np.nan_to_num(full), (W, H), interpolation=cv2.INTER_CUBIC); fok = cv2.resize((~np.isnan(full[..., 0])).astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST) > 0
both = ok & fok; g = np.median(plate[both] / np.maximum(f2x[both], 1), 0) if both.any() else np.ones(3); print("gain", g)
use = (~ok) & fok; plate[use] = np.clip(f2x[use] * g, 0, 255); ok |= use
hole = (~ok).astype(np.uint8); s = cv2.resize(np.nan_to_num(plate), (640, 360), interpolation=cv2.INTER_AREA); hs = cv2.dilate(cv2.resize(hole, (640, 360), interpolation=cv2.INTER_NEAREST), np.ones((3, 3), np.uint8))
fill = cv2.resize(cv2.inpaint(np.clip(s, 0, 255).astype(np.uint8), hs, 4, cv2.INPAINT_TELEA), (W, H), interpolation=cv2.INTER_CUBIC)
plate = np.where(hole[..., None] > 0, fill, np.nan_to_num(plate)).astype(np.uint8)
cv2.imwrite("st/plate.png", plate[:, :, ::-1])
D = np.load("depth.npy").astype(np.float32); M = np.stack([cv2.dilate(cv2.resize(cv2.imread(f"matte/{i:04d}.png", 0), (640, 360)), np.ones((7, 7), np.uint8)) for i in range(0, N, 10)]) > 8
a = D[::10].copy(); a[M] = np.nan; bd = np.nanmedian(a, 0); h = np.isnan(bd).astype(np.uint8); rng = np.nan_to_num(bd); mx = rng.max()
bdf = cv2.inpaint((rng / mx * 255).astype(np.uint8), h, 4, cv2.INPAINT_TELEA).astype(np.float32) / 255 * mx; bd = np.where(h > 0, bdf, rng); np.save("st/bgdepth.npy", bd.astype(np.float32))
# his depth, steadied over time
from scipy.ndimage import gaussian_filter1d
np.save("st/depth_s.npy", gaussian_filter1d(D, 2.5, axis=0).astype(np.float16))
# window glass key
P = cv2.resize(plate, (1280, 720), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
poly = np.zeros((720, 1280), np.uint8)
for q in (WIN["panes"] if WIN else []): cv2.fillPoly(poly, [np.array(q, np.int32)], 255)
ss = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
key = ss(P[..., 2], .50, .62) * (ss(P[..., 2] - P[..., 0], .02, .10) if WIN and WIN.get("glass") == "blue" else 1); key = np.maximum(key, cv2.morphologyEx((key * 255).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)) / 255.0) * (poly / 255.0)
key = cv2.GaussianBlur(key.astype(np.float32), (0, 0), .8); np.save("st/window.npy", key)
scr = np.zeros((1440, 2560), np.uint8); SCR and cv2.fillConvexPoly(scr, (np.array(SCR["quad"]) * 2).astype(np.int32), 255, cv2.LINE_AA); np.save("st/screen.npy", cv2.GaussianBlur(scr, (0, 0), 1.2).astype(np.float32) / 255)
q = P[..., 2] ** 2.2 / (P[..., 0] ** 2.2 + P[..., 2] ** 2.2 + 1e-4); day = ss(q, .36, .56); np.save("st/day.npy", cv2.GaussianBlur(day.astype(np.float32), (0, 0), 1.0))
v = np.hstack([P, np.repeat(key[..., None], 3, 2)]); v2 = np.hstack([np.repeat(day[..., None], 3, 2), np.repeat((bd / bd.max())[..., None], 3, 2).repeat(2, 0).repeat(2, 1)])
cv2.imwrite("look/static.png", cv2.resize((np.vstack([v, v2])[:, :, ::-1] * 255).astype(np.uint8), (1920, 1080), interpolation=cv2.INTER_AREA))
