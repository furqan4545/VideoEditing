---
name: people3d
description: People and places in three.js that hold up at full size. Use for any 3D film, scene, reel, game or web page drawn with three.js in which people sit, stand up, walk, jump, take, hold, give, put down or drink something, hug, shake hands, lie down, sleep, drive or lift weights, and for the places around them - roads, land, grass, lakes, cabins, doors, rooms, furniture - and their light (warm lamp against cold blue, close-ups). Ships the finished kit (one JavaScript file), a starter scene, scripts that make a film folder, take full-size pictures and measure faults in words, the tests, and the list of every mistake that was made and how it is prevented. Read it before writing any code that bends a body or closes a hand, also when the project has its own kit.
---

# People in 3D

The kit in `kit/lib/3d.js` draws soft, round, toy-like people in a small lit world. Everything about bodies, hands, seats and
places is solved in it. **Use its calls. Never place a hand, a cup or a hip by hand.** Every rule here was paid for with a film
that looked wrong; the whole list is in `references/mistakes.md`.

## Start

```bash
S=~/.claude/skills/people3d
node $S/scripts/new-film.mjs myfilm $S/starter/scene.js --seconds 6   # a film folder with one scene, everything it needs inside
node $S/scripts/faults.mjs myfilm                                     # says in words what is wrong with bodies and things
node $S/scripts/shot.mjs myfilm look.jpg 1.7 3.3 4.9                  # full-size pictures at these seconds (--wide 430 for an overview)
$S/scripts/render.sh myfilm out.mp4 voice.m4a                         # the finished film, with sound, small enough to send
```

It needs `node`, `ffmpeg` and `hyperframes`, which are installed. Nothing is downloaded. An error in a scene is written into the
picture in red.

A scene file is only the lines from `Kit.stage3d(...)` on. Copy `starter/scene.js` and change it:

```js
const w = Kit.stage3d("scene1", { light: "golden" })
w.bench({ kind: "park", at: [0, 0] })
const cup = w.cup({ at: [-0.5, 0.42, 0.08] })
const me = w.person({ at: [-1.9, 1.3], turn: 90, hair: "bob", top: "accent" })
me.walk([-0.1, 0], 0, 1.5).pose("sit", 1.75, 0.8)
me.take(cup, 3.3).sip(cup, 4.6, 0.7)
w.camera([{ at: 0, look: [0, 1, 0], wide: 2.6, yaw: 25, pitch: 5 }])
```

All calls are in `kit/styles/3d.md` (people, things, places, camera, several scenes with one shared set). Read it before writing a scene.

**Another project (game, web page):** the kit makes films, every picture for a given second. For something live, load
`gsap`, three.js as `window.THREE`, `kit.js`, `3d.js` as `new-film.mjs` does and call `w.seek(t)` with your own clock, or take
the ideas from the references into your own code: grips, seats, the ground map and the checks work with any skeleton.

## The rules that matter most

1. **A scene is a pure function of time.** `seek(t)` is called several times per picture and in any order (motion blur, render
   workers), and must always give the same picture. No counters, no "previous position", no random without a seed.
2. **The thing leads, the hand follows.** First where the cup is at this moment, then the wrist from the grip on it, then the
   elbow. Never move the cup to a hand. That is why nothing floats and nothing slips.
3. **Order of every moment:** all bodies, then all things that are held, then heads, arms and legs. An arm that is worked out
   before its thing is late by one step.
4. **Say what happens, not where the hand is.** `a.give(cup, b, 3.1)`, `p.take(cup, 2)`, `p.put(cup, [x, 0.75, z], 5)`. `at` is
   always the moment of contact, so it goes on the word. `reach` is only for a hand on a shoulder, a door, a wall.
5. **A body finds its seat.** Height, front edge, backrest and table are measured on the real furniture. `at` of somebody who
   sits is the spot ON the seat. Never write a sitting height by hand.
6. **People need time.** Before `at`: 1.1 s for a table, 1.6 s for the ground, 0.6 s + 0.8 s for every metre to walk to somebody.
   1.2 s between taking and the next thing, 1.8 s when it came from the ground. Too little time is what makes arms swing through bodies.
7. **Two people stand 0.95 to 1.1 m apart**, face to face, nothing solid between them; over a counter up to 1.3 m.
8. **Real sizes, in metres**, for everything a hand touches. Seat of a park bench 0.42, table 0.75, counter 1.0.
9. **One knee for the ground, never for a table.** Below 0.5 m the knee goes down, above it only the back bends.
10. **No hand goes to a face**, except drinking and `tuck` (a flower behind the ear). Something else needs its own movement first.
11. **Two lights that disagree:** `lamplight` inside, `coldnight` outside, for the moments that matter. About half of the picture is
    dark. No lamp within 1.5 m in front of a face.
12. **Every third shot is a face or a pair of hands that fills the picture**, from within 40 degrees of the front. Nobody's back
    between the camera and what it looks at.

13. **The camera is calm.** 1 to 3 shots in a scene, 2 to 5 s each, nearly still; a new view is `{ at, cut: true, ... }` on a word. No flights, no whip
    pans, no sway. `references/light.md`, "The camera is calm".

## Which reference to open

| You are about to | Read |
|---|---|
| let somebody take, hold, give, put down, drink, or add a new thing for hands | `references/hands.md` |
| let somebody sit, get up, walk, bend, kneel, jump, look, hug, lie, drive, lift | `references/body.md` |
| build a place: land, road, car, cabin, room, door, surfaces, or place things on things | `references/world.md` |
| choose the light, the shots and the cuts | `references/light.md` |
| change the kit itself, or something looks wrong | `references/mistakes.md`, then the one above that fits |
| check a scene, run the tests, add a test | `references/checks.md` |

## Changing the kit

- Look into `references/mistakes.md` first: the obvious quick fix is often the mistake that was made before.
- Repair the rule, not the scene. It has to hold for people of 1.15 to 1.95 m, hoodie, tee and tank, left and right hand.
- Every repaired fault gets one test in `tests/bodies.test.ts` or `tests/hands.test.ts` and, when an eye would stumble over it,
  one sentence in `faults()`, so that the app notices it by itself next time.
- `node --check kit/lib/3d.js`, then `node --test --disable-warning=ExperimentalWarning tests/*.test.ts` (under half a minute).
- When the kit was changed in a project, bring it back here: `node scripts/update-kit.mjs <project>/kit <project>/test`.

## Before anything is shown

- [ ] `faults.mjs` says "nothing" for every scene.
- [ ] Every moment of contact (sitting, taking, giving, drinking, putting down, getting up) seen **at full size** (`shot.mjs` without
      `--wide`, or 700 and more), once from the camera of the film. For a change in the kit also from the side.
- [ ] The moments in between too: 0.2 s before and after a contact. Most faults live there, not in the end pose.
- [ ] The first and the last picture of every scene; the same things in the same hands across a cut.
- [ ] The camera: no `camera:` line in `faults.mjs` that you did not mean, and the pictures around every cut looked at. Still pictures hide a wild camera.
- [ ] The film has sound: `ffprobe` shows an audio line. The drawing itself has none.
- [ ] Under 30 MB for sending.

Then **send it at once**. One look per scene, repair what is seen, one more look at what was repaired, done. Do not start another
round of reviews before the person has seen the film; say plainly what is still open and ask.

## Where it comes from

The kit, the scripts and the tests are own code. The eight surfaces in `kit/surfaces` are scans from Poly Haven, CC0 (names and
makers in `manifest.json`). three.js is MIT (`kit/vendor/three-LICENSE`), GSAP has its own free licence, Montserrat is OFL. No code
from other film skills is in here (onetake, film3d, paper3d); keep it that way, because the kit is used in a paid app.
