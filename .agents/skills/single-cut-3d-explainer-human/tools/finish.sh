#!/bin/bash
# finish.sh TITLE : sound, render, sound on the picture, a light copy for the phone, all in ~/Downloads/TITLE
set -euo pipefail; cd "$(dirname "$0")/.."; export PATH="$HOME/.local/bin:/opt/homebrew/bin:$PATH"; T="${1:?usage: tools/finish.sh TITLE}"; PY="$HOME/.local/share/onetake/.venv/bin/python"; D="$HOME/Downloads/$T"; mkdir -p out "$D"
[ -e film/img/title.json ] || { echo 'no caption for the first 3 seconds yet (his rule): tools/title.py "line one / line two"'; exit 1; }
for f in film/config.js film/steps/*.js; do node --check "$f"; done
[ -e sound/mix.json ] && { "$PY" tools/mix.py > out/mix.log 2>&1 & M=$!; } || M=""
"$PY" tools/render_gpu.py film/comp.html --out out/silent.mp4 --shutter 110 --gap 2.5 --samples-min 1 --samples-max 28 2>&1 | grep -v objc | tail -2 | cut -c1-160; [ -n "$M" ] && { wait "$M"; tail -1 out/mix.log; }
L="$(ffprobe -v error -show_entries format=duration -of csv=p=0 out/silent.mp4)"
if [ -e sound/mix.wav ]; then ffmpeg -v error -y -i out/silent.mp4 -i sound/mix.wav -c:v copy -af apad -t "$L" -c:a aac -b:a 256k -ar 48000 -movflags +faststart "out/$T.mp4"; else cp out/silent.mp4 "out/$T.mp4"; fi
R="$(python3 -c "print(int(min(6000, 27*8192/$L-170)))")"; ffmpeg -v error -y -i "out/$T.mp4" -c:v h264_videotoolbox -b:v "${R}k" -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart "$D/${T}_phone.mp4"; cp "out/$T.mp4" "$D/"; ls -la "$D" | awk 'NR>1{print $5/1e6" MB  "$NF}'; open -R "$D/$T.mp4"
