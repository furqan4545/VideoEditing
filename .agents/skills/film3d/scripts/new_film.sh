#!/bin/bash
# Start a 3D film:  .agents/skills/film3d/scripts/new_film.sh downloads/reelN/film
# Makes film/ (engine, shared models, a demo film), tools/ (stills, captions, render, checks), look/, out/, sound/.
# Never overwrites a file, so re-running it only adds what is missing.
set -euo pipefail
[ $# -ge 1 ] || { echo "usage: new_film.sh PROJECT_DIR"; exit 1; }
SKILL="$(cd "$(dirname "$0")/.." && pwd)"; P="$1"; export PATH="$HOME/.local/bin:/opt/homebrew/bin:$PATH"; LIB="$HOME/Movies/film3d-assets"
mkdir -p "$P"/{film/sets,film/fonts,film/img,film/footage,film/vendor,tools,look,out,sound,audio}
put() { [ -e "$2" ] || cp "$1" "$2"; }
for f in film.js comp.html view.html; do put "$SKILL/kit/$f" "$P/film/$f"; done
put "$SKILL/kit/common.js" "$P/film/sets/common.js"; put "$SKILL/kit/demo.js" "$P/film/sets/demo.js"; put "$SKILL/kit/sets.index.js" "$P/film/sets/index.js"; put "$SKILL/kit/timing.template.js" "$P/film/timing.js"
put "$SKILL/../simple-storytell-caption/story_caption.js" "$P/film/story_caption.js"
OT="$HOME/.claude/skills/onetake"; [ -d "$OT" ] || OT="$SKILL/../onetake"; put "$OT/lib/motion.js" "$P/film/motion.js"
for f in "$SKILL"/tools/*; do put "$f" "$P/tools/$(basename "$f")"; done; chmod +x "$P"/tools/*.sh
"$SKILL/scripts/build_three.sh" >/dev/null; put "$HOME/.cache/film3d/three.film.js" "$P/film/vendor/three.film.js"
put /System/Library/Fonts/SFNS.ttf "$P/film/fonts/SFNS.ttf"
[ -d "$LIB/glb" ] || echo "no asset library yet: run  $SKILL/scripts/assets.py base   (about 550 MB, once per Mac)"
[ -e "$P/film/lib" ] || ln -s "$LIB" "$P/film/lib"
echo "ready: $P"
echo "  look at the demo:  cd \"$P\" && ~/.local/share/onetake/.venv/bin/python tools/vstills.py film/comp.html look/demo.jpg 0.4,1.5,2.6,3.0,3.4,4.5,5.6 7 280"
