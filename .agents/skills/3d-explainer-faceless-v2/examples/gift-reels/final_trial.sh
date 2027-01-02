#!/bin/bash
# the second reel: after reel 1 is out and the seven new scenes are in
cd "$(dirname "$0")"; PY=~/.local/share/onetake/.venv/bin/python; H=../human
need(){ for x in ads:102 five:96 house:96 drive:108 dog:99 shower:105 cafe:120; do n=${x%%:*}; c=${x##*:}; [ "$(ls $H/clips/$n 2>/dev/null | wc -l)" -ge "$c" ] && [ -f $H/out/$n.json ] && grep -q " $n " $H/out/runner.log 2>/dev/null || return 1; done; return 0; }
until need; do sleep 3; pgrep -f runner.sh >/dev/null || { echo "RUNNER STOPPED"; cat $H/out/runner.log; exit 1; }; done
while pgrep -f final75.sh >/dev/null; do sleep 2; done; [ -f comp75.html ] || { echo "no comp75"; exit 1; }
$PY snapbill.py comp75.html && $PY build_trial.py && $PY ~/.claude/skills/onetake/scripts/render.py trial.html --out raw_trial.mp4 --width 1080 --height 1920 --fps 30 --shutter 140 --samples-min 5 --samples-max 40 --gap 1.7 --workers 10 > render_trial.log 2>&1
tail -2 render_trial.log | cut -c1-200; O="../preview/reel 2 (trial) full.mp4"; ffmpeg -v error -y -i raw_trial.mp4 -i mix_trial.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest "$O" && ls -la "$O" && open -R "$O"
