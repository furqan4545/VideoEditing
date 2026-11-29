"""Check a render against the close-up template: eye midpoint and eye spacing per shot as measured on
screen, plus cuts.jpg with the outgoing | incoming frame of every join (magenta = template eyes, yellow = found).

python check_eyes.py render.mp4 plan.json outdir [template_spacing=0.125]
"""
import json, sys, math, subprocess as sp
from pathlib import Path
import cv2, numpy as np

FF = '/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg'
video, plan, out = Path(sys.argv[1]), json.load(open(sys.argv[2])), Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
fr = out / 'frames'
if not fr.exists():
    fr.mkdir()
    sp.run([FF, '-v', 'error', '-i', str(video), '-vf', 'fps=30', '-q:v', '2', str(fr / 'o%04d.jpg')], check=True)
frames = sorted(fr.glob('o*.jpg'))
shots = plan['shots']; t0 = shots[0]['at']
bounds = [round((s['at'] - t0) * 30) for s in shots] + [len(frames)]
eyes_file = out / 'eyes.jsonl'
if not eyes_file.exists():
    res = sp.run([str(Path.home() / '.local/share/asset-catalog/faces'), *map(str, frames)], capture_output=True, text=True).stdout
    eyes_file.write_text(res)
eyes = {}
for line in eyes_file.read_text().splitlines():
    d = json.loads(line); i = int(Path(d['file']).stem[1:]) - 1
    if d['faces']:
        f = max(d['faces'], key=lambda f: f['box'][2] * f['box'][3])
        eyes[i] = f
TX, TY, TS = .5, plan['shots'][1].get('eye_crop', {}).get('target', [.5, .35])[1], float(sys.argv[4]) if len(sys.argv) > 4 else .135
print(f"{'#':>2} {'out':>6} {'role':10s} {'file':16s}  eye_mid(x,y)     sep    yaw   pitch  n")
for n, s in enumerate(shots):
    a, b = bounds[n], bounds[n + 1]
    vals = [eyes[i] for i in range(a, b) if i in eyes]
    if not vals:
        print(f"{n:2d} {a/30:6.2f} {s['role']:10s} {Path(s['file']).name:16s}  no face"); continue
    mx = np.median([(f['le'][0] + f['re'][0]) / 2 for f in vals]); my = np.median([(f['le'][1] + f['re'][1]) / 2 for f in vals])
    sep = np.median([math.hypot((f['re'][0] - f['le'][0]) * 1280, (f['re'][1] - f['le'][1]) * 720) / 1280 for f in vals])
    yaw = np.median([f['yaw'] for f in vals]); pit = np.median([f['pitch'] for f in vals])
    print(f"{n:2d} {a/30:6.2f} {s['role']:10s} {Path(s['file']).name:16s}  ({mx:.3f},{my:.3f})  {sep:.3f}  {yaw:+.2f}  {pit:+.2f}  {len(vals)}/{b-a}")

# cut pairs: last frame of shot n | first frame of n+1 (skip white flash frames: use +2)
tw, th = 400, 225
rows = []
for n in range(len(shots) - 1):
    a = bounds[n + 1] - 1; b = bounds[n + 1]
    if shots[n + 1]['role'] == 'flash_hold':
        b = min(bounds[n + 2] - 1, b + 6)
    tiles = []
    for i, lab in ((a, f'{n} out {a/30:.2f}'), (b, f'{n+1} in {b/30:.2f}')):
        im = cv2.resize(cv2.imread(str(frames[i])), (tw, th))
        for gx in (TX - TS / 2, TX + TS / 2):
            cv2.drawMarker(im, (int(gx * tw), int(TY * th)), (255, 0, 255), cv2.MARKER_CROSS, 14, 1)
        if i in eyes:
            for e in (eyes[i]['le'], eyes[i]['re']):
                cv2.circle(im, (int(e[0] * tw), int(e[1] * th)), 3, (0, 255, 255), -1)
        cv2.rectangle(im, (0, 0), (tw, 16), (0, 0, 0), -1)
        cv2.putText(im, lab + ' ' + Path(shots[n + (i == b)]['file']).name[:14], (3, 12), cv2.FONT_HERSHEY_SIMPLEX, .4, (255, 255, 255), 1)
        tiles.append(im)
    rows.append(np.hstack(tiles))
half = (len(rows) + 1) // 2
left, right = rows[:half], rows[half:]
while len(right) < len(left):
    right.append(np.zeros_like(rows[0]))
sheet = np.vstack([np.hstack([l, np.full((th, 8, 3), 255, np.uint8), r]) for l, r in zip(left, right)])
cv2.imwrite(str(out / 'cuts.jpg'), sheet, [cv2.IMWRITE_JPEG_QUALITY, 82])
print(out / 'cuts.jpg')
