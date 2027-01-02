#!/bin/zsh
# 9. Cues -> mix -> film at 2x -> 1080x1920 with sound -> checks -> ~/Downloads/<NAME>/.    finish.sh v1        (a 75 s reel: about 6 minutes; a draft: SCALE=1 tools/finish.sh draft)
set -e; cd "${0:A:h}/.."; V=${1:-v1}; PY=~/.local/share/onetake/.venv/bin/python; EP=~/.local/share/earshot/.venv/bin/python; mkdir -p out
NAME=$($PY -B -c "import reel; print(reel.NAME)"); D=~/Downloads/$NAME
$PY tools/events.py; $EP -B sound/mix.py
$PY ~/.claude/skills/onetake/scripts/render.py comp/comp.html --out out/${V}_raw.mp4 --width 1080 --height 1920 --scale ${SCALE:-2} --fps 30 --shutter 0 --workers 8
ffmpeg -v error -y -i out/${V}_raw.mp4 -vf "scale=1080:1920:flags=lanczos,format=yuv420p" -c:v libx264 -preset medium -crf 15 -an out/${V}_silent.mp4
ffmpeg -v error -y -i out/${V}_silent.mp4 -i sound/mix.wav -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart out/$V.mp4
ffmpeg -v error -y -i out/${V}_silent.mp4 -i sound/mix_nomusic.wav -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart out/${V}_no_music.mp4
ffmpeg -v error -y -i out/$V.mp4 -c:v libx264 -crf 23 -maxrate 2400k -bufsize 4800k -pix_fmt yuv420p -c:a copy -movflags +faststart out/${V}_phone.mp4
$PY tools/check.py out/$V.mp4; $PY tools/igcheck.py out/$V.mp4 look/ig
mkdir -p $D; cp out/$V.mp4 $D/${NAME}_$V.mp4; cp out/${V}_no_music.mp4 $D/${NAME}_${V}_no_music.mp4; for f in cover/cover.png description.txt; do [ -f $f ] && cp $f $D/; done
echo "in $D (phone copy: out/${V}_phone.mp4). Look at look/ig*.jpg, then send the video and the cover, and open the folder."
