# What went wrong, what he said, and the fix

| What happened | His words | Now |
|---|---|---|
| First version in film3d: several things per scene, quick camera, hands that miss | "hands are distorted ... Make it slow, one cart video. Don't make sudden jump" | slow, one hero, hands solved by `reach` |
| One kitchen for three lines | "There should be scene for every single line without any cut" | one scene per line |
| Camera slid between pictures on a board | "no fucking jump ... It should feel like we're going into one point without interrupting our eyes" | zoom through one point, always |
| Toy people | "pictures look very cartonic, can we make realistic pictures?" | Blender people in code |
| I collected stock clips | "we can draw the real characters through code" | no stock footage |
| Three hours of checking | "Stop running the fucking checks. Just run the fucking renderer and show me the output I will decide." | rough film first, he decides |
| 30 new pictures a second for people | "I don't think we need to fill up the frames" | every 2nd picture, zooms at 30 |
| Last part needed fast | "start spawning agents ... give them rules we built and designed so they don't drift away" | one rule book, one agent per scene |
| Ending on a wall of hands | "we can mention our brand name build_andlift with profile pic and asking them to follow" | the end card |
| Tried an ending where the Follow button turns into the spoken line, word by word | "naah this is super weird. old is fine" | keep the end card as it is: picture, build_andlift, Follow button |

## Technical traps
- Blender stands still at 0 % CPU in long runs: motion blur was on. Keep it off, `kernel_optimization_level='OFF'`; the queue kills and restarts a scene that stands still for 170 s.
- Two long renders at once jam the graphics chip. One queue.
- A zoom that starts from size 1.00 after a slow push makes a small jump: start it from the pushed size (the engine does).
- A picture that should open inside another must lie above it (z-index), else it pops up at the end.
- CSS numbers: z-index as "7px" is thrown away quietly. `add()` in film.js knows the exceptions.
- The label of a bottle under cold light and warm light are two colours: warm the first one up during the zoom, or light both the same.
- Poly Haven photos of a room give most of the realism. A plain grey world looks like plastic.
- Pexels and some other sites show a human check to scripts: don't fetch pages there.
- VoiceStudio rejects takes that only differ in "ninety dollar" / "$90": `voice/make.sh` finishes them anyway, read the report.
- Two words he can't say well in the clone: write them as they sound in the part file ("Roolin"), and put the right spelling in `lines.py` with `SOUNDS_LIKE`.
- Long runs outlive a turn: start them in the background and say when they will be done.
