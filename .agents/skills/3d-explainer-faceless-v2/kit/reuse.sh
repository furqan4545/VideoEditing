#!/bin/bash
# reuse.sh NAME...   take a finished scene of an older film (see references/objects.md, "finished scenes"): links its pictures and its pixel track
cd "$(dirname "$0")/human"; A=~/Movies/3d-explainer-assets/clips; mkdir -p clips out
for n in "$@"; do [ -d "$A/$n" ] || { echo "no finished scene called $n. There are: $(ls $A | tr '\n' ' ')"; exit 1; }; ln -sfn "$A/$n" "clips/$n"; [ -f "$A/_json/$n.json" ] && cp "$A/_json/$n.json" out/; echo "$n: $(ls $A/$n | wc -l | tr -d ' ') pictures$([ -f out/$n.json ] && echo ', keys '$(python3 -c "import json;j=json.load(open('out/$n.json'));v=j.get('0',j);print(list(v)[:6])" 2>/dev/null))"; done
