---
name: single-cut-3d-explainer-human
description: Explainer, how-to and workflow reels in one single cut that start with Ali talking - his hook clip, the camera flies past him into his laptop, and from there ONE endless zoom goes deeper and deeper into the workflow, each thing on screen opens and the next step is inside it, with the viewer's eye on one fixed point the whole time, real recordings and real pages at full sharpness, one example from start to end, then one zoom-out that lands on him for half a second. Approved on 1 Jan 2027 on the rank-on-Google reel ("this is insane good, love it"). Use it when he says "single cut", "single cut 3D explainer", "like the rank on Google reel", "endless zoom", "keep zooming into the workflow", "open each bit", "human to 3D explainer", or sends a talking hook clip for a reel that explains something on a screen (an app, a tool, a website, SEO, Claude at work). All his rules for these films are inside. Runs on this Mac, no AI video generator, no credits. Not for talking-head reels (talkinghead-template-wants-and-needs), films without him (film3d) or one object that changes in 3D (human-to-3d).
---

# single-cut-3d-explainer-human

One take. He says the hook, points at his laptop, the camera flies past him into the screen, and then it only ever goes **in**:
a button opens into a page, a row of the page opens into a sheet, a cell opens into a website, a word opens into the code behind it.
The place the viewer looks at never moves. At the end one zoom-out runs back through every page, out of the laptop, and lands on him.

The finished film is the worked example: [examples/rank-on-google](examples/rank-on-google/README.md) (62 s, 21 openings). Copy from it.

## The rules that never bend

The full list, all from him: **[references/rules.md](references/rules.md). Read it before you plan anything.** The ones that broke version 1:

1. **His face is the hook and the landing, nothing else.** Never in the middle, never an idle loop of him while the voice goes on, never things floating round his head. At the end: half a second, where the last zoom-out lands.
2. **One fixed eye point** (540, 720 of 1080 x 1920). Whatever the voice names stands there.
3. **Only zoom in.** No pan to another place, no pull-back, no dive down and up again, no hard cut, no fade to the next scene.
4. **Every thing opens.** Click, it opens, the next step is inside, shown bigger.
5. **One example carries the whole film.** One search, one order, one customer. Every step shows the same one.
6. **Real recordings, real pages, real numbers**, sharp at the size they are shown, full picture, no card on a grey ground, no smeared motion blur.
7. **Always a caption in the first 3 seconds**: what the viewer gets, in his words, straight under his chin, in the place and look of `talkinghead-template-wants-and-needs`.
8. **Once he approved the script: build it all, fast.** No questions, no check rounds, no test or review agents. Render once, look once, send.

## How to make one

`PY=~/.local/share/onetake/.venv/bin/python`. Work in `~/Movies/NAME`, never in the repo.

1. **Words.** No script yet: `reel-script` and `opening-hooks` first. His script or an approved one: not a word changes.
2. **Start the project.** `scripts/new_film.sh ~/Movies/NAME HOOK_CLIP.MOV --flip` (`--flip` = front camera). It sets up `human-to-3d` (the invisible join) and puts the zoom on top.
   Then make the join once, exactly as in [human-to-3d, steps 1 to 3](../human-to-3d/SKILL.md): choose the join frame (right after his line, mouth closed), mark the laptop, run `pose`, `cut`, `path`, `room`.
3. **Voice.** His mic through the AI Studio finish (`voicestudio`, under 2 dB from his AI voice), 1.10x. The rest in his AI voice, no pause over 0.2 s. `tools/words.py` writes `film/timing.js` from the voice and the text: every opening hangs on a word.
4. **The caption of the first 3 seconds.** `$PY tools/title.py "Watch me rank / on google under / 60 seconds"` (`/` = new line). It measures his chin and puts the line right under it; the film shows it by itself and starts the spoken captions after it.
5. **The list of doors, before any code.** One line per sentence: *what stands at the eye point -> what opens -> what is inside*. [references/doors.md](references/doors.md) has the method and 21 openings that worked. If a sentence has no door, the order is wrong, not the camera.
6. **Real material.** Recordings at their full size (3000 px wide and more), public pages with `tools/page.py URL OUT` (phone width, 4x sharp, with the boxes of the words). Check every picture for account numbers, e-mail addresses and long account links: cut them out.
7. **Build the steps** in `film/steps/`, one file per part of the story, all in `config.js`. How to write one: [references/engine.md](references/engine.md). `?own=` and `tools/vstills.py` show single moments while you build.
8. **The end.** The last step asks: one button at the eye point turns from Follow into the comment with the keyword, then into the thing they get. Keyword and link stay on screen to the last frame, also over him.
9. **Sound.** `sound/mix.json` (format in `tools/mix.py`): one steady song level under the voice, its drop on the take-off, his click on every opening, all very low.
10. **`tools/finish.sh TITLE`** mixes, renders (62 s in about a minute), makes a light copy for the phone and puts all of it in `~/Downloads/TITLE`. Add cover, description and the raw / finished voice clip, send everything, open the folder.

## Times that worked (62 s film)

Take-off at 3.7 s, laptop at 4.9, the flat zoom takes over at 5.5. A new opening every 2 to 5 s, each 0.8 to 1.1 s long with a soft start and end (0.45 s when pages are meant to rush by).
Between openings the zoom still creeps (4 to 10 % a second). Zoom-out 0.7 s, out of the laptop 0.9 s, him 0.4 s, end 0.2 s after the last word.

## Needs

`human-to-3d` (join, flight, renderer, sound mix), `talkinghead-template-wants-and-needs` (the opening caption), `film3d` (three.js and the laptop), `onetake` (Python, Chromium; its licence is noncommercial), the Python of `film-relight`, and for the voice `voicestudio`. Set up once per Mac with `./setup.sh`.
The laptop is "Apple MacBook Pro 16 inch 2021" by jc1245 (CC BY 4.0): put that line in the description.
