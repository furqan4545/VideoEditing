---
name: talkinghead_yap_v1
description: Ali's "talkinghead_yap_v1" reel format (reel 50, 30 Nov 2026, "the editing is banger" / "lovely"). One talking take on camera, landscape or vertical, turned into a creator-style vertical reel - he sits low in the frame with free wall above his head, his handwriting captions swap two or three words at a time on his chest, big cream words land over and behind his head, real screenshots and posts pop round him, real pages run as cards with their own camera, short collage scenes open on black or white paper with his small window inside, and every line change is an optical-flow morph so there are no jump cuts. His raw mic always goes through the studio voice finish, effects are his click and enter sounds plus soft air at one very low level, music sits low and lands on a key word. Use when Ali says "talkinghead_yap_v1", "talking head yap", "the reel 50 style", "like the competitor ads video", "the Pinterest creator style", or sends a talking take and asks for this format.
---

# talkinghead_yap_v1

Worked example: `examples/reel50/` (code only). References he gave (30 Nov 2026): Pinterest pins 461478293088735413,
823173638186405427, 914793743144675749, 823173638183845649. Loads onetake's moves (`film/motion.js`): noncommercial use only.

## Start

```bash
.agents/skills/talkinghead_yap_v1/scripts/new_reel.sh downloads/reelN/full /path/TAKE.MOV
cd downloads/reelN/full; PY=~/.local/share/onetake/.venv/bin/python
$PY tools/studio.py                       # raw mic -> studio level. ALWAYS, before anything else
$PY cut/takes.py                          # every try, transcribed on its own -> fill cut/lines.py with his LAST complete try of each line
$PY cut/build.py && $PY cut/words.py && $PY cut/build.py --words && $PY cut/restarts.py      # voice, frames, word times, hidden restarts
$PY cut/eyetrack.py && $PY tools/strip.py                                                    # his eyes; look at look/strip*.jpg
$PY tools/plate.py && $PY tools/morph.py && ~/.local/share/rvm/.venv/bin/python tools/matte.py L1_p     # 9:16 plates, joins, cut-out (MATTE lines, with _p)
# write film/reel.js (stills: $PY tools/vstills.py film/comp.html look/a.jpg 0.1,1,2,3 8 300)
$PY tools/events.py && ~/.local/share/earshot/.venv/bin/python sound/mix.py && ~/.local/share/earshot/.venv/bin/python sound/prom.py
$PY tools/render_fast.py film/comp.html --out out/v.mp4 --scale 1      # about 40 s for a 45 s reel
ffmpeg -y -i out/v.mp4 -i sound/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart -shortest out/reelN_v1.mp4
$PY tools/igcheck.py out/reelN_v1.mp4 look/ig                          # look at every sheet before sending
```

If cut/build.py changes a line's times, run words, build --words, plate, morph, events, mix again.

## The look

| Thing | Rule |
|---|---|
| His frame | Head top about a third down, empty wall above. Always-on zoom 1.02 to 1.06 per line. `plate.py` makes it from a landscape take too |
| Captions | His font (AliHand = `demo_Ali.ttf`, never in git), white, two or three lowercase words, centre y 1296 (0.675), names keep capitals, black on paper. Never a box |
| Title | There at frame 0, above his head: small handwriting + big cream words, underlined |
| Key words | Bold tight cream (`big`): over his head, behind his hair (`yapBehindWord`), or on his chest in the caption's place (`yapChest`) |
| Things on screen | Real posts, pages, ads, logos. No borders. They pop on the word, partly behind his shoulders |
| Real pages | `yapPage`: a card with its own camera, rings and highlights; capture at 430-820 px wide so text is big |
| Collage | `yapIris` black paper from his hands or a button, `yapGridRow` cards, his window in a cell, `yapGrowBack` out of it; `yapPaper` opens out of a card |
| Joins | Every scene change is carried by something on screen (a card opens, hands spread, a zero becomes a tunnel). Lines join with 6-frame morphs. A hard cut only when it means something |
| Off camera | A line he reads goes in `COVERED` and is fully hidden by a scene |
| Safe area | Everything inside x 130-950, y 250-1500 |
| Ending | `yapComment`: the keyword types in, the link is on screen for the last second |

## The sound (his rules, all measured by the tools)

- **Voice:** `tools/studio.py` first, every time (30 Nov 2026: "always convert our raw mic audio into studio level"). It runs
  voicestudio's `studio_voice.sh --camera` (the AI Studio finish: AI de-reverb + his AI voice's chain; rule 9 Dec 2026) and keeps the take in sync. `cut/build.py` refuses to run without it. 1.10x, one gain per line.
- **Pauses:** none over 0.2 s (`cut/build.py` prints them at -30/-35/-40/-45 dB; all must be 0).
- **Music:** his track, 15 to 16 LU under the voice; a drop lands on a key word (`MUSIC["land"]` in `sound/mix.py`).
- **Effects:** events in `reel.js` have a kind: `click` (his click.mp3 / enter_sound.mp3), `air` (moves), `soft` (rings, underlines,
  highlights: never a marker sound), `type`. One very low level, about one a second, never the same sound twice in a row. No booms, pops,
  chimes, shutters, risers or generated sounds. `prom.py`: no effect may lift the mix much over 1 dB.
- Check the mix with earshot before sending.

## Files

`cut/lines.py` the cut · `film/reel.js` this reel (title, scenes, captions, events) · `film/yapkit.js` ready-made scenes ·
`film/yap.js` engine (face, morphs, captions, drawing) · `sound/mix.py` mixer · `tools/` studio, plate, morph, matte, renderer, checks.
`reel.js` starts as a demo that runs on any cut of 4 or more lines: replace it.

## Traps from reel 50

- Whisper skips a repeated start ("You can do this thing / You can do this with ..."): read `cut/restarts.py` line by line.
- Say nothing he did not say; if a word is factually wrong, fix it from his own voice only as a last resort (`patch` in lines.py) and tell him.
- On-screen numbers come from the real page on the day (the page said "~1,100" while he said "exactly").
- The studio finish can leave a darker lav take dark: do not change the chain; tell him.
- A cover for this format: white or black textured paper, AliHand, red marker for the key words (`examples/reel50/thumb/`).
