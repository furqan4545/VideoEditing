---
name: film-relight
description: Turn one real clip into a film take without any AI video generator - the "late night" look (Ali, 1 Jan 2027, "i love it"). His own footage from a camera that stands still is relit on this Mac from day to a rainy night - the sun goes down outside the window, lights come on across the street, rain runs down the glass, the laptop becomes the light on his face, a car sweeps the curtain, lightning, then the screen goes dark. The still camera becomes a slow push in with real depth, focus blur, grain and cinema bars. Wide and tall versions, real rain and thunder, music that lands on the lightning. Free, no credits, nothing uploaded. Use it when he says "make my clip cinematic", "film worthy", "movie look", "late night film", "relight this", "day to night", "make it rain", or sends a clip of himself working and wants it to look like a film. Not for talking-head edits, 3D films (film3d) or clips where the camera moves.
---

# film-relight

One clip in, one film take out. The person, the face and the acting stay real: only the light, the weather, the view outside
the window and the camera change. Everything runs on this Mac.

## What the clip needs

- **The camera stands still** (tripod or a shelf). Check it first: if the background moves, this skill cannot be used.
- Filmed sideways (16:9). 1280x720 is enough: Apple's own upscaler takes it to 2560x1440. HDR phone clips are made normal first
  (`build.sh` prints the command).
- About 18 seconds (530 frames at 30 per second become 22 s of film at 24). Shorter works: the whole story is squeezed to fit.
- Best: a laptop or screen in front of the person, a window with a view, one warm lamp. Without a window or a screen, set that
  part of `scene.json` to `null` and it is left out.
- Pick the calmest, cleanest stretch: thinking, typing, looking. No nose, no face rubbing, no grooming.

## Steps

```bash
.agents/skills/film-relight/scripts/new_film.sh ~/Movies/NAME ~/Downloads/CLIP.mov 2.0 530
cd ~/Movies/NAME && tools/build.sh        # about 4 minutes for 530 frames; run it in the background
~/.local/share/film-depth/.venv/bin/python tools/grid.py    # look/grid.jpg: the picture with a ruler and depth numbers
```

Work in `~/Movies`, not in the repo: the frames of a full take need about 4 GB, and media never goes in git.

**1. Fill in `scene.json`.** It starts as the late night room, so every place in it must be read again for a new room. All
positions are in a 1280x720 picture; read them from `look/grid.jpg`.

| Key | What to put there |
|---|---|
| `start`, `frames` | first second of the take, and 30 frames per second of clip |
| `later` | a later part of the same clip where he leans away, and the box behind his head it may fill. `null` if there is none |
| `window.panes` | the glass, one shape per pane. `glass`: `"blue"` if the daylight is bluish, `"bright"` if not |
| `window.area` | width and height, from the top left corner, of the part that holds the window (the window must be on the left) |
| `window.lights` | windows across the street that light up: box, second, colour, strength |
| `lamp` | where the warm lamp is (it may be outside the picture) |
| `screen` | the four corners of the laptop picture, its middle, its depth number, and the way it faces (x right, y down, z to the camera) |
| `person` | his depth number, and `hair_gap`: x from, x to, y from, y to around the curls and fingers where curtain shows through (`null` if none) |
| `camera.wide` | middle x, middle y and width of the first and the last frame |
| `camera.tall` | middle x on him, on the window, and back on him |
| `events` | seconds of the story (always counted on 22 s): car, lightning, screen dims, screen off, fade to black |
| `music` | the song file and the second in the song where its big moment is. Leave `file` empty for no music |

**2. Build again and look.** `tools/build.sh` redoes only the room (20 s). Open `look/static.png`: top left is the empty room, top
right the window glass in white, bottom left where daylight falls, bottom right the depth. Fix `scene.json` until the glass is right.

**3. Stills before the render.** `tools/sheet.sh wide 0.1 5 8 12 17 21` and `tools/sheet.sh tall ...`, then open `look/sheet_wide.png`.
Look at one close-up at full size: the edge of the hair, the gap between the curls, the skin colour, the drops on the glass.

**4. Finish.** `tools/finish.sh` renders both versions (about 65 s each), mixes the sound and writes `out/`: each version with music, and
each without, so he can add his own song in Instagram. Watch a sheet of the result, then send it.

## The look, and why

- **Open on the plain clip.** The first second is his real footage in daylight. The change is the hook.
- **One take, no cuts.** Day, sunset, blue hour, night in about 8 s. Then the camera goes in, slowly.
- **The laptop is the key light:** cool, from the side, fading with distance. The lamp stays as a small warm pool. Warm against cool is the whole picture.
- **Skin:** a white screen takes the lamp's yellow out of the skin. Without that step the face looks bruised.
- **Rain is seen in the lights** across the street, so keep the window in the picture until about 12 s, and keep its focus sharp until then.
- **The wide version** starts full and the cinema bars close in. **The tall version** starts on him, drifts to the window while night
  falls, and comes back to him in the dark.
- **Sound:** real rain, thunder a second after the lightning, one far car. The music's big moment lands on the lightning, and the music
  stops when the screen goes dark, so the film ends on rain only.
- Contrast before haze: a muddy night means too much ambient light or bloom, not too little brightness.

## Where things are in `render.py`

`state(t)` is the light over time (day, lamp, laptop, rain, view, lightning), `cam(t)` is the camera, `lights()` is the light on every
pixel, `rain()` is the drops, and the part after "lens and film" is bloom, contrast and grain. `mix.py` is the sound.

## Limits

- The window must be on the left of the picture, and the daylight story is written for one window.
- Fast arms can show a soft edge. Slow, quiet takes look best.
- The cut-out is Robust Video Matting (GPL-3.0) and the depth is Depth Anything V2 Small (Apache-2.0). Both download on first use.

Example settings: `examples/late-night.json` (his room, `ALI_WORK.mov`).
