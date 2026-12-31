#!/bin/bash
# finish.sh [wide] [tall] : render (about 65 s each for 22 s of film), mix, and write out/
set -euo pipefail; cd "$(dirname "$0")/.."; PY="$HOME/.local/share/film-depth/.venv/bin/python"; N=$("$PY" -c "import json;print(json.load(open('scene.json'))['frames'])"); mkdir -p out; [ $# -gt 0 ] || set -- wide tall
"$PY" tools/mix.py; D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 snd/sfx.wav)
level() { local I; I=$(ffmpeg -hide_banner -nostats -i "$1" -af ebur128 -f null - 2>&1 | grep "I:" | tail -1 | awk '{print $2}'); ffmpeg -v error -y -i "$1" -af "volume=$(echo "$3 - ($I)" | bc -l)dB,alimiter=limit=0.86:level=0:attack=4:release=80" -ar 48000 -c:a pcm_s24le "$2"; }
level snd/sfx.wav snd/m_quiet.wav -24; [ ! -f snd/with_music.wav ] || level snd/with_music.wav snd/m_music.wav -14
for f in "$@"; do
  "$PY" tools/render.py run "$f" 0 "$N" "$f.mov" | tail -1; A=snd/m_quiet.wav; T="$f (no music)"; [ ! -f snd/with_music.wav ] || { A=snd/m_music.wav; T="$f"; }
  ffmpeg -v error -y -i "$f.mov" -i "$A" -vf "tpad=stop_mode=add:stop_duration=2:color=black,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -t "$D" -c:v libx264 -preset medium -crf 17 -maxrate 40M -bufsize 60M -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -movflags +faststart "out/$T.mp4"
  [ "$A" = snd/m_quiet.wav ] || ffmpeg -v error -y -i "out/$T.mp4" -i snd/m_quiet.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart "out/$f (no music).mp4"
done; ls -lh out
