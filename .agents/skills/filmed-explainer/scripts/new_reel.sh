#!/bin/bash
# Start a filmed explainer:   .agents/skills/filmed-explainer/scripts/new_reel.sh downloads/NAME/full /path/IMG_1.MOV /path/IMG_2.MOV ...
# Copies the template (never overwrites your files), makes the paper desk, compiles the eye and finger trackers, prepares the takes.
set -euo pipefail
[ $# -ge 1 ] || { echo "usage: new_reel.sh PROJECT_DIR [TAKE ...]"; exit 1; }
SKILL="$(cd "$(dirname "$0")/.." && pwd -P)"; SKILLS="$(dirname "$SKILL")"; P="$1"; shift; export PATH="$HOME/.local/bin:/opt/homebrew/bin:$PATH"; PY="$HOME/.local/share/onetake/.venv/bin/python"
(cd "$SKILL/template" && find . -type f ! -name '.DS_Store' ! -path '*__pycache__*') | while read -r f; do [ -e "$P/$f" ] || { mkdir -p "$P/$(dirname "$f")"; cp "$SKILL/template/$f" "$P/$f"; }; done
mkdir -p "$P"/{takes,vo,capture,assets,look,out,sound,cover,comp/img}; P="$(cd "$P" && pwd)"
NAME="$(echo "$P" | sed 's#.*downloads/##; s#^/##; s#[/ ]#_#g')"      # frames stay out of iCloud: it leaves "0105 2.jpg" copies when they are rewritten
for d in face clips; do [ -e "$P/comp/$d" ] || { mkdir -p "$HOME/Movies/$NAME/$d"; ln -s "$HOME/Movies/$NAME/$d" "$P/comp/$d"; }; done
FT="$HOME/.local/share/fingertip"; mkdir -p "$FT"
[ -x "$FT/hands" ] || swiftc -O "$SKILLS/talk-and-point/template/tools/hands.swift" -o "$FT/hands" 2>/dev/null || echo "note: could not compile the finger tracker (Xcode command line tools?)"
[ -x "$FT/eyes" ] || swiftc -O "$SKILL/template/tools/eyes.swift" -o "$FT/eyes" 2>/dev/null || echo "note: could not compile the eye tracker"
[ -x "$HOME/.local/share/text-behind/personmask" ] || echo "note: the head cut-out tool is missing: run ./setup.sh"
G="$HOME/.local/share/talkinghead_yap/gust.wav"; if [ ! -f "$G" ]; then S="$HOME/Music/SFX/cloud/sounds/sonniss-gdc-2024/Rescopic Sound - Distinct Whooshes/WHSH_Airy-Whoosh Wind Gust 11_RSCPC_DW.wav"; [ -f "$S" ] || sfx-cloud mount >/dev/null 2>&1 || true; mkdir -p "$(dirname "$G")"; [ -f "$S" ] && cp "$S" "$G" || echo "note: the soft whoosh was not found: run 'sfx-cloud mount' and start again"; fi
[ -f "$P/comp/img/desk.jpg" ] || "$PY" - "$SKILLS/daily-carousels/assets/paper.jpg" "$P/comp/img" <<'PYEOF'
import sys
from PIL import Image, ImageOps
src, out = sys.argv[1:]; q = dict(quality=93, subsampling=0); im = Image.open(src).convert("RGB"); im.save(out + "/paper.jpg", **q)      # one sheet, for the cover
p = im.resize((1080, 1350), Image.LANCZOS); t = Image.new("RGB", (2160, 2700)); t.paste(p, (0, 0)); t.paste(ImageOps.mirror(p), (1080, 0)); t.paste(ImageOps.flip(p), (0, 1350)); t.paste(ImageOps.flip(ImageOps.mirror(p)), (1080, 1350)); t.save(out + "/desk.jpg", **q)      # mirrored, so it repeats without a seam
PYEOF
[ $# -eq 0 ] || "$PY" "$P/tools/takes.py" "$@"
echo "ready: $P"; echo "next: fill in reel.py (FACE from takes/tries.txt), then follow the steps in the skill's SKILL.md"
