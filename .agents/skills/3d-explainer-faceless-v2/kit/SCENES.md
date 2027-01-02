# How every scene of this film is built (each agent reads this first)

Realistic Blender scenes, made in code, for one vertical film (1080x1920, 30 fps) that is ONE continuous zoom: each scene is entered and left through a point on screen.
Folder: `human/`. Work only in YOUR OWN new files. Never edit person.py, cast.py, props.py, parts3d.py, groom.py, anim.py, another scene, `film/`, `film.json` or `voice/`.

## The owner's rules (never drift from these)
- One take. No cuts, no jumps, no sliding between pictures. We zoom INTO a point (a letter, a screen, a tag, a face, steel) and the next scene is inside it, or we zoom OUT of a point. So the point your brief names must be big, clean, flat to the camera and steady.
- Slow and calm. One clear hero per scene, in the middle, big. A viewer must get it with the sound off in one second.
- Realistic, never cartoon, never stock footage of people. Same people, same place, same wood, same light in every scene. Hands really hold things.
- The picture shows exactly what the words say. Nothing untrue, no brand logos unless the brief asks for the real one, nothing extra, no captions (they come later).
- Show output fast. No rounds of checks, no tests, no reviews, no extra agents.
Look once at `~/Movies/3d-explainer-assets/look/reel 1 overview.jpg` and `trial reel overview.jpg`: that is the quality and the look.

## Read, in this order
`starter.py` (the shortest full scene, copy it), `parts3d.py`, `cast.py`, `props.py`, then the scene in `references/objects.md` (in the skill) that is closest to yours.

## People
`Actor(k, at=(x,y), turn=deg, z=0, hairs=1)`; k = YOU (business owner, beard, blue shirt), W (woman, green sweater), M (man, grey polo). New people: `references/people.md`. turn 0 looks at the camera (-y).
Per frame: `a.start()`, small `rot()` sways, `a.look(point, .84)`, `a.fingers(side,name)`, `a.reach(side,(name,hframe(point,fingers_dir,index_side_dir)),elbow_pole)`, `a.save(f)`. Then `a.ready(FR)`. Objects: `keyobj(o,f,M)`.
In step(f): `a.expr(t, blink_times, mouthSmile=..., cheekSquint=..., browInnerUp=..., jawOpen=...)`, `bpy.context.view_layer.update()`, `a.follow()`.
TOO FAR = a hand cannot reach: move the thing or the person closer, or lean (`rot(rig,'spine03','X',+deg)`). Arms are about 0.5 m. Nobody is ever frozen: sway, breathe, blink, look around. Adults only.

## Camera and light
`View()` for a level camera straight in front (flat things stay upright rectangles) or `camera(loc,target,fov_in_metres,distance,fstop,focus)`. At most a slow push of 2 to 6 %. Hero inside x 100-980; no faces or key objects at y 1330-1500 (captions); leave free space where the brief asks for a thought bubble.
Light: `day_light()` or the recipe of the scene you copy. `S.render.use_motion_blur=False` always.

## Time
Script arguments: `W H SAMPLES OUTDIR FRAMES OPTIONS`. `T0` = film second of frame 0, t = T0 + f/30. All actions in film time, landing on the spoken word (start 0.1 to 0.3 s before it).

## The door
One flat shape, steady in the last 20 frames, where the next scene opens: round or an upright rectangle, at least 150 px wide, centre inside x 250-830 and y 450-1200, nothing in front of it. Or a plain patch for a colour match (steel to steel): at least 50 x 90 px of one even colour.

## What you hand over
1. The script. 2. `out/NAME.json`, for EVERY frame, in 1080x1920 pixels: `{"0":{"door":[x,y,r]}}` or `{"door":[x0,y0,x1,y1]}`, plus what the brief asks for (`write_track`, option `dict(track=1,h=.02)`).
3. LAST, when you are happy: `jobs/NN_NAME.job`, one line: `NAME|COUNT|LAST|SCRIPT.py|1080|1920|46|range(0,N,2)|{}` (every second picture, so COUNT = N/2 rounded up, LAST = N). A still: `NAME|1|1|SCRIPT.py|2700|4800|56|[0]|{}`. Never start a long render yourself.

## Looking
Only `./btest.sh SCRIPT.py 540 960 24 "$PWD/out/NAME_t" "[f1,f2,f3]" "dict(h=.4)"` (one at a time for everybody, it waits its turn, 20 to 60 s), then `~/.local/share/onetake/.venv/bin/python sheet.py out/NAME.jpg out/NAME_t/*.jpg` and Read it. Two or three looks, then hand over.
Fix what a viewer would notice (broken hands, things floating, hidden faces, wrong light), leave the rest. Never kill Blender processes you did not start.
