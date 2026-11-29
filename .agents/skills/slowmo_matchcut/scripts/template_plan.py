"""Turn an editorial shot list into a renderer plan that uses the reference close-up template.

python template_plan.py edit.json plan.json

Template (measured from the Wasted reference, 1280x720): in every close-up the eye midpoint sits at
50% across and 35% down, and the eye spacing is 12.5% of the frame width (reference close-ups: 0.10-0.15,
eyes on the upper third, face about half the frame height, shoulders in view). Eye spacing is corrected for
head turn (divided by cos(yaw)), so profiles get the same true scale. A source whose face is already bigger
than the template in a 16:9 crop is framed at full width and reported, so you can swap it.
edit.json: {"media_root":..., "audio_end":70, "sep":0.135, "target":[0.5,0.35],
            "shots":[{"at":43,"role":"opening","file":"IMG_2639.MOV","start":2.1,"span":1.0,
                      "wide":true, "face_x":[0.3,0.7]}, ...]}
- wide: full-width crop centred on the eyes (no template), used for the establishing shot.
- face_x: optional x-range to pick the right face when several are found.
- sep: per-shot override of the eye separation target.
Reports where the eyes will land on screen and the upscale factor.
"""
import json, sys, math, subprocess as sp, tempfile, shutil
from pathlib import Path
import numpy as np

REPO = Path(__file__).resolve().parents[4]
FF = '/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg'
FACES = str(Path.home() / '.local/share/asset-catalog/faces')
IMAGES = {'.jpg', '.jpeg', '.png', '.heic', '.heif', '.tif', '.tiff'}
CACHE = REPO / 'downloads/asset-catalog/.eyecache'; CACHE.mkdir(parents=True, exist_ok=True)
if not Path(FACES).exists():
    sp.run(['swiftc', '-O', str(REPO / 'scripts/asset_catalog/faces.swift'), '-o', FACES], check=True)


def probe(path):
    d = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                    'stream=width,height:stream_side_data=rotation', '-of', 'json', str(path)]))
    s = d['streams'][0]; rot = 0
    for sd in s.get('side_data_list', []) or []:
        rot = sd.get('rotation', rot)
    w, h = s['width'], s['height']
    return (h, w) if abs(int(rot)) % 180 == 90 else (w, h)


def faces_for(path, start, span, fps=30):
    key = f"{path.name}_{start:.3f}_{span:.3f}_{fps}"
    cf = CACHE / (key + '.jsonl')
    if not cf.exists():
        tmp = Path(tempfile.mkdtemp())
        sp.run([FF, '-v', 'error', '-ss', f'{start}', '-i', str(path), '-t', f'{span + 0.02}', '-an',
                '-vf', f"fps={fps},scale='if(gt(iw,ih),1280,-2)':'if(gt(iw,ih),-2,1280)'", '-q:v', '3',
                str(tmp / 'f%05d.jpg')], check=True)
        frames = sorted(tmp.glob('f*.jpg'))
        out = sp.run([FACES, *map(str, frames)], capture_output=True, text=True).stdout
        cf.write_text(out)
        shutil.rmtree(tmp)
    rows = []
    for line in cf.read_text().splitlines():
        d = json.loads(line)
        i = int(Path(d['file']).stem[1:]) - 1
        rows.append((i / fps, d))
    return rows


def pick(d, fx, prev):
    fs = d['faces']
    if fx:
        fs = [f for f in fs if fx[0] <= (f['le'][0] + f['re'][0]) / 2 <= fx[1]]
    if not fs:
        return None
    if prev is not None:
        return min(fs, key=lambda f: abs((f['le'][0] + f['re'][0]) / 2 - prev[0]) + abs((f['le'][1] + f['re'][1]) / 2 - prev[1]))
    return max(fs, key=lambda f: f['box'][2] * f['box'][3])


def main():
    edit = json.load(open(sys.argv[1]))
    root = Path(edit['media_root'])
    SEP = edit.get('sep', .135); tgt = edit.get('target', [.5, .35])
    out = {'media_root': str(root), 'audio_end': edit['audio_end'], 'shots': []}
    report = []
    for n, s in enumerate(edit['shots']):
        path = root / s['file']
        sh = {k: s[k] for k in ('at', 'role') if k in s}
        sh['file'] = str(path)
        still = path.suffix.lower() in IMAGES
        sep_t = s.get('sep', SEP)
        if 'focus' in s:  # no face to measure (a scene, a back view): fixed crop centred on focus
            if not still:
                sh['start'] = s['start']; sh['span'] = s['span']
            sh['focus'] = s['focus']; sh['scale'] = s.get('scale', 1)
            out['shots'].append(sh)
            report.append(f"{n:2d} {s.get('at',0):7.3f} {s['role']:10s} {s['file'][-14:]:14s} focus {s['focus']} scale {sh['scale']}")
            continue
        if still:
            d = json.loads(sp.run([FACES, str(path)], capture_output=True, text=True).stdout.splitlines()[0])
            W, H = d['w'], d['h']
            f = pick(d, s.get('face_x'), None)
            mids = np.array([[0, (f['le'][0] + f['re'][0]) / 2, (f['le'][1] + f['re'][1]) / 2]])
            seps = np.array([math.hypot((f['re'][0] - f['le'][0]) * W, (f['re'][1] - f['le'][1]) * H) / W / max(math.cos(f['yaw']), .45)])
            src_w, src_h = (W, H)
            # true pixel size for the upscale report
            from_w = int(sp.check_output(['sips', '-g', 'pixelWidth', str(path)]).split()[-1])
            from_h = int(sp.check_output(['sips', '-g', 'pixelHeight', str(path)]).split()[-1])
            scale = max(from_w, from_h) / max(W, H); src_w, src_h = W * scale, H * scale
        else:
            sh['start'] = s['start']; sh['span'] = s['span']
            src_w, src_h = probe(path)
            rows = faces_for(path, s['start'], s['span'])
            pts, sp_list, prev = [], [], s.get('seed')
            for t, d in rows:
                f = pick(d, s.get('face_x'), prev)
                if f is None:
                    continue
                W, H = d['w'], d['h']
                m = ((f['le'][0] + f['re'][0]) / 2, (f['le'][1] + f['re'][1]) / 2)
                prev = m
                pts.append((t, *m)); sp_list.append(math.hypot((f['re'][0] - f['le'][0]) * W, (f['re'][1] - f['le'][1]) * H) / W / max(math.cos(f['yaw']), .45))
            pts = np.array(pts); seps = np.array(sp_list)
            if len(pts) < 3:
                raise SystemExit(f'shot {n}: too few faces in {s["file"]} {s["start"]}')
            # median-smooth then sample every ~0.1 s, first at 0
            k = 5
            sm = pts.copy()
            for c in (1, 2):
                sm[:, c] = [np.median(pts[max(0, i - k // 2):i + k // 2 + 1, c]) for i in range(len(pts))]
                sm[:, c] = np.convolve(np.pad(sm[:, c], 2, mode='edge'), np.ones(5) / 5, 'valid')
            step = s.get('step', 0.1)
            ts = np.arange(0, s['span'] + 1e-6, step)
            if ts[-1] < s['span'] - 1e-3:
                ts = np.append(ts, s['span'])
            mids = np.stack([ts, np.interp(ts, sm[:, 0], sm[:, 1]), np.interp(ts, sm[:, 0], sm[:, 2])], 1)
            if s.get('hold'):  # one point: fixed crop
                mids = mids[:1]
        med = float(np.median(seps))
        if s.get('wide'):
            frac = 1.0
        else:
            frac = min(1.0, med / sep_t)
        cw = min(src_w * frac, src_h * 16 / 9); ch = cw * 9 / 16
        # expected screen positions (replicating render.py clip)
        land = []
        for _, mx, my in mids:
            x = min(max(src_w * mx - cw * tgt[0], 0), src_w - cw); y = min(max(src_h * my - ch * tgt[1], 0), src_h - ch)
            land.append(((src_w * mx - x) / cw, (src_h * my - y) / ch))
        land = np.array(land)
        screen_sep = med * src_w / cw
        up = 1280 / cw
        sh['eye_crop'] = {'width': round(cw / src_w, 6), 'target': tgt,
                          'points': [[round(float(a), 4), round(float(b), 6), round(float(c), 6)] for a, b, c in mids]}
        for k2 in ('flip', 'matte', 'sharpen'):
            if k2 in s:
                sh[k2] = s[k2]
        out['shots'].append(sh)
        report.append(f"{n:2d} {s.get('at',0):7.3f} {s['role']:10s} {s['file'][-14:]:14s} {s.get('start',0):6.2f}+{s.get('span',0):.2f} "
                      f"sep_src{med:.3f} crop{cw/src_w:.3f} screen_sep{screen_sep:.3f} up{up:.2f} "
                      f"eyes x[{land[:,0].min():.2f},{land[:,0].max():.2f}] y[{land[:,1].min():.2f},{land[:,1].max():.2f}]"
                      + ('  WIDE' if s.get('wide') else ''))
    json.dump(out, open(sys.argv[2], 'w'), indent=1)
    print('\n'.join(report))


main()
