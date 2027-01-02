#!/bin/bash
# seconds 0 to 41.9: wait for the scenes, build, render, sound, save
cd "$(dirname "$0")"; PY=~/.local/share/onetake/.venv/bin/python; Q=../human/out/queue6.log
until grep -q "NEXT DONE" $Q 2>/dev/null; do sleep 3; pgrep -f queue6.sh >/dev/null || grep -q "NEXT DONE" $Q 2>/dev/null || { echo "QUEUE STOPPED"; cat $Q; exit 1; }; done
while pgrep -f final25.sh >/dev/null; do sleep 2; done
$PY - <<'P'
import os,glob
from PIL import Image,ImageFilter
from concurrent.futures import ThreadPoolExecutor
os.makedirs('../human/clips/lovew',exist_ok=True)
def f(p): Image.open(p).resize((324,576)).filter(ImageFilter.GaussianBlur(24)).save(p.replace('/love/','/lovew/'),quality=88)
list(ThreadPoolExecutor(8).map(f,glob.glob('../human/clips/love/*.jpg')))
P
~/.local/share/voice-clean/.venv/bin/python mix42.py
$PY build25.py && $PY build42.py && $PY ~/.claude/skills/onetake/scripts/render.py comp42.html --out raw42.mp4 --width 1080 --height 1920 --fps 30 --shutter 140 --samples-min 5 --samples-max 40 --gap 1.7 --workers 10 > render42.log 2>&1
tail -2 render42.log | cut -c1-200; O="../preview/first 42 seconds.mp4"; ffmpeg -v error -y -i raw42.mp4 -i mix42.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest "$O" && ls -la "$O" && open -R "$O"
