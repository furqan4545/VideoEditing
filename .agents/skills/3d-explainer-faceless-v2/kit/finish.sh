#!/bin/bash
# finish.sh [draft]   sound, film page, render, join, phone copy. draft = now, with test pictures for scenes that are not rendered yet
cd "$(dirname "$0")"; PY=~/.local/share/onetake/.venv/bin/python; VC=~/.local/share/voice-clean/.venv/bin/python; M=$1; N="$(basename "$PWD")"; mkdir -p preview
if [ "$M" != draft ]; then
  need(){ $PY - <<'P'
import json,os,sys
F=json.load(open('film.json')); bad=[]
for s in F['scenes']:
    if s.get('kind')=='wall': continue
    c=s.get('clip',s['name']); n=len([f for f in os.listdir(f'human/clips/{c}') if f.endswith('.jpg')]) if os.path.isdir(f'human/clips/{c}') else 0
    if n<s.get('frames',1): bad.append(f'{c} {n}/{s.get("frames",1)}')
print(' '.join(bad)); sys.exit(1 if bad else 0)
P
  }
  until need >/tmp/3dx_need.txt; do pgrep -f "human/runner.sh|\./runner.sh" >/dev/null || { echo "not rendered yet and no queue running: $(cat /tmp/3dx_need.txt)"; exit 1; }; sleep 4; done
  while ls human/jobs/*.job >/dev/null 2>&1; do sleep 3; done
  touch human/jobs/STOP                                                          # the queue may go home
fi
[ -f audio/voice.wav ] && { $VC sound/mix.py || exit 1; }
$PY film/build.py $M || exit 1
Q=$([ "$M" = draft ] && echo "--samples-min 2 --samples-max 8" || echo "--samples-min 5 --samples-max 40 --gap 1.7"); O="preview/$N$([ "$M" = draft ] && echo " - draft").mp4"
$PY ~/.claude/skills/onetake/scripts/render.py film/comp.html --out preview/_raw.mp4 --width 1080 --height 1920 --fps 30 --shutter 140 $Q --workers 10 > preview/render.log 2>&1 || { tail -4 preview/render.log; exit 1; }
grep -h "page errors" preview/render.log | cut -c1-200
if [ -f sound/mix.wav ]; then ffmpeg -v error -y -i preview/_raw.mp4 -i sound/mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest "$O"; else ffmpeg -v error -y -i preview/_raw.mp4 -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -movflags +faststart "$O"; fi
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$O"); B=$(python3 -c "print(int(min(5500,27*8000/$D-192)))"); ffmpeg -v error -y -i "$O" -c:v libx264 -preset fast -b:v ${B}k -maxrate 5500k -bufsize 8000k -pix_fmt yuv420p -c:a copy -movflags +faststart "${O%.mp4} - phone.mp4"
rm -f preview/_raw.mp4; ls -la "$O" "${O%.mp4} - phone.mp4"; open -R "$O"
