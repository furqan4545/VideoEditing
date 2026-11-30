# THE CUT: one entry per spoken line, his LAST complete try, in take seconds (python cut/takes.py prints every try).
#   (id, [(start, end), ...], what he says)     two segments = a pause inside the line is closed there
LINES = [
 # ("L1", [(29.93, 35.12)], "Someone open-sourced a tool that reverse engineers any competitor's ads from just one link."),
]
SPEED = 1.10            # his voice, pitch kept
GAP = 0.155             # between two lines, speech edge to speech edge (rule: no pause over 0.2 s anywhere)
COVERED = set()         # lines where nothing of him is on screen (he reads off camera): no morph is made next to them
MATTE = ["L1"]          # lines that need his cut-out (words or cards behind his head)
CLEAN = None            # (line id, frame) where his hands are down: the shirt that carries on below a landscape take. None = found by itself
def patch(full, sr):    # last-resort fixes on the source audio (never to change what he means; tell him every one)
    return full
