import os, time, numpy as np, torch, cv2
from transformers import AutoModelForDepthEstimation
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/..")
m = AutoModelForDepthEstimation.from_pretrained("depth-anything/Depth-Anything-V2-Small-hf").to("mps").eval()
n = len(os.listdir("src")); out = np.zeros((n, 360, 640), np.float16); t = time.time()
mean = torch.tensor([.485, .456, .406], device="mps").view(1, 3, 1, 1); std = torch.tensor([.229, .224, .225], device="mps").view(1, 3, 1, 1)
with torch.no_grad():
    for i in range(0, n, 4):
        x = torch.stack([torch.from_numpy(cv2.resize(cv2.imread(f"src/{j:04d}.png"), (924, 518), interpolation=cv2.INTER_AREA)[:, :, ::-1].copy()) for j in range(i, min(n, i + 4))]).to("mps").permute(0, 3, 1, 2).float() / 255
        d = m(pixel_values=(x - mean) / std).predicted_depth[:, None]
        out[i:i + 4] = torch.nn.functional.interpolate(d, (360, 640), mode="bilinear", align_corners=False)[:, 0].cpu().numpy()
np.save("depth.npy", out); print("depth", n, round(time.time() - t, 1), "s", out.min(), out.max())
