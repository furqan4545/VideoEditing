#!/bin/zsh
# The finished film: render.sh <film folder> <out.mp4> [voice or music file]
export PRODUCER_RESTRICT_PAGE_NETWORK=true PRODUCER_NON_PUBLIC_CIDRS='0.0.0.0/0,::/0' DO_NOT_TRACK=1 HYPERFRAMES_SKIP_SKILLS=1 HYPERFRAMES_NO_UPDATE_CHECK=1
[ -n "$2" ] || { echo "render.sh <film folder> <out.mp4> [sound file]"; exit 1; }
T="${2%.mp4}.silent.mp4"
hyperframes render "$1" -o "$T" --fps 30 --crf 17 --sdr | tail -2 || exit 1
# Small enough to send, and never without the voice: the drawing itself has no sound.
if [ -n "$3" ]; then ffmpeg -v error -y -i "$T" -i "$3" -map 0:v -map 1:a -c:v libx264 -preset fast -b:v 7000k -maxrate 9000k -bufsize 14000k -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart "$2"
else ffmpeg -v error -y -i "$T" -c:v libx264 -preset fast -b:v 7000k -maxrate 9000k -bufsize 14000k -pix_fmt yuv420p -movflags +faststart "$2"; echo "NO SOUND in $2"; fi
rm -f "$T"; ffprobe -v error -show_entries stream=codec_type,duration -of csv=p=0 "$2"; ls -la "$2" | awk '{print $5, $9}'
