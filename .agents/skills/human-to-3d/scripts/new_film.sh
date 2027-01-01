#!/bin/bash
# new_film.sh PROJECT_DIR CLIP [NAME] [--flip] : start a human-to-3D film. --flip for the front camera (its clips are mirrored).
# Work outside iCloud (~/Movies/...): a clip becomes about 40 MB of frames a second. Never overwrites a file; run it again for a second clip.
set -euo pipefail; export PATH="$HOME/.local/bin:/opt/homebrew/bin:$PATH"; FLIP=""; A=(); for x in "$@"; do [ "$x" = --flip ] && FLIP=--flip || A+=("$x"); done
[ ${#A[@]} -ge 2 ] || { echo "usage: new_film.sh ~/Movies/NAME CLIP.MOV [me] [--flip]"; exit 1; }
SKILL="$(cd "$(dirname "$0")/.." && pwd)"; F3="$SKILL/../film3d"; P="${A[0]}"; CLIP="$(cd "$(dirname "${A[1]}")" && pwd)/$(basename "${A[1]}")"; N="${A[2]:-me}"; PY="$HOME/.local/share/onetake/.venv/bin/python"
[ -x "$PY" ] && [ -x "$HOME/.local/share/film-depth/.venv/bin/python" ] || { echo "tools missing on this Mac: run ./setup.sh in the repo"; exit 1; }
mkdir -p "$P"/{film/vendor,film/fonts,film/img,film/objects,tools,look,out,sound}; put() { [ -e "$2" ] || cp "$1" "$2"; }
for f in comp.html handoff.js glowcap.js stage.js; do put "$SKILL/kit/$f" "$P/film/$f"; done; put "$SKILL/kit/story.template.js" "$P/film/story.js"; for f in "$SKILL"/kit/objects/*.json; do put "$f" "$P/film/objects/$(basename "$f")"; done
put "$F3/kit/film.js" "$P/film/film.js"; "$F3/scripts/build_three.sh" >/dev/null; put "$HOME/.cache/film3d/three.film.js" "$P/film/vendor/three.film.js"; OT="$HOME/.claude/skills/onetake"; [ -d "$OT" ] || OT="$SKILL/../onetake"; put "$OT/lib/motion.js" "$P/film/motion.js"; put /System/Library/Fonts/SFNS.ttf "$P/film/fonts/SFNS.ttf"
[ -e "$P/film/lib" ] || ln -s "$HOME/Movies/film3d-assets" "$P/film/lib"; [ -d "$HOME/Movies/film3d-assets/glb" ] || echo "no 3D models yet: run $F3/scripts/assets.py base (about 550 MB, once per Mac)"
[ -e "$P/film/timing.js" ] || echo "window.TIMING = { dur: 0, lines: {}, words: [] };   // words: ['Here', start, end, 'line'] in seconds of the film" > "$P/film/timing.js"
for f in "$SKILL"/tools/*; do put "$f" "$P/tools/$(basename "$f")"; done; for f in vstills.py still.py dbg.py; do put "$F3/tools/$f" "$P/tools/$f"; done; chmod +x "$P"/tools/*.sh 2>/dev/null || true
EY="$HOME/.local/share/fingertip/eyes"; SRC="$SKILL/../filmed-explainer/template/tools/eyes.swift"; [ -x "$EY" ] || { mkdir -p "$(dirname "$EY")"; [ -e "$SRC" ] && swiftc -O -suppress-warnings "$SRC" -o "$EY" || echo "no eye tracker: his distance will be a guess"; }
cd "$P"; [ -e "film/clips/$N/clip.json" ] || "$PY" tools/clip.py "$CLIP" "$N" $FLIP 2>&1 | grep -v -E "objc|avconvert"
echo "ready: $P"; echo "  next: choose the join frame:  cd \"$P\" && \"$PY\" tools/strip.py $N      (then SKILL.md, step 2)"
