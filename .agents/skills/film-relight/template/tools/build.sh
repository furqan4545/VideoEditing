#!/bin/bash
# build.sh : clip -> frames -> upscale -> cut-out -> depth -> empty room. Slow steps are kept; delete src/ or sr.mov to redo them.
set -euo pipefail; cd "$(dirname "$0")/.."; PY="$HOME/.local/share/film-depth/.venv/bin/python"; j() { "$PY" -c "import json,os;print(os.path.expanduser(str(json.load(open('scene.json'))['$1'])))"; }
[ -x "$PY" ] || { echo "no Python for this skill yet: run ./setup.sh in the repo"; exit 1; }
CLIP="$(j clip)"; S="$(j start)"; N="$(j frames)"; [ -f "$CLIP" ] || { echo "no clip at $CLIP"; exit 1; }; mkdir -p look src
read -r W H TRC <<<"$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,color_transfer -of csv=p=0 "$CLIP" | head -1 | tr ',' ' ')"
case "${TRC:-}" in arib-std-b67|smpte2084) echo "HDR clip. Make it normal first:  avconvert -p PresetHighestQuality -s \"$CLIP\" -o sdr.mov   then point scene.json at sdr.mov"; exit 1;; esac
[ "$W" -gt "$H" ] || { echo "This skill needs a clip filmed sideways (wide)."; exit 1; }
if [ "$(ls src | wc -l)" -ne "$N" ]; then rm -rf src sr.mov matte matte2; mkdir src; ffmpeg -v error -ss "$S" -i "$CLIP" -vf "fps=30,scale=1280:720:flags=lanczos" -frames:v "$N" -start_number 0 src/%04d.png; fi
[ "$(ls src | wc -l)" -eq "$N" ] || { echo "the clip is too short: $(ls src | wc -l) of $N frames"; exit 1; }
ENC=(-c:v prores_videotoolbox -profile:v hq -pix_fmt p210le -color_primaries bt709 -color_trc bt709 -colorspace bt709)
if [ ! -s sr.mov ]; then
  if [ "$W" -ge 2400 ]; then ffmpeg -v error -y -ss "$S" -i "$CLIP" -an -vf "fps=30,scale=2560:1440:flags=lanczos" -frames:v "$N" "${ENC[@]}" sr.mov
  else [ -x tools/sr ] || swiftc -O -suppress-warnings -parse-as-library tools/sr.swift -o tools/sr; echo "upscaling $N frames (about 3 a second)"; tools/sr src "$N" 2>/dev/null | ffmpeg -v error -y -f rawvideo -pix_fmt rgb48le -s 2560x1440 -r 30 -i - "${ENC[@]}" sr.mov; fi
fi
[ -d matte2 ] || "$PY" tools/matte.py 2>&1 | tail -1
[ -f depth.npy ] && [ depth.npy -nt sr.mov ] || "$PY" tools/depth.py 2>&1 | tail -1
"$PY" tools/prep.py 2>&1 | grep -v -i warn | tail -2; tools/sounds.sh; echo "ready. Look at look/static.png, then: tools/sheet.sh wide 0.1 5 8 12 17 21"
