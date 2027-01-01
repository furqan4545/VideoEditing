#!/usr/bin/env python3
"""strip.py NAME [FROM TO] : numbered pictures of a clip, to choose the join frame -> look/strip_NAME.jpg. Sharp frames have a green number."""
import json, sys
import cv2, numpy as np
n = sys.argv[1]; C = json.load(open(f"film/clips/{n}/clip.json")); a, b = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, C["n"] - 1); k = np.unique(np.linspace(a, b, 24).round().astype(int)); s = np.array(C["sharp"]); ok = np.percentile(s, 55); T = []
for i in k:
    im = cv2.resize(cv2.imread(f"film/clips/{n}/c/{i:04d}.jpg"), (240, 427), interpolation=cv2.INTER_AREA); cv2.rectangle(im, (0, 0), (118, 24), (0, 0, 0), -1); cv2.putText(im, f"{i}  {C['start'] + i / C['fps']:.2f}s", (5, 17), 0, .5, (90, 255, 90) if s[i] >= ok else (150, 150, 150), 1, cv2.LINE_AA); T.append(im)
while len(T) % 8: T.append(np.zeros_like(T[0]))
cv2.imwrite(f"look/strip_{n}.jpg", np.vstack([np.hstack(T[i:i + 8]) for i in range(0, len(T), 8)])); print(f"look/strip_{n}.jpg: frames {a} to {b}")
