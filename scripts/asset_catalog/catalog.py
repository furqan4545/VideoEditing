#!/usr/bin/env python3
"""Saved metadata for a folder of Ali's photos and videos, so no agent has to watch
the same clips again.

  catalog.py update  "<media folder>"            scan only new or changed files
  catalog.py update  "<media folder>" --fetch    also download iCloud-only files first
  catalog.py show    "<media folder>" [NAME]     summary of every clip, or one clip in detail
  catalog.py moments "<media folder>" [--sep 0.125] [--max-up 2.3]
                                                  close-up moments that fit a template crop

Data lives in downloads/asset-catalog/<folder name>/ (git-ignored, local to this Mac):
  catalog.json        one record per file: size, mtime, kind, upright size, fps, HDR, length,
                      iCloud state, face summary, plus the notes from notes.json
  notes.json          hand-written editorial notes per file (what happens, good moments,
                      things to exclude). Never overwritten by update.
  faces/<key>.jsonl   face data every 0.25 s for videos (one line per photo in photos.jsonl):
                      eye centres le/re (0-1, upright, top-left origin), face box, yaw/pitch/roll
                      (radians), eye openness, pupil offset (gaze), capture quality, hands near face
  sheets/<key>.jpg    contact sheet, one frame per 0.5 s with its time
"""
import json, math, os, subprocess as sp, sys, glob, tempfile, shutil
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
FF = '/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg'
if not Path(FF).exists():
    FF = 'ffmpeg'
VIDEO = {'.mov', '.mp4', '.m4v'}
PHOTO = {'.jpg', '.jpeg', '.heic', '.heif', '.png'}
FPS = 4  # face samples per second
TOOL = Path.home() / '.local/share/asset-catalog/faces'


def faces_tool():
    src = Path(__file__).with_name('faces.swift')
    if not TOOL.exists() or TOOL.stat().st_mtime < src.stat().st_mtime:
        TOOL.parent.mkdir(parents=True, exist_ok=True)
        sp.run(['swiftc', '-O', str(src), '-o', str(TOOL)], check=True)
    return str(TOOL)


def store(root):
    d = REPO / 'downloads/asset-catalog' / Path(root).name
    (d / 'faces').mkdir(parents=True, exist_ok=True)
    (d / 'sheets').mkdir(exist_ok=True)
    return d


def key_of(rel):
    return Path(rel).with_suffix('').as_posix().replace('/', '__').replace(' ', '_')


def dataless(p):
    out = sp.run(['stat', '-f', '%Sf', str(p)], capture_output=True, text=True).stdout
    return 'dataless' in out


def probe(p):
    d = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                    'stream=width,height,avg_frame_rate,color_transfer:stream_side_data=rotation:format=duration',
                                    '-of', 'json', str(p)]))
    s = d['streams'][0]; rot = 0
    for sd in s.get('side_data_list', []) or []:
        rot = sd.get('rotation', rot)
    w, h = s['width'], s['height']
    if abs(int(rot)) % 180 == 90:
        w, h = h, w
    n, dd = map(int, s.get('avg_frame_rate', '0/1').split('/'))
    return dict(w=w, h=h, fps=round(n / max(dd, 1), 2), hdr=s.get('color_transfer') in ('arib-std-b67', 'smpte2084'),
                duration=round(float(d['format'].get('duration', 0)), 3))


def main_face(faces):
    return max(faces, key=lambda f: f['box'][2] * f['box'][3]) if faces else None


def summarize(rows, w):
    """rows: list of (t, record). Face size = eye separation / upright width."""
    seps = []
    for t, d in rows:
        f = main_face(d.get('faces', []))
        if f:
            seps.append(math.hypot((f['re'][0] - f['le'][0]) * d['w'], (f['re'][1] - f['le'][1]) * d['h']) / d['w'])
    if not seps:
        return dict(face_frames=0, frames=len(rows))
    seps.sort()
    return dict(face_frames=len(seps), frames=len(rows), eye_sep_min=round(seps[0], 4),
                eye_sep_median=round(seps[len(seps) // 2], 4), eye_sep_max=round(seps[-1], 4),
                eye_sep_px_max=round(seps[-1] * w))


def sheet(frames, out, step=2, cols=12, tw=160):
    import cv2, numpy as np
    tiles = []
    for k, f in enumerate(frames):
        if k % step:
            continue
        im = cv2.imread(str(f)); h, w = im.shape[:2]; th = int(tw * h / w)
        im = cv2.resize(im, (tw, th)); cv2.rectangle(im, (0, 0), (52, 13), (0, 0, 0), -1)
        cv2.putText(im, f'{k / FPS:.2f}', (2, 10), cv2.FONT_HERSHEY_SIMPLEX, .36, (0, 255, 255), 1)
        tiles.append(im)
    if not tiles:
        return
    th = tiles[0].shape[0]
    while len(tiles) % cols:
        tiles.append(np.zeros((th, tw, 3), np.uint8))
    cv2.imwrite(str(out), np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]),
                [cv2.IMWRITE_JPEG_QUALITY, 78])


def scan_video(p, rel, st):
    key = key_of(rel)
    tmp = Path(tempfile.mkdtemp())
    try:
        sp.run([FF, '-v', 'error', '-i', str(p), '-an', '-vf',
                f"fps={FPS},scale='if(gt(iw,ih),1280,-2)':'if(gt(iw,ih),-2,1280)'", '-q:v', '4',
                str(tmp / 't%05d.jpg')], check=True)
        frames = sorted(tmp.glob('t*.jpg'))
        lines = sp.run([faces_tool(), *map(str, frames)], capture_output=True, text=True).stdout.splitlines()
        rows = []
        with open(st / 'faces' / f'{key}.jsonl', 'w') as fh:
            for line in lines:
                d = json.loads(line)
                t = (int(Path(d['file']).stem[1:]) - 1) / FPS
                d['t'] = t; d.pop('file', None)
                fh.write(json.dumps(d) + '\n'); rows.append((t, d))
        try:
            sheet(frames, st / 'sheets' / f'{key}.jpg')
        except ImportError:
            pass
        return rows
    finally:
        shutil.rmtree(tmp)


def update(root, fetch=False):
    root = Path(root).expanduser(); st = store(root)
    cat_file = st / 'catalog.json'
    cat = json.loads(cat_file.read_text()) if cat_file.exists() else {}
    notes = json.loads((st / 'notes.json').read_text()) if (st / 'notes.json').exists() else {}
    files = sorted(p for p in root.rglob('*') if p.is_file() and p.suffix.lower() in VIDEO | PHOTO)
    photos_new = []
    for p in files:
        rel = p.relative_to(root).as_posix()
        s = p.stat(); sig = [s.st_size, int(s.st_mtime)]
        old = cat.get(rel)
        cloud = dataless(p)
        if old and old.get('sig') == sig and old.get('scanned'):
            old['cloud_only'] = cloud; continue
        rec = dict(sig=sig, kind='video' if p.suffix.lower() in VIDEO else 'photo', cloud_only=cloud, key=key_of(rel))
        if cloud and not fetch:
            rec['scanned'] = False; cat[rel] = {**(old or {}), **rec}; print('cloud-only, skipped:', rel); continue
        if cloud and fetch:
            print('downloading', rel, flush=True)
            with open(p, 'rb') as fh:
                fh.read(1)
            while dataless(p):
                import time; time.sleep(2)
            rec['cloud_only'] = False
        if rec['kind'] == 'video':
            rec.update(probe(p))
            rows = scan_video(p, rel, st)
            rec.update(summarize(rows, rec['w'])); rec['scanned'] = True
            print(f"video {rel}: {rec['face_frames']}/{rec['frames']} frames with a face", flush=True)
        else:
            photos_new.append((rel, p, rec))
        cat[rel] = rec
    if photos_new:
        lines = sp.run([faces_tool(), *[str(p) for _, p, _ in photos_new]], capture_output=True, text=True).stdout.splitlines()
        existing = {}
        pf = st / 'faces' / 'photos.jsonl'
        if pf.exists():
            for line in pf.read_text().splitlines():
                d = json.loads(line); existing[d['rel']] = d
        for (rel, p, rec), line in zip(photos_new, lines):
            d = json.loads(line); d['rel'] = rel; d.pop('file', None); existing[rel] = d
            dims = sp.run(['sips', '-g', 'pixelWidth', '-g', 'pixelHeight', str(p)], capture_output=True, text=True).stdout.split()
            try:
                W = int(dims[dims.index('pixelWidth:') + 1]); H = int(dims[dims.index('pixelHeight:') + 1])
            except ValueError:
                W, H = d['w'], d['h']
            big = max(W, H); up_w = d['w'] * big / max(d['w'], d['h'])
            rec.update(dict(w=round(up_w), h=round(d['h'] * big / max(d['w'], d['h']))))
            rec.update(summarize([(0, d)], up_w)); rec['scanned'] = True
        pf.write_text(''.join(json.dumps(v) + '\n' for v in existing.values()))
        print(f'photos: {len(photos_new)} scanned')
    for rel in list(cat):
        if not (root / rel).exists():
            cat.pop(rel)
    for rel, n in notes.items():
        if rel in cat:
            cat[rel]['notes'] = n
    cat_file.write_text(json.dumps(cat, indent=1, sort_keys=True))
    print(f'{len(cat)} files catalogued in {cat_file}')


def show(root, name=None):
    st = store(Path(root).expanduser())
    cat = json.loads((st / 'catalog.json').read_text())
    for rel, r in sorted(cat.items()):
        if name and name not in rel:
            continue
        n = r.get('notes', {})
        verdict = n.get('verdict', '') if isinstance(n, dict) else ''
        size = f"{r.get('w','?')}x{r.get('h','?')}"
        extra = f"{r.get('duration',0):6.1f}s {r.get('fps','')}fps" if r['kind'] == 'video' else 'photo'
        faces = f"face {r.get('eye_sep_min','-')}-{r.get('eye_sep_max','-')}" if r.get('face_frames') else 'no face'
        print(f"{rel:34s} {size:9s} {extra:16s} {faces:22s} {'CLOUD ' if r.get('cloud_only') else ''}{verdict}")
        if name and n:
            print(json.dumps(n, indent=1))


def moments(root, sep=.125, max_up=2.3, out_w=1280):
    """Video moments whose face fits a close-up template crop with eye spacing `sep` of the frame width."""
    st = store(Path(root).expanduser())
    cat = json.loads((st / 'catalog.json').read_text())
    for rel, r in sorted(cat.items()):
        if r['kind'] != 'video' or not r.get('face_frames'):
            continue
        n = r.get('notes', {})
        if isinstance(n, dict) and n.get('verdict', '').startswith('exclude'):
            continue
        hits = []
        for line in open(st / 'faces' / f"{r['key']}.jsonl"):
            d = json.loads(line); f = main_face(d['faces'])
            if not f:
                continue
            s = math.hypot((f['re'][0] - f['le'][0]) * d['w'], (f['re'][1] - f['le'][1]) * d['h']) / d['w']
            up = out_w * sep / (s * r['w'])
            # the 16:9 crop must be able to put the eyes in the middle of the frame
            cw = min(s / sep, r['h'] * 16 / 9 / r['w']); mx = (f['le'][0] + f['re'][0]) / 2
            centred = mx - cw / 2 >= -.01 and mx + cw / 2 <= 1.01
            if s <= sep * 1.02 and centred and up <= max_up and abs(f['yaw']) < .4 and f['hand'] == 0 and min(f['open']) > .15:
                hits.append(d['t'])
        if hits:
            runs, a, b = [], hits[0], hits[0]
            for t in hits[1:]:
                if t - b > .3:
                    runs.append((a, b)); a = t
                b = t
            runs.append((a, b))
            print(f"{rel:30s} " + ' '.join(f'{x:.2f}-{y:.2f}' for x, y in runs if y - x >= .5))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'update':
        update(sys.argv[2], '--fetch' in sys.argv)
    elif cmd == 'show':
        show(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    elif cmd == 'moments':
        a = sys.argv
        moments(a[2], float(a[a.index('--sep') + 1]) if '--sep' in a else .125,
                float(a[a.index('--max-up') + 1]) if '--max-up' in a else 2.3)
    else:
        print(__doc__)
