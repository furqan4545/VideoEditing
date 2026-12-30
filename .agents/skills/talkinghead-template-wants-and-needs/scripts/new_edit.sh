#!/bin/bash
# Start a talking-head edit in the Wants & Needs template:   new_edit.sh downloads/NAME /path/TAKE.MOV
# Take -> SDR, sound -> his AI Studio finish, every try transcribed. Then fill cut/lines.py. Never overwrites your files.
set -euo pipefail
[ $# -ge 2 ] || { echo "usage: new_edit.sh PROJECT_DIR TAKE"; exit 1; }
SKILL="$(cd "$(dirname "$0")/.." && pwd)"; ALL="$SKILL/.."; P="$1"; TAKE="$2"; export PATH="$HOME/.local/bin:/opt/homebrew/bin:$PATH"; PY="$HOME/.local/share/onetake/.venv/bin/python"
mkdir -p "$P"/{audio,sdr,film,cut,out,look,visuals}
[ -e "$P/cut/lines.py" ] || cp "$SKILL/template/cut/lines.py" "$P/cut/lines.py"
for f in takes build words restarts; do [ -e "$P/cut/$f.py" ] || cp "$ALL/talkinghead_yap_v1/template/cut/$f.py" "$P/cut/$f.py"; done
NAME="$(echo "$P" | sed 's#.*downloads/##; s#/#_#g')"; FR="$HOME/Movies/$NAME/frames"; mkdir -p "$FR"; [ -e "$P/film/frames" ] || ln -s "$FR" "$P/film/frames"    # frames stay out of iCloud
KIT="$HOME/.local/share/wants-and-needs"; mkdir -p "$KIT"
[ -x "$KIT/face" ] && [ "$KIT/face" -nt "$SKILL/scripts/face.swift" ] || swiftc -O "$SKILL/scripts/face.swift" -o "$KIT/face" 2>/dev/null || { echo "could not compile face.swift: install Xcode's command line tools"; exit 1; }
[ -f "$KIT/ProximaNova-Semibold.ttf" ] || echo "note: $KIT/ProximaNova-Semibold.ttf is missing, captions fall back to TikTok Sans (close, not identical)"
if [ ! -f "$P/sdr/take.mov" ]; then
  TR=$(ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer -of csv=p=0 "$TAKE" | tr -d ',')
  if [ "$TR" = arib-std-b67 ] || [ "$TR" = smpte2084 ]; then avconvert --source "$TAKE" --output "$P/sdr/take.mov" --preset PresetHighestQuality >/dev/null; else cp -c "$TAKE" "$P/sdr/take.mov" 2>/dev/null || cp "$TAKE" "$P/sdr/take.mov"; fi
fi
[ -f "$P/audio/take.wav" ] || ffmpeg -v error -y -i "$P/sdr/take.mov" -vn -ac 1 -ar 48000 "$P/audio/take.wav"
[ -f "$P/audio/take_studio.wav" ] || "$PY" "$ALL/voicestudio/scripts/ai_studio_voice.py" "$P/audio/take.wav" "$P/audio/take_studio.wav" | tee "$P/audio/studio.txt"     # his raw mic never goes in unfinished
[ -f "$P/cut/takes.txt" ] || "$PY" "$P/cut/takes.py"
[ -e "$P/visuals.json" ] || echo '[]' > "$P/visuals.json"
echo "ready: $P   next: put his last full try of every line into $P/cut/lines.py"
