# shared by every tool: works from the project folder, reads reel.py
import os, sys, subprocess, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent; os.chdir(ROOT); sys.path.insert(0, str(ROOT)); sys.dont_write_bytecode = True
import reel
SR, HIS, AI_SPEED, GAP = 48000, 1.10, 1.15, .15          # his takes 1.10x, his AI voice 1.15x, pause between pieces
LATE = .005                                              # the studio chain comes out 5 ms late
PRE, POST = .5, .8                                       # seconds of picture kept before / after each filmed line
SK = pathlib.Path(os.path.expanduser("~/.claude/skills"))
def sh(*c, **k): return subprocess.run([str(x) for x in c], check=True, **k)
def ff(*c): sh("ffmpeg", "-nostdin", "-v", "error", "-y", *c)
def f0(i):                                               # source second of face frame 1
    f = reel.FACE[i]; return max(0.0, f["a"] - f.get("pre", 0.0 if i == 0 else PRE))
def f1(i): f = reel.FACE[i]; return f["b"] + f.get("post", POST)
