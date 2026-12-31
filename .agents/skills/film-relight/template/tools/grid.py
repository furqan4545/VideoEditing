# grid.py [second] : one frame with a 1280x720 ruler and depth numbers, to read places for scene.json
import os, sys, cv2, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/.."); i = min(len(os.listdir("src")) - 1, int(float(sys.argv[1] if len(sys.argv) > 1 else 0) * 24)); f = cv2.resize(cv2.imread(f"src/{i:04d}.png"), (2560, 1440))
D = np.load("depth.npy", mmap_mode="r")[i] if os.path.exists("depth.npy") else None
for x in range(0, 1280, 40): cv2.line(f, (x * 2, 0), (x * 2, 1440), (255, 255, 255) if x % 200 == 0 else (150, 150, 150), 1); (x % 80 == 0) and cv2.putText(f, str(x), (x * 2 + 3, 20), 0, .6, (0, 255, 255), 2)
for y in range(0, 720, 40): cv2.line(f, (0, y * 2), (2560, y * 2), (255, 255, 255) if y % 200 == 0 else (150, 150, 150), 1); cv2.putText(f, str(y), (3, y * 2 - 4), 0, .6, (0, 255, 255), 2)
if D is not None:
    for y in range(60, 720, 80):
        for x in range(60, 1280, 80): cv2.putText(f, f"{D[y // 2, x // 2]:.1f}", (x * 2 - 18, y * 2 + 8), 0, .65, (0, 0, 0), 4); cv2.putText(f, f"{D[y // 2, x // 2]:.1f}", (x * 2 - 18, y * 2 + 8), 0, .65, (120, 255, 120), 2)
cv2.imwrite("look/grid.jpg", f); print("look/grid.jpg")
