# cut the person out: matte/ on the small frames (for the light), matte2/ on the upscaled ones (for clean hair edges)
# Robust Video Matting, resnet50 (PeterL1n, GPL-3.0), downloaded by torch.hub on first use
import os, subprocess, time, numpy as np, torch, cv2
os.environ.setdefault("TORCH_HOME", os.path.expanduser("~/.local/share/rvm/hub"))
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/.."); W, H = 2560, 1440; t = time.time()
m = torch.hub.load("PeterL1n/RobustVideoMatting", "resnet50", trust_repo=True).eval().to("mps")
x = lambda a: torch.from_numpy(a.copy()).to("mps").permute(2, 0, 1)[None].float() / 255
def run(frames, out, ratio, ext):
    os.makedirs(out, exist_ok=True); rec = [None] * 4; i = 0
    with torch.no_grad():
        for f in frames:
            f = x(f)
            if i == 0:
                for _ in range(8): _, _, *rec = m(f, *rec, downsample_ratio=ratio)          # settle before the first frame
            _, a, *rec = m(f, *rec, downsample_ratio=ratio)
            cv2.imwrite(f"{out}/{i:04d}.{ext}", (a[0, 0].clamp(0, 1) * 255 + .5).byte().cpu().numpy(), [cv2.IMWRITE_JPEG_QUALITY, 95]); i += 1
    return i
def big():
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", "sr.mov", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while len(b := p.stdout.read(W * H * 3)) == W * H * 3: yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
n = len(os.listdir("src")); a = run((cv2.imread(f"src/{i:04d}.png")[:, :, ::-1] for i in range(n)), "matte", 0.4, "png"); b = run(big(), "matte2", 0.2, "jpg")
print("matte", a, b, round(time.time() - t), "s"); assert a == b == n, "frame counts differ: delete sr.mov and build again"
