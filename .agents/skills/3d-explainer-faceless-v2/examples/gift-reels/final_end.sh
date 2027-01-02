#!/bin/bash
# new last 3 seconds for both reels, joined to what is already rendered
cd "$(dirname "$0")"; PY=~/.local/share/onetake/.venv/bin/python; VC=~/.local/share/voice-clean/.venv/bin/python; R=~/.claude/skills/onetake/scripts/render.py
$PY build_end.py; $VC mix75e.py; $VC mix_triale.py
for n in 1 2; do $PY $R end$n.html --out rawend$n.mp4 --width 1080 --height 1920 --fps 30 --shutter 140 --samples-min 5 --samples-max 40 --gap 1.7 --workers 10 > renderend$n.log 2>&1 || { echo "render $n failed"; tail -3 renderend$n.log; exit 1; }; done
X="-c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest"; P=../preview
ffmpeg -v error -y -i raw42.mp4 -i raw75t.mp4 -i rawend1.mp4 -i mix75e.wav -filter_complex "[0:v]trim=end_frame=1251,setpts=PTS-STARTPTS[a];[1:v]trim=end_frame=909,setpts=PTS-STARTPTS[b];[2:v]setpts=PTS-STARTPTS[c];[a][b][c]concat=n=3:v=1[v]" -map "[v]" -map 3:a $X "$P/reel 1 v2.mp4"
ffmpeg -v error -y -i raw_trial.mp4 -i rawend2.mp4 -i mix_triale.wav -filter_complex "[0:v]trim=end_frame=1923,setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1[v]" -map "[v]" -map 2:a $X "$P/trial reel v2.mp4"
for f in "reel 1 v2:2850k" "trial reel v2:3150k"; do n="${f%%:*}"; ffmpeg -v error -y -i "$P/$n.mp4" -c:v libx264 -preset fast -b:v ${f##*:} -maxrate 5500k -bufsize 8000k -pix_fmt yuv420p -c:a copy -movflags +faststart "$P/$n - phone.mp4"; ffprobe -v error -show_entries stream=codec_type,width,height,duration -of csv=p=0 "$P/$n.mp4"; done; ls -la $P/*v2*
