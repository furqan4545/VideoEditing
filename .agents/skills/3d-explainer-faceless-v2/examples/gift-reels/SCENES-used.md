# Gift reel: how every scene is built (read this first)

Realistic Blender scenes, made in code, for one vertical film (1080x1920, 30 fps) that is ONE continuous zoom: each scene is entered and left through a point on
screen. The owner loves the look. Match it exactly. Folder: this one (`human/`). Work only in YOUR OWN new files; never edit cast.py, props.py, person.py, groom.py,
anim.py, *_final.py, love.py, gift2.py, or anything in `../board/`.

## The owner's rules (never drift from these)
- One take. No cuts, no jumps, no sliding between pictures. We zoom INTO a point (a letter, a bottle, a face, steel) and the next scene is inside it, or we zoom OUT of a point. So the point your brief names
  must be big, clean, flat to the camera and steady.
- Slow and calm. One clear hero per scene, in the middle, big. A viewer must get it with the sound off in one second.
- Realistic, never cartoon, never stock footage of people. Same people, same new kitchen, same wood, same light as the scenes you read. Hands really hold things.
- The picture shows exactly what the words say. Nothing untrue, no brand logos except the real cover the brief asks for, nothing extra.
- Show output fast. No rounds of checks.
Look at `clips/kit/0112.jpg`, `clips/din/0031.jpg`, `clips/love/0021.jpg` once: that is the quality and the look.

**Read, in this order:** `love.py` (shortest full scene), `cast.py` (people), `props.py` (bottle, knife, knifebox, WineGlass, box, tex_mat, mat, lathe, spl, image_mat),
`kitchen_final.py` (kitchen_set(), three people, handing something over), `dinner_final.py` (reusing kitchen_set, night light). Copy their shape.

## People
`Actor(k, at=(x,y), turn=deg, z=0, hairs=1)`; k = YOU (business owner, beard, blue shirt), W (customer, green sweater), M (her husband, grey polo). New people: add
`cast.SPEC['X']=dict(macro=..., skin=..., tone=..., face=SM(.6), clothes=...)` in your own file before building them (`import cast`). Clothes, hats and glasses are in
`blender-home/extensions/.user/user_default/mpfb/data/clothes`; skins next to it. team.py shows B (young man) and C (old man, glasses) with their hair. cast.Actor only grows
head hair for YOU, W and M, so for new people append your own hair to `a.hs` right after creating the actor (haircut / brows / moustache from groom.py, see team.py).
turn 0 looks at the camera (-y). Poses per frame: `a.start()`, small `rot()` sways, `a.look(point, .66)`, `a.fingers(side,name)`, `a.reach(side,(name,hframe(point,fingers_dir,index_side_dir)),elbow_pole)`, `a.save(f)`.
Then `a.ready(FR)`; objects get `keyobj(o,f,M)`. In step(f): `a.expr(t, blink_times, mouthSmile=..., cheekSquint=..., browInnerUp=..., jawOpen=...)`, `bpy.context.view_layer.update()`, `a.follow()`.
It prints TOO FAR when a hand cannot reach: move the thing or the person closer, or lean (`rot(rig,'spine03','X',+deg)`). Arms are about 0.5 m.
People are never frozen: sway, breathe, blink, look around. Adults only. No text on screen except real things (signs, labels, covers). No captions: those are added later.

## Camera and light
`camera(loc,target,fov_in_metres,distance,fstop,focus)`; vertical picture. Calm: at most a slow push. Keep the middle 1080 x 1920 readable, hero in the middle, nothing
important outside x 100-980. Captions will sit at y about 1400, so no faces or key objects there. Leave free space where the brief asks for a thought bubble.
`S.render.use_motion_blur=False` always. Real materials: wood/metal/glass from props.py, free scans with `python3 getph.py NAME` (Poly Haven, then `load_ph(NAME)`), HDRI light in `hdri/` (download more from
dl.polyhaven.org/file/ph-assets/HDRIs/hdr/4k/NAME_4k.hdr), 3D models in `~/Movies/film3d-assets/glb` (`load_glb(NAME)`). Only free CC0 / already downloaded things. Nothing paid.

## Time
Script arguments like love.py: `W H SAMPLES OUTDIR FRAMES OPTIONS`. `T0` = film time of frame 0, t = T0 + f/30, all actions in film time.

## What you hand over
1. The script. 2. `out/NAME.json` with the pixel positions the brief asks for, for EVERY frame (1080x1920 pixels, keys "0","1",...), written when the script gets `dict(track=1,h=.02)` (see kitchen_final.py).
3. A job file `jobs/NN_NAME.job`, one line: `NAME|COUNT|LAST|SCRIPT.py|1080|1920|46|range(0,N,2)|{}` (people on every second picture, so COUNT = N/2, LAST = N). Stills: `NAME|1|1|SCRIPT.py|2700|4800|56|[0]|{}`.
Write the job as the LAST thing, when you are happy. The queue renders it. **Never start a long render yourself.**

## Looking
Only through `./btest.sh SCRIPT.py 540 960 24 "$PWD/out/NAME_t" "[f1,f2,f3]" "dict(h=.4)"` (one at a time for everybody, it waits its turn; 20 to 60 s). Put the pictures on one sheet with
`~/.local/share/onetake/.venv/bin/python sheet.py out/NAME.jpg out/NAME_t/*.jpg` and look at it with Read. Two or three looks per scene, then hand over. Speed matters more than perfection:
fix what a viewer would notice (broken hands, things floating, faces hidden, wrong light), leave the rest. No tests, no reviews, no extra agents. Never kill Blender processes you did not start.
