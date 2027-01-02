---
name: 3d-explainer-faceless-v2
description: Ali's "3d explainer faceless v2" (2 Jan 2027, the two gift-marketing reels - "I love the edit, very clean and engaging", "this is fucking insane, amazing job"). A faceless vertical explainer on any topic with realistic people, places and objects made in code (Blender, free), in one endless zoom - every scene is entered or left through one point on screen, one scene per spoken line, no cuts. His cloned voice, TikTok Sans captions, one steady song, soft real sounds, an end card with his profile picture, build_andlift and Follow. Ships everything - the people, a 3D shape library, 39 finished scenes to reuse, the zoom engine, the sound mix, the render queue, the rule book for parallel agents and both gift reels as worked examples. Use it when he names it, says "like the gift reels / the wine and knife reel", or picks it. When he only says "make a 3D video", ask first which 3D skill to use.
---

# 3d explainer faceless v2

Look first: `~/Movies/3d-explainer-assets/look/` (both approved reels and an overview picture of each). Worked examples with all code: `examples/gift-reels/`.

**"Make a 3D video" without a skill name: ask him which one** (his rule, 2 Jan 2027). Choices: this one (realistic people, one zoom), `film3d` (dark cinematic, fast camera), `single-cut-3d-explainer-human` (starts with his talking clip), `paper3d` (white paper); also `human-to-3d`, `people3d`, `anatomy`.

## What makes it this style
1. **One take.** Every change is a zoom INTO a point or OUT of a point: a letter, a label, a phone, a megaphone, a tag, steel to steel, red to red. Never a cut, slide, pan or flip.
2. **One scene for every spoken line**, one hero in it, big and in the middle. It shows exactly what the words say, and you get it with the sound off.
3. **Realistic people and things, made in code.** Never toy figures, never stock footage, never an AI picture of a real person. The same people and the same place through the whole film.
4. **Slow and calm**, but something lands on every phrase: a bubble, a number, a mark, a hand.
5. **Hook from frame 0:** picture plus a 3 second opening text that is true and leaves a question open.
6. **One example carries the story** from the hook to the end.
7. **The end:** the last picture shrinks into his profile picture, his name, Follow.

## The way to a film

| Step | Do | Time |
|---|---|---|
| 0 | `scripts/new_film.sh downloads/NAME` (a new Mac: `scripts/setup_assets.sh` first) | 1 min |
| 1 | **Script** with `reel-script` and `opening-hooks` (his own words win). 200 to 245 words. He approves it with the opening text. Save it in `script.md` | |
| 2 | **Voice:** `voice/lines.py` (every line once, with a key) and `voice/parts/p1.txt ...` (3 to 5 lines each, style tags in square brackets, numbers as words), `voice/make.sh`, pick a take per part by `report.txt`, `voice/takes.py` and earshot, put it in `voice/pick.json` (`{"p1":2}`), then `voice/cut.py` with voice-clean's Python. Out: `audio/voice.wav`, `words.json`, `words.txt` | about 1 min a part |
| 3 | **Scene table** in `script.md`: per line the picture, the action and its second (from `words.txt`), the point it is entered through and the point it is left through. Read `references/zooms.md`. Reuse a finished scene where it really fits (`references/objects.md`, part 4) | |
| 4 | **film.json:** the scenes with their seconds and doors. `film/build.py draft`, `tools/stills.py preview/look.jpg 250 0 1 2 ...`: all zooms work with stand-in cards before anything is rendered | |
| 5 | **Scenes:** start the queue (`cd human; nohup ./runner.sh &`), then one agent per scene with a brief from `references/agents.md`. Without agents: copy `starter.py` or the closest scene yourself | 10 to 20 min a scene, in parallel |
| 6 | `tools/captions.py`, then move the yellow word and the breaks by hand. Parts (bubble, chip, sign, mark, line, lens, count, screen) in film.json | |
| 7 | `./finish.sh draft` = rough film with sound, send it at once. `./finish.sh` = waits for the queue, renders, joins, makes the phone copy | 6 s a picture, then 6 to 10 min |
| 8 | `cover/cover.html` + `cover/shot.py`, description, copy to `~/Downloads/NAME`, send, `open -R`. After his yes: `./keep.sh NAME ...` | |

`PY=~/.local/share/onetake/.venv/bin/python` runs `film/`, `tools/`, `cover/`, `human/sheet.py`. `VC=~/.local/share/voice-clean/.venv/bin/python` runs `voice/cut.py` and `sound/mix.py`. VoiceStudio must be open for the voice.

## film.json in one look
```json
{"dur":66.4,
 "title":{"html":"Your best ad<br>isn't an ad 🎁","until":3.0,"y":300},
 "scenes":[
  {"name":"ads","frames":102,"step":2,"t0":0,"door":"door","leave":{"at":[3.02,3.86],"mode":"in"}},
  {"name":"team","frames":132,"step":2,"t0":3.10,"door":[540,1030,57],"leave":{"at":[6.02,6.98]}},
  {"name":"knife","clip":"bl_plain","frames":1,"patch":[535,1000,60,110],"leave":{"at":[9,10],"mode":"match"}},
  {"name":"sink","frames":162,"step":2,"t0":9.5,"enter":"steel"}],
 "parts":[{"scene":"sink","kind":"bubble","at":[765,430],"d":320,"t":12.1,"dots":[[668,606,32],[626,664,23],[594,712,16]]},
  {"scene":"team","kind":"sign","lines":["Marketing","Department"],"t":5.4}],
 "captions":[[0,"Don't pay for"],[0.76,"another <b>ad</b>"]],
 "end":{"at":64.12,"name":"build_andlift"},
 "sound":{"voice":"audio/voice.wav","from":93.37,"cues":[["air",3.42],["tick",5.45]]}}
```
`"door":"door"` reads the key `door` from `human/out/NAME.json` for every picture (`"other:key"` reads another file); numbers are fixed pixels. Everything else: `references/zooms.md`. Extras for one film only go into `film/scenes.js`.

## Hard rules from him
- **No rounds of checks.** Look two or three times at small pictures per scene, one look at the joins, render, send, he decides. Say what you did not look at.
- **Show early:** a rough cut with sound in minutes, 42 seconds as soon as they exist, never hours of silence. Say real times.
- **Agents build, they never test or review.** One per scene, about 6 at once, only when he wants it fast or the film has many new scenes. One rule book (`SCENES.md`), so nobody drifts away.
- People at 15 new pictures a second are enough.
- Title, cover and hook only claim what the film shows. Real facts with a source; real historic things from Wikimedia only when they are in the public domain.
- Captions are the spoken words, nothing else. Everything important inside x 100 to 980.
- Nothing paid, no posting for him, no media in git. CC BY models get their credit line in the description.

## References
| File | For |
|---|---|
| `references/settings.md` | every number: film, zoom, Blender, light, captions, parts, sound, end card |
| `references/zooms.md` | joins that work, film.json in full, the motion of a zoom |
| `references/objects.md` | 3D shapes, places, free models, the 39 finished scenes |
| `references/people.md` | the cast, new people, moving them, traps |
| `references/agents.md` | the brief for one scene, how to run several at once |
| `references/story.md` | how the two approved scripts are built, line by line |
| `references/lessons.md` | what went wrong, what he said, and the fix |
| `kit/SCENES.md` | the rule book every agent reads (copied into the project) |
