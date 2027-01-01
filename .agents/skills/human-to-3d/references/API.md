# The engine (`film/handoff.js`, on top of film3d's `film.js`)

Units: metres, seconds. World: 0 is the object, x right, y up, z towards the person using it. Everything must be a pure function of `t`: no clocks, no `Math.random()`.

## The plan

```js
await H3D.load({ me: 'clips/me/join_284', friend: 'clips/friend/join_40' });      // one or more rooms made by room.py
const F = H3D.plan([
  { live: 'me', from: 0.66, to: 'join', speed: 1.10 },                             // clip seconds; 'join' = the join frame of that room
  { fly: 'me', for: 1.25, slow: 0.9, set: (u, t) => ({ him: 1 - u }) },              // the camera leaves; slow = seconds he takes to stop; set = see below
  { world: 8 },                                                                    // 3D only
  { back: 'me', for: 1.1 },                                                        // or another room with the same object in it
  { live: 'me', from: 'join', to: 5.25, speed: 0.5 } ]);
// he can come back in the middle and the camera can leave again: his quiet frames run to and fro, and he is on the join frame again after `for` seconds
// { live: 'me', from: 'join', for: 5.3, sway: [276, 315], zoom: t => [1.05, .62, .42] }, { fly: 'me', for: 1.25 }, { world: 10 }, { back: 'me', for: 1.2 },
// { live: 'me', from: 'join', for: 3.9, sway: [276, 315], speed: .34, free: true }        free = the last shot, it does not have to return to the join
F.fly[0] // take-off,  F.world // [start, end],  F.back[1] // landing,  F.dur
```

## The film

```js
H3D.film({ cam: [...], look: t => ({...}), busy: t => 6, probe: t => [[x,y,z]], env: { room: 1.1, dark: .55 }, async world(g, H) { ...; return { update(t, { w, s }) {} }; } });
```

- `cam`: keys `{ t, real: 'me' }` (the phone's own pose and speed) or `{ t, p: [x,y,z], l: [x,y,z], fov, roll, ap, focus, ease, stop, shake }`. Smooth curves through the keys, no overshoot. `ap` 0.05 to 0.15 with
  `focus` in metres = focus blur. The first and last key of a flight are always `real`.
- `w` runs from 0 (real) to 1 (all 3D): multiply your lights and haze with it. `H.mix` is the same number.
- `look`: `bloom, vig, sat, con, ca, grain, ex, gain, lift, flash`. They fade in with `w`; over real footage the grade is exactly nothing (only bloom of real 3D lights).
- `GlowCap.opts`: `cloud: .95` puts a soft dark cloud behind the captions where the 3D picture is bright, `keyed: true` keeps your own line breaks (the 4th value of a word).
- `busy` / `probe`: more motion-blur samples when things fly that the camera does not (pixels a frame, or points that move).

## What the room does on the way (`set` overrides any of it; u = 0 real, 1 all 3D; on the way back it runs 1 to 0)

`keep` the object still painted on the wall behind · `seen` / `behind` the real pixels on the 3D twin, where the phone saw it / where he covered it · `isle` loose parts of him leave · `him` him ·
`tear` cut him at depth steps (0) · `reach`, `soft`, `dim` the light: everything further than `reach` metres from `centre` falls to `dim` · `lamp`, `lampC`, `lampP` a light from the object onto him and the room.

## Objects

`const o = await H.object('macbook16')` gives `group`, `parts.lid.set(degrees)`, `screen.draw((x, w, h) => {})`, `screen.picture(url)`, `screen.bright(v)`, `def`. `H.rooms.me.paint(o.group)` puts the real pixels on it:
call it once, in the pose it has at the join, before you move anything. `H.rooms.me.screen` is the real screen, straightened. Meshes with `userData.noPaint` are left alone.

`objects/NAME.json`: `points` (named corners), `edges`, `faces` (flat sides: `deck` is the foot it stands on), `parts` (hinges: node in the GLB, pivot, axis, rest angle), `screen`, `colours`, `hide`, `model` + `unit`, `credit`.

## The toolkit (`film/stage.js`, `window.S`)

Places are given in the picture, so nothing has to be guessed: `S.pin(t, x, y, metres)` is the point in the world that stands at pixel x, y at time t. `S.at(t, point)` goes the other way, `S.ppm(t, metres)` = pixels a metre.
`S.label([[text, px, weight, colour]], { t, pin: [x, y, d] })` words with real pixel sizes that face the camera (`.show(0..1)`), `S.def(name, lines, ..)` a yellow word with its meaning, `S.shade(label)` a soft dark cloud behind it,
`S.arrow(a, b, bend).draw(0..1, opacity)` (both ends at the depth of the thing it points at), `S.count(..).draw('268')`, `S.slab(w, h, texture, { back, basic })` a page or card with round corners (`basic: true` = no lamps needed, for his room),
`S.pill(text)` a typed search, `S.outline`, `S.ring` (`solid: true` over white), `S.glowcard`, `S.logo(file.svg, material)` a solid logo, `S.trail`, `S.curve`, `S.swarm(words, n, homes)`, `S.browser`, `S.w(line, 'word')` = when he says it (needs `window.SAID`).

## In his room, while he talks

`H.inRoom.add(mesh)`: seen through the tracked phone camera, behind him, in the clip and in the flight. `H.line(points, { r, color, power, tail, closed })` is a tube of light: `.head(0..1.5)` runs a spark along it, `.glow(0..1)` keeps it lit. `solid: true` for lines over white.
Anything can stand there, not only lines: pages that sail round behind his head, a clock, the word to comment. Give it `basic` materials (the lamps are off there) and place it with `S.pin(landing time, x, y, d)`; his laptop is about 0.7 m away,
his face 0.26. His real screen shows anything you draw on the 3D one: a copy of the screen mesh in `H.inRoom`, half a millimetre in front, with the same texture. `H3D.film({ ar: t => 14 })` gives those things motion blur.

## From film3d

`K.model, K.gltf, K.mesh, K.rbox, K.std, K.glow, K.canvas, K.tex, K.spot, K.point, K.beam, K.dust, K.people, K.ik, K.spring, K.pulse, K.k, K.rng` and the rest: `../film3d/references/API.md`. Not used here: `K.set`, `K.cam`, `K.makeJoins`.
Glow: colours above 1.5. Screens and captures: `MeshBasicMaterial`, `toneMapped: false`, colour about 0.8 so white paper does not burn.

## Commands

```bash
$PY tools/vstills.py film/comp.html look/a.jpg 3.7,3.9,4.2 3 540      # stills: times, columns, width (540 = half size)
$PY tools/dbg.py "[KIT.dur, H3D.F.all]"                                # errors + any expression
$PY tools/render_gpu.py film/comp.html --out out/part.mp4 --t0 3.4 --t1 5.2      # a piece, in seconds
$PY tools/still.py out/cover.png 8.4 "nocaps=1"                        # one clean full-size still
```
