#!/bin/zsh
# 3. His AI Studio voice (Drama 3 clone, 4 takes per part, word check, studio finish) for vo/p1.txt, vo/p2.txt ... One heavy model at a time;
#    a few minutes per part, so run it in the background. Then pick a take per part (vo/pN/report.txt + earshot) and put it in AI in reel.py.
cd "${0:A:h}/../vo"; PY=~/.local/share/onetake/.venv/bin/python
for f in p*.txt(N); do p=${f:r}; [ -d $p/final ] && { echo "$p: already made"; continue; }; echo "=== $p $(date +%T)"; $PY ~/.claude/skills/voicestudio/scripts/make_voice.py $f $p --takes 4; done
