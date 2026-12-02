#!/bin/bash
# Check a rendered film: jumps (keep every score under 0.30), black frames, size, loudness, and a sheet of every join.
#   tools/check.sh out/film.mp4 [join times ...]      -> look/joins.jpg, look/sheet_*.jpg
set -euo pipefail; export PATH="$HOME/.local/bin:/opt/homebrew/bin:$PATH"; F="$1"; shift || true; mkdir -p look
ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames,duration -of csv=p=0 "$F"
echo "jumps:"; ffmpeg -v error -i "$F" -vf "scale=270:-1,select='gt(scene,0.20)',metadata=print:file=-" -an -f null - | grep -E "pts_time|scene_score" | paste - - | awk '{print "  " $3, $4}' || true
echo "black:"; ffmpeg -hide_banner -nostats -i "$F" -vf "blackdetect=d=0.06:pix_th=0.06:pic_th=0.97" -an -f null - 2>&1 | grep black_start || echo "  none"
ffmpeg -hide_banner -nostats -i "$F" -af ebur128=peak=true -f null - 2>&1 | grep -E "    I:|Peak:" | tail -2 || true
ffmpeg -v error -y -i "$F" -vf "fps=2,scale=216:-1,tile=15x3" look/sheet_%d.jpg
i=0; D="$(mktemp -d)"; for t in "$@"; do i=$((i+1)); ffmpeg -v error -y -ss "$t" -i "$F" -vf "fps=30,scale=140:-1,tile=10x1" -frames:v 1 "$D/$(printf %02d $i).jpg"; done
[ $i -gt 0 ] && ffmpeg -v error -y -pattern_type glob -i "$D/*.jpg" -vf "tile=1x$i" -frames:v 1 -update 1 look/joins.jpg; echo "look at look/sheet_*.jpg and look/joins.jpg"
