#!/bin/bash
# sheet.sh wide|tall t1 t2 ... : stills at these film seconds, on one sheet
cd "$(dirname "$0")/.."; f=$1; shift; rm -f look/${f}_*.png; "$HOME/.local/share/film-depth/.venv/bin/python" tools/render.py still "$f" "$@" 2>&1 | tail -4
if [ "$f" = wide ]; then c=2; w=960; else c=4; w=480; fi
ffmpeg -v error -y -pattern_type glob -i "look/${f}_*.png" -vf "scale=$w:-2,tile=${c}x$(( ($# + c - 1) / c ))" -frames:v 1 "look/sheet_$f.png"; echo "look/sheet_$f.png"
