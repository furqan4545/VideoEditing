#!/bin/bash
# Start a talkinghead_yap_v1 reel:   .agents/skills/talkinghead_yap_v1/scripts/new_reel.sh downloads/reelN/full /path/TAKE.MOV
# Copies the template (never overwrites your files), brings in the take, his font, paper, the soft whoosh, and compiles the eye tracker.
set -euo pipefail
[ $# -ge 1 ] || { echo "usage: new_reel.sh PROJECT_DIR [TAKE]"; exit 1; }
SKILL="$(cd "$(dirname "$0")/.." && pwd)"; P="$1"; TAKE="${2:-}"; export PATH="$HOME/.local/bin:/opt/homebrew/bin:$PATH"; PY="$HOME/.local/share/onetake/.venv/bin/python"
(cd "$SKILL/template" && find . -type f) | while read -r f; do [ -e "$P/$f" ] || { mkdir -p "$P/$(dirname "$f")"; cp "$SKILL/template/$f" "$P/$f"; }; done
mkdir -p "$P"/{audio,sdr,film/img,out,look,sound}
NAME="$(echo "$P" | sed 's#.*downloads/##; s#/#_#g')"; FR="$HOME/Movies/$NAME/frames"; mkdir -p "$FR"; [ -e "$P/film/frames" ] || ln -s "$FR" "$P/film/frames"        # frames stay out of iCloud
KIT="$HOME/.local/share/talkinghead_yap"; mkdir -p "$KIT"
if [ ! -f "$KIT/AliHand.ttf" ]; then for f in "$HOME/Downloads/reel43_i_made_my_font/demo_Ali.ttf" "$HOME/Downloads/demo_Ali.ttf"; do [ -f "$f" ] && cp "$f" "$KIT/AliHand.ttf" && break; done; fi
if [ ! -f "$KIT/gust.wav" ]; then G="$HOME/Music/SFX/cloud/sounds/sonniss-gdc-2024/Rescopic Sound - Distinct Whooshes/WHSH_Airy-Whoosh Wind Gust 11_RSCPC_DW.wav"; [ -f "$G" ] || sfx-cloud mount >/dev/null 2>&1 || true; [ -f "$G" ] && cp "$G" "$KIT/gust.wav"; fi
[ -f "$KIT/AliHand.ttf" ] && cp -n "$KIT/AliHand.ttf" "$P/film/img/AliHand.ttf" || echo "note: his font (demo_Ali.ttf) was not found: put it at $KIT/AliHand.ttf (never in git)"
[ -f "$KIT/gust.wav" ] || echo "note: the soft whoosh was not found: run 'sfx-cloud mount' and start again"
cp -n /System/Library/Fonts/SFNS.ttf "$P/film/img/SFNS.ttf" || true
[ -f "$P/film/img/black.jpg" ] || (cd "$P" && "$PY" tools/gen_paper.py film/img/black.jpg black 46 && "$PY" tools/gen_paper.py film/img/paper.jpg cream 35) >/dev/null
[ -x "$P/tools/eyes" ] || swiftc -O "$P/tools/eyes.swift" -o "$P/tools/eyes" 2>/dev/null || echo "note: could not compile tools/eyes (Xcode command line tools?)"
if [ -n "$TAKE" ] && [ ! -f "$P/sdr/take.mov" ]; then
  TR=$(ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer -of csv=p=0 "$TAKE" | tr -d ',')
  if [ "$TR" = arib-std-b67 ] || [ "$TR" = smpte2084 ]; then avconvert --source "$TAKE" --output "$P/sdr/take.mov" --preset PresetHighestQuality >/dev/null; else cp -c "$TAKE" "$P/sdr/take.mov" 2>/dev/null || cp "$TAKE" "$P/sdr/take.mov"; fi
  ffmpeg -v error -y -i "$P/sdr/take.mov" -vn -ac 1 -ar 48000 "$P/audio/take.wav"
fi
echo "ready: $P"; echo "next: cd $P && \$PY tools/studio.py   (PY=$PY)  then  \$PY cut/takes.py  and fill cut/lines.py"
