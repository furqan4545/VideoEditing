#!/bin/bash
# new_film.sh downloads/NAME   a new project in the look of the gift reels. Runs again without overwriting anything
set -e; [ -z "$1" ] && { echo "new_film.sh downloads/NAME"; exit 1; }
K="$(cd "$(dirname "$0")/.." && pwd)"; A=~/Movies/3d-explainer-assets; [ -d "$A/blender-home" ] || "$K/scripts/setup_assets.sh"
mkdir -p "$1"; cd "$1"; P="$PWD"; cp -Rn "$K/kit/" . 2>/dev/null || true; mkdir -p human/{out,clips,jobs} audio preview sound
for d in blender-home hdri models; do [ -e human/$d ] || ln -s "$A/$d" human/$d; done; [ -e human/tex ] || cp -cR "$A/tex" human/tex; [ -e sound/lib ] || ln -s "$A/sound" sound/lib
cp -n ~/.claude/skills/onetake/lib/motion.js film/img/ 2>/dev/null || true; for f in "$A"/img/*; do [ -e "film/img/$(basename "$f")" ] || cp -cR "$f" film/img/; done
[ -f script.md ] || printf '# %s\n\nOpening text, 0.0 to 3.0 s: \n\n| # | Key | Script | Picture (one scene, one action) | Point it is entered through | Point it is left through |\n|---|---|---|---|---|---|\n' "$(basename "$P")" > script.md
echo "ready: $P"; echo "next: SKILL.md, step 1 (script), then voice/lines.py and voice/parts/"
