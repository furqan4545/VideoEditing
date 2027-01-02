---
name: film3d
description: Dark cinematic 3D films (Ali, 1 Dec 2026, reel 53 v2 "Mac vs Windows" - "THIS IS FUCKING AWESOME, next time this is how we are supposed to design 3d films"). Use it whenever Ali asks for a 3D film, 3D reel, cinematic 3D explainer or "like the Mac vs Windows film". Since 2 Jan 2027 there are several 3D skills: when he only says "make a 3D video", ask him which one first. A dark cinematic film with real downloaded 3D models, real rigged 3D people with body motion, a fast camera that never rests, blended joins instead of cuts, and no on-screen words except captions (and real screens). Ships the three.js film engine, people with IK and crowds, shared laptops / logos / lights, an asset library script (Objaverse, Microsoft Rocketbox, Poly Haven), caption placement, checks, the fast GPU renderer, a demo and reel 53's 13 scenes. For white paper 3D only when he asks for paper, use paper3d.
---

# film3d: cinematic 3D films with real models and real people

Reel 53 v2 (Mac vs Windows, 89.8 s) is the bar; its scenes are in `examples/reel53/`. Read `references/API.md` before writing a set and
`references/lessons.md` before staging. Needs the `onetake` skill (its Python, Chromium and motion.js; PolyForm Noncommercial: personal reels).

## The rules (Ali's own notes)

1. **Real 3D assets.** Download the actual object (a PDP-11, a graphics card, a server aisle, Manhattan). Draw in code only logos, screens,
   glass, light and simple boxes.
2. **3D people wherever people do something.** Full bodies, real motion, hands that touch the things (IK), faces that look at them.
3. **A film, not slides.** No numbers, titles, labels or cards on screen. Captions only; a stage screen or a real laptop screen may carry words.
   Each spoken claim becomes an action between people and objects.
4. **Fast camera, never still, no cuts.** Dives, whips, rides, pull-outs. Joins are blended by the engine or hidden in a flash.
5. **Hook in the first frame:** people and the subject, the whole idea readable by 1 s (reel 53: developers on Macs, a stage screen that says
   Mac vs Windows, two laptops and a host).
6. **Dark, lit, colourful.** A backdrop in every place, one key light, two coloured rims, beams, dust, bloom. A different colour mood per chapter.
7. **Fill the 9:16 frame**, subject in the middle, readable things inside x 100 to 980. Captions white, semibold, lower third.
8. Voice, script and sound follow the standing rules (studio voice, no pause over 0.2 s, effects at one very low level, music 15 LU under the voice,
   earshot check, -14 LUFS). No paid or outside tools.
9. Credits for the models (CC BY) go in the description: `scripts/assets.py credits --film DIR`.

## Order of work

1. Script approved, voice finished, `film/timing.js` written (words with times and a key per line).
2. `scripts/new_film.sh downloads/reelN/film` (starts with a 6 s demo; nothing is overwritten on a re-run).
3. Storyboard per line: the person, the object, the action, the camera's way in and out. Then the assets: `scripts/assets.py find "..."`, `get`,
   `people`; look at each with `tools/view.py`. First time on a Mac: `assets.py base` (about 550 MB into `~/Movies/film3d-assets`).
4. Build the hook first, render 10 s, send it. Then one set file per line, stills after each.
5. `tools/captions.py`, then the sound (`examples/reel53/cues.py` and `mix53.py` as a start), then a draft render, `tools/check.sh`, fixes, the final.
6. Cover from a clean still of the hook; description with the credits; keep every delivered version.

Renders go outside iCloud (`~/Movies/...`), the delivered files to `~/Downloads/reelN_name/`.
