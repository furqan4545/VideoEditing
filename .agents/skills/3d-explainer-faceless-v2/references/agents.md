# One agent per scene

How both reels were finished on 1 January 2027: 6 agents, 14 scenes, about 30 minutes, every scene right on the first or second look. He asked for it: "spawn multiple agents give them rules we built and designed so they don't drift away, and let them work on each segment. parallel work".

- Write the scene table and the zoom points first, then start all agents in one message. 4 to 6 at once; when one is done, give the same agent the next scene (it knows the kit).
- Each agent gets its own new files and nothing else. You write film.json, parts, captions and sound at the same time.
- `btest.sh` lets one test run at a time. `runner.sh` is the only long render. One graphics chip: never two long renders.
- New jobs of a second film go to another folder until the first film is through (the queue takes the lowest number first).

## The brief (fill in, keep it this exact)
```
Build ONE realistic Blender scene for a vertical film. Work in `PROJECT/human` (quote the path). First read `../SCENES.md` completely and follow it exactly: it holds the owner's rules, the people, the code to copy,
how to look and how to hand over. Be fast: two or three looks, then hand over.

Your segment: **NAME** (script `NAME.py`, clip name `NAME`, job file `jobs/NN_NAME.job`), T0 = 00.00, N = 000 frames (film time 00.00 to 00.00).
Words spoken: 00.0-00.0 "..." (every phrase with its seconds)

Picture: place, light, who stands where, what they wear. Start from `CLOSEST_SCENE.py`.
Action: 00.0-00.0 ..., 00.0-00.0 ... (who does what with which hand, where they look, on which word)
The point: the film enters this scene through ... and leaves it through ... So: size in pixels, where on screen, steady from when, nothing in front of it.
Keep free: x ...-..., y ...-... (a bubble or a title comes there). Captions sit at y 1400.

`out/NAME.json`, per frame: {"door":[...], ...}
Hand back in under 120 words: file names, JSON keys, the door in the last 20 frames, and anything that differs from this brief.
```
Good briefs give pixels, seconds and the closest scene. "Make it nice" gives three extra rounds.
