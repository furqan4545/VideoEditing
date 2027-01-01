---
name: human-to-3d
description: Real footage of Ali turns into a 3D scene and back in one camera move, with no cut and no visible transition (asked for on 1 Jan 2027 with lenny_motion's Galaxy Z Fold8 reel as the reference - "effortless onetake no transition between human and 3d objects and back to human"). He holds or points at a real object, the phone's own camera becomes the 3D camera, it flies past his face or hand into a 3D twin of that object, the room goes dark, the explainer plays in 3D, then the room comes back and the camera lands on him exactly where his clip goes on. Everything runs on this Mac - camera tracking, cut-out, depth, a painted room behind him, the film3d engine - no AI video generator, no credits. Use it when he says "human to 3D", "like the fold phone reel", "3D editing like lenny", "fly into my laptop / phone", "turn the thing in my hand into 3D", "one take from me to 3D and back", or sends a clip with an object he wants to go into. Not for films without him (film3d), talking heads without an object (talkinghead-template-wants-and-needs) or relighting a clip (film-relight).
---

# human-to-3d: his clip becomes the 3D world, and back

**Why nobody sees the join.** At the join frame the picture is rebuilt as a small 3D set: the room without him, him cut out at his true distance, and
a 3D twin of the object, all wearing the pixels of that same frame. From the phone's own position this set *is* the frame (0.02 of 255 levels off on
the first film), so the virtual camera takes over there and flies. Coming back, it lands on that position and the clip simply plays on.

**The object is the anchor.** The 3D world is measured from it: 0 is the object, in metres. Rooms come and go around it. So the way back can also
land in another clip, another room or another person's hand, as long as the same object is in it. That is what the reference does.

**An explainer or how-to on a screen? Use [single-cut-3d-explainer-human](../single-cut-3d-explainer-human/SKILL.md).** It is built on this skill and has his rules for full-length films (his face only in the hook and the landing).
First film: `examples/macbook-google/` (13.7 s, "Here is how I use Claude to build a website that will rank number one on Google", 1 Jan 2027, approved: "i love it").
The reference, measured second by second: [references/breakdown.md](references/breakdown.md). How he should film: [references/filming.md](references/filming.md).

## What a clip needs

- Filmed upright. Front or back camera, hand-held is fine, walking is fine.
- **One object with straight edges and a known size**, clearly visible at the join: his MacBook, a phone, a card, a box. All distances come from it.
- It stands still in the room, or he holds it. Held: his fingers may cover the sides, not all four corners, and he freezes for the flight.
- The join sits at the end of a spoken line, never in the middle of a word. His voice is never cut for it.
- No object at all: it still works with guesses (`room.py --face 0.4 --wall 2.2`), then keep the camera move small.

## Steps

`PY=~/.local/share/onetake/.venv/bin/python` and `PYT=~/.local/share/film-depth/.venv/bin/python` (torch). Work in `~/Movies/NAME`, never in the repo.

```bash
.agents/skills/human-to-3d/scripts/new_film.sh ~/Movies/NAME ~/Downloads/CLIP.MOV --flip     # --flip: front camera, its clips are mirrored
cd ~/Movies/NAME && $PY tools/strip.py me                                                     # numbered pictures -> look/strip_me.jpg
```

1. **Choose the join frame** from the strip: a sharp frame (green number) right after the line ends, mouth closed, the object in view. Also choose one more
   frame where the phone is somewhere else: two views give the true lens.
2. **Mark the object** in both frames. `$PY tools/pose.py me --frame 284 --zoom 755,650 690,1030` shows zoomed windows with a pixel ruler. Write what you read into
   `film/clips/me/marks.json` (format at the top of `pose.py`; the example's file is a good copy). Lines are better than corners: any visible piece of an edge counts.
   `"room": {"wall": {"frame": 284, "at": [660, 975], "behind": 0.1}}` is one pixel where the wall meets the desk, and how far the wall stands back from there.
   Held object: `"held": true`, and under the join frame `"front"`: rough outlines of the fingers that lie over it. New object: `tools/object.py`.
3. **Solve and build the set**

   ```bash
   $PY tools/pose.py me                                # wants under 1.5 px; look at look/pose_me_284.jpg: the green lines must lie on the real edges
   $PYT tools/cut.py me 284 --around 31 --all          # him cut out, and depth round the join
   $PYT tools/path.py me                               # the phone's movement through the clip. Not for a held object
   $PYT tools/room.py me 284 --after 31 --before 20    # the set; frames before and after, so he keeps moving while the camera already flies
   ```

   Open `look/room_284.jpg`. "Put back together" must say under 0.1 levels.
4. **First look:** fill in the first line of `film/story.js` (the starter film) and take stills:
   `$PY tools/vstills.py film/comp.html look/a.jpg 3.6,3.7,3.8,3.9,4.0,4.2,4.5,4.9 8 240`. Get this flight right before building anything else.
5. **Write the 3D part** in `world()`. Everything of `film3d` works here: real models, people, lights. Calls: [references/API.md](references/API.md).
   A long film: one file a scene (`b1.js` ...), each with its camera keys, its build and its update, all times taken from his words with `S.w(line, 'word')`; words, arrows and cards from `stage.js`.
   Put the beats on the song's grid first (`earshot` for the drop), then place the camera keys.
6. **Sound:** his mic through `voicestudio/scripts/ai_studio_voice.py` (his hard rule, under 2 dB), then `sound/mix.json` (format in `tools/mix.py`).
7. `tools/finish.sh TITLE` mixes, renders (14 s of film in about 20 s), measures both joins and copies the film to `~/Downloads/TITLE/`.

Send the flight alone as a first look as soon as it works, then the whole film.

## How it should feel

- **The camera never stops and never cuts.** Fast past him (0.3 to 0.5 s with real motion blur), then it settles. Every sentence changes the *same* object:
  it opens, bends, comes apart, goes back together. Nothing is swapped.
- **Out:** start along the line from the phone to the object, over his shoulder or past his cheek, never through him. The room goes dark from the walls in
  while the object stays lit. **Back:** the same road the other way, a little different, so it does not look like a rewind.
- **He keeps living** for about a second while the camera leaves, slowing to a stop. Back to him in half speed: 60 fps clips allow it.
- **A line of light on the real object before the take-off** (`H.inRoom` with `H.line`) points the eye there. It sticks to the room and passes behind his hand.
- **Dark world, one object, two accents:** yellow for measures and captions, electric blue for lines and arrows. Soft coloured haze behind it, never plain black
  for long. Keep everything readable inside x 100 to 980.
- **Captions:** `glowcap.js`, the small glowing yellow words of the reference, a thin dark edge over footage so they read on his white shirts. His other caption
  styles are fine when he asks.
- His standing rules stay: `reel-script` and `opening-hooks` before any words, last full take of a line, 1.10x voice, music 15 LU under him and on the rise,
  his own soft effects at one low level, real captures on real screens, a MacBook with lid and keyboard.

## Before it goes out

- `tools/joins.py out/FILM.mp4` says "smooth" for every join, and `look/joins.jpg` shows no step in size, colour or sharpness.
- The 3D twin sits on the real one: step through the first ten frames of the flight at full size.
- No half-seen hand, no hole under his chin, no melted wall that stays on screen longer than half a second. Faster, darker or a different road fixes all three.
- His line is whole and the picture comes back to him, not to a stranger.
- Credits for 3D models (CC BY) go in the description: each `objects/*.json` has its `credit`, the rest from `film3d/scripts/assets.py credits`.

## Limits

- Ready-made twins: his MacBook Pro 16. Phones and cards have sizes but plain bodies; find a model with `film3d/scripts/assets.py find` and give it with `--model`.
- The camera may travel about half a metre sideways around him before the back of his head is missing. Go forwards, not around.
- The wall behind him is real only where another frame of the clip shows it. He can help by moving the phone a little while he talks.
- Cut-out: Robust Video Matting (GPL-3.0 program, films are ours). Depth: Depth Anything V2 Small (Apache-2.0). Both may be used for business reels. Apple SHARP,
  Depth Pro and the MoGe weights may not (checked 1 Jan 2027), so do not swap them in.
- Needs `film3d` (engine, models), `onetake` (its Python, Chromium, `motion.js`: noncommercial licence, personal reels) and the Python of `film-relight`.

What went wrong on the first film and why it is built this way: [references/lessons.md](references/lessons.md).
