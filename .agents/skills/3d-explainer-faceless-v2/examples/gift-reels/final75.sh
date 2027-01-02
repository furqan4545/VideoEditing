#!/bin/bash
# the whole reel 1: wait for the seven scenes, build 41.7 to 74.3, render it, join it to the first part, sound, save
cd "$(dirname "$0")"; PY=~/.local/share/onetake/.venv/bin/python; H=../human
need(){ for x in sink:162 friends:84 car:156 page:1 tire:114 guide:1 ask:144; do n=${x%%:*}; c=${x##*:}; [ "$(ls $H/clips/$n 2>/dev/null | wc -l)" -ge "$c" ] && [ -f $H/out/$n.json ] && grep -q " $n " $H/out/runner.log 2>/dev/null || return 1; done; return 0; }
until need; do sleep 3; pgrep -f runner.sh >/dev/null || { echo "RUNNER STOPPED"; cat $H/out/runner.log; exit 1; }; done
while pgrep -f final42.sh >/dev/null; do sleep 2; done; [ -s raw42.mp4 ] || { echo "no raw42"; exit 1; }
$PY build75.py && $PY ~/.claude/skills/onetake/scripts/render.py comp75t.html --out raw75t.mp4 --width 1080 --height 1920 --fps 30 --shutter 140 --samples-min 5 --samples-max 40 --gap 1.7 --workers 10 > render75.log 2>&1
tail -2 render75.log | cut -c1-200; O="../preview/reel 1 full.mp4"
ffmpeg -v error -y -i raw42.mp4 -i raw75t.mp4 -i mix75.wav -filter_complex "[0:v]trim=end_frame=1251,setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1[v]" -map "[v]" -map 2:a -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest "$O" && ls -la "$O" && open -R "$O"
