# The one settings file. Every tool reads it. The values shown are the Shopify reel's: replace them.
NAME = "my_reel"                       # ~/Downloads/<NAME>/ gets the finished files

# His filmed lines, in the order they are said. a / b = first and last sound of the LAST full try, in seconds of the raw take
# (tools/takes.py lists every try). finger: the side of the FRAME his pointing finger is on, "left" / "right", or None.
# cut: True when something real stands behind his head. last: stop on this face frame (before a blink or a look away).
FACE = [
    dict(id="h1", take="IMG_6124", a=1.03, b=4.90, finger=None, cut=True),
    dict(id="h2", take="IMG_6125", a=0.62, b=3.25, finger="left"),
    dict(id="c1", take="IMG_6126", a=0.82, b=3.50, finger="right"),
    dict(id="c2", take="IMG_6126", a=10.50, b=13.15, cut=True),
    dict(id="c3", take="IMG_6126", a=19.20, b=20.98, last=50),
]
# His AI Studio voice for the middle: vo/p1.txt, vo/p2.txt ... (3 or 4 script lines each), and the take you picked for each.
AI = dict(p1=1)
# The order everything is heard in.
ORDER = ["h1", "h2", "p1", "c1", "c2", "c3"]

# Captions, one entry per script line (index = line number, entry 0 stays None), each line cut into short chunks.
# {spoken|y:shown} = yellow, g: = green. Write what is SAID, also when it differs from the script.
LINES = [
    None,
    ["Shopify sells", "online stores,", "so why does it", "give away", "business names", "{for|y:for} {free?|y:free?}"],
]
PROMPT = "Shopify, Maya"               # names and odd words Whisper should expect
TITLE = "Why is Shopify giving this away? 🤔"    # white title over the hook

MUSIC = "~/Desktop/MY VIDEO EDITING STUFF/Ali_BG_MUSIC/Girlfriends - New Computers.mp3"
MUSIC_LOOP = True                      # True: a loop file, repeated without a gap. False: a whole song, used once from MUSIC_FROM
MUSIC_FROM = 0.0
MUSIC_UNDER = 16.0                     # LU under the voice
