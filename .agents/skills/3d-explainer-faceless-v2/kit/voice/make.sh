#!/bin/bash
# his cloned voice: 4 takes of every part, one after another (one heavy model at a time). TAKES=2 voice/make.sh for a quick try
cd "$(dirname "$0")/parts"; M="$HOME/.claude/skills/voicestudio/scripts/make_voice.py"; S="$HOME/.claude/skills/voicestudio/scripts/studio_voice.sh"
for f in *.txt; do p=${f%.txt}; echo "== $p $(date +%T)"; python3 "$M" "$f" "$p" --takes ${TAKES:-4}; mkdir -p "$p/final"; for t in "$p"/takes/take*.wav; do i=$(basename "$t" .wav); [ -e "$p/final/${i}_studio.wav" ] || "$S" "$t" "$p/final/${i}_studio.wav" >/dev/null 2>&1; done; done; echo "ALL DONE $(date +%T)"
