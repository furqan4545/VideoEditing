---
name: talkinghead-template-wants-and-needs
description: Ali's fixed template for talking-head videos, called "Talkinghead template wants and needs" (Robert McKeaveney's reel Dg6x99WzwX5, 31 Dec 2026, "so we dont change template"). Use it for EVERY edit of Ali talking to the camera (reel, short, TikTok, hook, closer, opinion, tip) without asking for a style, unless he names another one. Eyes on one line in the upper third, 1-3 lowercase words at a time in white with a black outline straight under the chin, pictures only above the head or under the words, nothing at the edges, under the buttons or on the description. Ships the exact numbers, the caption maker, the framing by face tracking, the renderer and a check picture with the template drawn on top. Also use it when he says "wants and needs", "the talking head template", "same captions", or asks where captions, text or pictures go on a talking video.
---

# Talkinghead template wants and needs

**One template, never changed.** Source: [the reel](https://www.instagram.com/reel/Dg6x99WzwX5/) (24 s, 689K likes), measured on its frames.
All numbers live in `template.json` and every script reads them. Do not restyle, move or resize anything for one video. `reference/template.png` shows it.

## His four rules (in our words)

1. **Eyes:** on a line about a third of the way down the screen, not up near the top.
2. **Words:** right under the chin, never low on the screen.
3. **Pictures:** in the gap above the head or in the box under the words, never out at the edges.
4. **Buttons and description:** nothing goes under them, so the right side and the bottom stay empty.

Why: every element gets its own space, so nothing covers anything and the video looks professional.

## The numbers (1080 x 1920)

| Thing | Where |
|---|---|
| Eyes | y 668 (band 618-718), centred. His head: eyes 110 px apart, chin near y 895, so the head is about a quarter of the height |
| Words | centred on x 540, baseline y 1073, inside x 140-920, y 979-1120 |
| Picture above the head | x 286-793, y 224-415 (wide: x 163-917) |
| Picture under the words | x 286-793, y 1156-1483 (wide: x 163-917, down to y 1587) |
| Never | above y 210, below y 1600, left of x 150, right of x 930 (the buttons start at y 900) |

The coloured bars and dashed boxes in his reel are drawings to explain the template. They never go in a video: no box behind the words.

## The captions

- **Proxima Nova Semibold 72 px, white, 7 px black outline with round corners.** No shadow, box, colour word or emoji. Matched on his pixels.
- **1-3 words, one line, 17 letters at most**, all lowercase, no punctuation. `I`, names and acronyms keep capitals (Claude, ChatGPT, AI).
- Written the way he says it ("wanna learn"). Every spoken word is shown, in order.
- **Hard swap on the word.** No fade, pop or slide, and no empty gap: a caption stays until the next one.
- Break where he breathes, and before and / or / because / the / your. A punch word may stand alone ("instead", "template").
- One place for the whole video. They do not follow him and do not zoom.
- His reel swaps 33 captions in 20 s, about one every 0.6 s. His list with times stays on this Mac (his words, not in git): `downloads/Instagram-Dg6x99WzwX5/captions_reference.txt`.

## The edit

- One hard cut per sentence. The picture cuts and the first caption of the sentence swaps on the same frame, just before the first word.
- Pictures appear with a hard cut on the word that names them and leave when he moves on. One picture in one place at a time.
- Steady camera. The only movement is Ali's slow zoom (1.00 to 1.03) round his eyes, so the eye line never moves.
- Voice first: -14 LUFS, music about 15 LU under it, no sound effects unless he asks.

## Make one

```bash
SK=.agents/skills/talkinghead-template-wants-and-needs/scripts
$SK/new_edit.sh downloads/NAME /path/TAKE.MOV          # SDR, his AI Studio voice finish (must print under 2 dB), every try written out
cd downloads/NAME; PY=~/.local/share/onetake/.venv/bin/python; SK=../../$SK        # one more ../ per extra folder
# fill cut/lines.py: his LAST complete try of every line (cut/takes.txt)
$PY cut/build.py && $PY cut/words.py && $PY cut/build.py --words && $PY cut/restarts.py      # all pauses over 0.2 s must be 0
$PY $SK/captions.py                                     # writes captions.txt: read it, fix the breaks by hand, run it again
# visuals.json: [{"src": "visuals/a.png", "zone": "bottom", "from": "a website", "to": "and it's"}]     words he says, or seconds
$PY $SK/render.py out/NAME_v1.mp4 [--music SONG --from SEC]      # 12 s of video in about 5 s
```

Then open `look/sheet.jpg`: the finished frames with the template on top (eyes in the green, nothing in the red). Ali's own rules still count: script through
`reel-script`, sharp captures (2x), no borders on pictures, no text cut at a picture's edge, video + cover + raw / finished voice clip in the delivery.

**Another tool or a film with a talking part:** `captions.py --words W.json --out DIR` writes the same captions as PNGs with their times
(`captions.json`; each PNG is 1080 px wide and sits at y 990). Lay them over; never redraw the captions in CSS.

## How the take must be filmed

Vertical, on a tripod at eye height, sitting, **the phone 1.5 to 2 times further away than Ali's usual selfie distance**: wall above the head, chest and
hands in the picture. Send him `reference/template.png` when he is about to film.

His old takes are too close (head 1.7 to 2.1 times the template's), and a head cannot be made smaller afterwards. `render.py` sees that and keeps everything else:

| Take | What render.py does |
|---|---|
| Far enough | The exact template |
| Close, chest visible (seated at the desk) | Eyes on the line, words straight under the chin, every picture right under the words |
| Arm's length | Same, words lower. A `top` picture shows the whole take for that line (flat logos only); any other picture must be an upright 1080x1920 capture that fills the screen |

It prints which one it used and how much further away the phone should be: pass that on to Ali every time.

## Files

`template.json` numbers · `scripts/new_edit.sh` start · `scripts/captions.py` words to captions · `scripts/render.py` framing, pictures, sound, check picture ·
`scripts/face.swift` eyes and chin (Apple Vision) · `template/cut/lines.py` the cut. The cutting scripts come from `talkinghead_yap_v1`, the voice finish from `voicestudio`,
the word matching from `tiktok-caption`.

Proxima Nova is a paid font: it stays on this Mac in `~/.local/share/wants-and-needs/`, never in git. Without it the captions use TikTok Sans (free, `fonts/OFL.txt`), which is close but not the same.
