---
name: filmed-explainer
description: Ali's explainer reel with his own face at both ends (the Shopify free tool reel, 27 Dec 2026, "this is the best edit"). He films the hook and the closer, his AI Studio voice tells the middle, and it is all one take with no cut - a window opens out of his fingertip into the story, a named cursor ("Maya") carries every screen, one thing turns into the next (an empty box label becomes Google's search box), real pages lie on one paper desk under one camera, and the desk folds back into his fingertip. Use it when Ali sends filmed takes of a hook and a closer for an explainer, teaching, SEO, business or "how X works" reel and wants the AI voice in between, or says "filmed explainer", "like the Shopify reel" or "like the best edit". Not for explainers without him on camera (explainer-stage), 3D films (film3d) or a video he talks through from start to end (no-cut-edit).
---

# filmed-explainer

Worked example: [examples/shopify/](examples/shopify/) (code and notes only; the film is `~/Downloads/shopify_free_tool_reel/shopify_free_tool_v1.mp4`,
75 s, on the Mac that made it). Read its `comp/film.js` before you write a scene: learn how one thing leads to the next, never copy its pictures.

Loads onetake's moves (`comp/motion.js`): noncommercial use only.

| What he gives | Skill |
|---|---|
| Filmed hook + closer, AI voice between | **this one** |
| A voice note, script or topic, no face | `explainer-stage` |
| One take he talks through himself | `no-cut-edit` (or the style he names) |

## Before the first scene

1. **The script.** No script yet: `reel-script` first. One story from hook to end, each line grows out of the last, nothing of ours is
   sold. His filmed words win over the script: caption what he said.
2. **The real things.** List what each line shows and get the real one: the real page, really used (typed into, pressed), its real result.
   Say the name or number the real run gave. Checked facts only.
3. **The chain.** Write one line per join: *what on screen becomes the next place?* If the answer is "nothing", it is a cut. Fix that first.

## Start

```bash
.agents/skills/filmed-explainer/scripts/new_reel.sh downloads/NAME/full /path/HOOK.MOV /path/CLOSER.MOV
```

Then, in the project folder, with `PY=~/.local/share/onetake/.venv/bin/python`:

| Step | Command | Then |
|---|---|---|
| 1 | (done by `new_reel.sh`) | read `takes/tries.txt`; put the **last full try** of each line in `FACE` in `reel.py`; never join two tries |
| 2 | `$PY tools/voice_takes.py` | his mic becomes the AI Studio voice; check with earshot (room match must not be strong, else tell him) |
| 3 | write `vo/p1.txt`, `p2.txt` ... (3 or 4 lines each), `tools/voice_ai.sh` in the background | pick a take per part by `report.txt` + earshot, put it in `AI` |
| 4 | `$PY tools/build_vo.py` | the whole voice, no pause over 0.2 s |
| 5 | `$PY tools/face.py` | frames, eyes, fingertip, head cut-out; `last=` stops a line before a blink |
| 6 | `$PY tools/timing.py` | fill `LINES` first; gives every word its time and locks each line's start to the real pause; read what it prints |
| 7 | `$PY tools/stills.py look/a.jpg 0.2 1 2 3` | the demo film already runs: now write `comp/film.js`, scene by scene, with stills after each |
| 8 | `cover/cover.html`, `$PY cover/shot.py`, `description.txt` | |
| 9 | `tools/finish.sh v1` in the background | sound, 2x render, checks, `~/Downloads/<NAME>/` (about 6 minutes for 75 s; `SCALE=1 tools/finish.sh draft` about 2) |

Voice, faces and word times hang together: after a change in `FACE`, `AI` or `ORDER`, run 4, 5 (that line), 6 again. Heavy models run one at a time.

## The look

| Thing | Rule |
|---|---|
| Hook | He is full frame from frame 0 with the real thing moving behind his head (`mid('h1')`, `cut=True`) and a white title. The picture shows the claim with the sound off |
| Into the story | A small window pops up over his fingertip on the key word and opens to full frame (`winFromTip`) |
| One person | A named cursor with a face (`cursor`, `walk`) does everything: types, presses, picks. More people = more named cursors |
| The world | One paper desk (`#Wc`), one camera (`cam`). Real pages are cards; it flies between them, zooms into the line he talks about, pulls out for the big picture |
| Real pages | Phone width, 4x sharp (`tools/cap_web.py`), typed into and pressed. Marker (`mark`) on the exact words he says, an arrow only where the eye would miss it |
| Ideas | Things, not text: cards that turn over (`flipCard`: first / then), lines that link pages (`wire`), two numbers that grow |
| Examples | Two for the viewer's own business, same picture shape each time, each shown working (a slider moves, numbers follow) |
| Back to him | The camera pulls out over everything, the desk shrinks into a window over his fingertip and drops into his finger (`winToTip`) |
| Closer | People arrive behind his head; his address turns into Follow and gets pressed on the word (`followPill`) |
| Captions | White, black outline, one yellow or green key word, two to four words. y 1352 on the desk, over his head in the closer. Never a box |
| Motion | Something lands on every phrase; the camera never fully rests. No still frame, no shake, no cut, no flash |
| Safe area | Everything that matters inside x 100 to 980 |

**Joins that worked** (all in `examples/shopify/comp/film.js`): fingertip window → place (`seekMaya`) · a thing inside a clip is tracked and turns
into the interface: empty label → search box (`boxAt`, `seekGoogle`; in new films `tools/clip.py` + `clip()` and `tracked()` from the kit) · a search result opens into its page (`seekDesk`) ·
the page becomes a sheet on the desk when the camera pulls out (`#Sb` in `seekShop`) · his neighbouring lines dissolve with the eyes held in place
(`seekFace`, automatic).

## The sound

His voice on top; music as one steady bed 16 LU under it, no rises while he talks; effects at one very low level: his click and enter sounds for
presses and pops, typing for typing, soft air for moves. Cues are `ev(kind, time)` in `film.js`, about one every 1.5 to 2 s. Master -14 LUFS.
A short loop file: `MUSIC_LOOP = True`. A whole song: `False`, and pick `MUSIC_FROM` with earshot so it starts on its rise.

## Before you send it

- `tools/check.py` must end with "fine": no still or black moment, no voice pause over 0.2 s, loudness right.
- Look at every sheet in `look/`: cut words at a card's edge, something behind a caption, an arrow that points at nothing, a half-hidden finger window.
- Watch the joins frame by frame: `$PY tools/strip.py out/v1.mp4 look/joins.jpg 15 T0 T1 ...`
- Play the audio through earshot: "clear studio voice-over with quiet music".
- Send the video, the cover and the description, and open the folder. Over 30 MB: also send `out/v1_phone.mp4`. Say which numbers are estimates or examples.

## Traps from the Shopify reel

- Whisper skips repeats and small words on a long file: before "fixing" a missing word, transcribe just that piece.
- Cut page cards at blank rows. Read every site on screen: one "other website" turned out to belong to Shopify.
- A page can show his local price (Korean won) or his dark theme: take that row out or use a light capture, and say so.
- A tool's result changes on every run: capture first, then say the name it gave.
- Clips under 1080p look soft next to 4x pages. Coverr has 1080p, Burst has photos (both free to use). Use clips of strangers only for the one
  person the story is about, for a few seconds, never as filler.
- Things that sit on a moving object need `tools/clip.py` with a box that holds texture and no hands.
- Whisper can time a line half a second early. `tools/timing.py` fixes the starts; still compare a caption with the voice when a move feels late.
- Layers hide each other quietly: a window that "doesn't work" is usually a z-index (order is in `comp.html`).

## Files

`reel.py` settings · `comp/film.js` this reel's scenes (starts as a demo that runs on any take) · `comp/kit.js` engine: camera, windows, face, cards,
cursors, arrows, captions · `comp/comp.html` page and styles · `sound/mix.py` · `tools/` everything else. `?play` on the page plays it, `?t=12.5` pins a moment.
A fix that every reel needs goes into the skill's `template/`, not only into the reel.
