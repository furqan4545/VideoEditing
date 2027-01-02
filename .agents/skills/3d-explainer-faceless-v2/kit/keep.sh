#!/bin/bash
# keep.sh NAME...   when a film is approved: put its new scenes into the shared home, so the next film can reuse them (pictures, pixel track, script)
cd "$(dirname "$0")/human"; A=~/Movies/3d-explainer-assets; K="$HOME/.claude/skills/3d-explainer-faceless-v2/kit/human"
for n in "$@"; do [ -L "clips/$n" ] && continue; [ -e "$A/clips/$n" ] && { echo "$n is there already, give it another name"; continue; }; cp -cR "clips/$n" "$A/clips/$n"; [ -f "out/$n.json" ] && cp "out/$n.json" "$A/clips/_json/"; [ -f "$n.py" ] && [ ! -e "$K/$n.py" ] && cp "$n.py" "$K/$n.py"; echo "kept $n"; done; cp -n tex/*.png "$A/tex/" 2>/dev/null; echo "add a line per scene to references/objects.md"
