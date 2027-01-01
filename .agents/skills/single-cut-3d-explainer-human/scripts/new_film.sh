#!/bin/bash
# new_film.sh PROJECT_DIR HOOK_CLIP [--flip] : start a single-cut explainer. --flip for the front camera. Never overwrites a file.
set -euo pipefail; [ $# -ge 2 ] || { echo "usage: new_film.sh ~/Movies/NAME HOOK.MOV [--flip]"; exit 1; }
S="$(cd "$(dirname "$0")/.." && pwd)"; H3="$S/../human-to-3d"; P="$1"; CLIP="$2"; shift 2; [ -d "$H3" ] || { echo "human-to-3d is missing next to this skill"; exit 1; }
mkdir -p "$P"/{film/steps,film/fonts,film/rec,film/img,tools,sound,look,out}; put() { [ -e "$2" ] || cp "$1" "$2"; }
put "$S/kit/comp.html" "$P/film/comp.html"; put "$S/kit/story.template.js" "$P/film/story.js"; put "$S/kit/config.template.js" "$P/film/config.js"; put "$S/kit/zoom.js" "$P/film/zoom.js"; put "$S/kit/steps/s1.js" "$P/film/steps/s1.js"
for f in "$S"/tools/*; do put "$f" "$P/tools/$(basename "$f")"; done; chmod +x "$P"/tools/*.sh
# Google's own font (SIL Open Font License), for the parts of Google pages that are set again larger
for n in "GoogleSans:Google+Sans:wght@400..700" "GoogleSansText:Google+Sans+Text:wght@400;500;700"; do f="$P/film/fonts/${n%%:*}.ttf"; [ -e "$f" ] || { u="$(curl -fsS -m 15 "https://fonts.googleapis.com/css2?family=${n#*:}" 2>/dev/null | grep -o 'https://[^)]*\.ttf' | head -1 || true)"; [ -n "$u" ] && curl -fsS -m 40 -o "$f" "$u" || echo "no ${n%%:*}: the Mac font stands in"; }; done
"$H3/scripts/new_film.sh" "$P" "$CLIP" me "$@"
echo "then: film/config.js (times), film/steps/ (the doors)   -> SKILL.md, step 2"
