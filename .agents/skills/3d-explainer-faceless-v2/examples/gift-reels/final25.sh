#!/bin/bash
# no checks: wait for the scenes, render, add the sound, save
cd "$(dirname "$0")"; PY=~/.local/share/onetake/.venv/bin/python; Q=../human/out/queue.log
until grep -q "ALL DONE" $Q 2>/dev/null; do sleep 3; if ! pgrep -f queueall.sh >/dev/null && ! grep -q "ALL DONE" $Q 2>/dev/null; then echo "QUEUE STOPPED"; cat $Q; exit 1; fi; done
$PY build25.py && $PY ~/.claude/skills/onetake/scripts/render.py comp25.html --out raw25.mp4 --width 1080 --height 1920 --fps 30 --shutter 140 --samples-min 5 --samples-max 44 --gap 1.6 --workers 10 > render25.log 2>&1
tail -1 render25.log; O="../preview/first 25 seconds.mp4"; ffmpeg -v error -y -i raw25.mp4 -i mix25.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest "$O" && ls -la "$O" && open -R "$O"
