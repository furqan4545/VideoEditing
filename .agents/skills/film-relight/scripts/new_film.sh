#!/bin/bash
# new_film.sh PROJECT_DIR CLIP [START_SECOND] [FRAMES] : start a relit film. Never overwrites a file, so re-running only adds what is missing.
set -euo pipefail; [ $# -ge 2 ] || { echo "usage: new_film.sh PROJECT_DIR CLIP [START_SECOND] [FRAMES, 30 per second of clip]"; exit 1; }
SKILL="$(cd "$(dirname "$0")/.." && pwd)"; P="$1"; mkdir -p "$P/tools"; CLIP="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"
for f in "$SKILL"/template/tools/*; do [ -e "$P/tools/$(basename "$f")" ] || cp "$f" "$P/tools/"; done; chmod +x "$P"/tools/*.sh
[ -e "$P/scene.json" ] || /usr/bin/python3 - "$SKILL/examples/late-night.json" "$P/scene.json" "$CLIP" "${3:-0}" "${4:-530}" <<'PY'
import json, sys
s = json.load(open(sys.argv[1])); s["clip"], s["start"], s["frames"] = sys.argv[3], float(sys.argv[4]), int(sys.argv[5]); json.dump(s, open(sys.argv[2], "w"), indent=2, ensure_ascii=False)
PY
echo "ready: $P"; echo "  1. cd \"$P\" && tools/build.sh   2. tools/grid.py to read places, fill in scene.json   3. tools/build.sh again   4. tools/finish.sh"
