#!/bin/bash
# finish.sh TITLE : sound, final render (about 20 s for 14 s of film), a look at both joins, then out/TITLE.mp4 and a copy in ~/Downloads/TITLE/
set -euo pipefail; cd "$(dirname "$0")/.."; export PATH="$HOME/.local/bin:$PATH"; T="${1:?usage: tools/finish.sh TITLE}"; PY="$HOME/.local/share/onetake/.venv/bin/python"; node --check film/story.js; S=(); [ -e sound/mix.json ] && { "$PY" tools/mix.py 2>&1 | grep -v objc; S=(--sfx sound/mix.wav); }
"$PY" tools/render_gpu.py film/comp.html --out "out/$T.mp4" ${S[@]+"${S[@]}"} --samples-min 8 --samples-max 28 2>&1 | grep -v objc | tail -2; "$PY" tools/joins.py "out/$T.mp4" 2>&1 | grep -v objc || echo "a join jumps: fix it before you send the film"
mkdir -p "$HOME/Downloads/$T" && cp "out/$T.mp4" "$HOME/Downloads/$T/" && echo "sent to ~/Downloads/$T/$T.mp4"
