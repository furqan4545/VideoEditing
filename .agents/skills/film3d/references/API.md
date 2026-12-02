# film3d engine: how to write a film

A film = `film/timing.js` (the voice) + `film/sets/*.js` (places) + `film/sets/index.js` (`window.SET_FILES = ['common', ...]`).
Every value is a pure function of time `t` (seconds): the renderer seeks it. Never use clocks, random() or state that
only works forwards. Use `OM.rng(seed)` / `K.rng(seed)`.

## A set (one place)

```js
K.set('lag', { t0, t1, join: 'flash' /* optional */, look: { bg, fogC, fog, exposure, env, envI, bloom: [strength, radius, threshold], vig, sat, con, gain, lift, busy },
  async build() { const g = new THREE.Group(); ...; return { group: g, update(t, pose) { ... } }; } });
K.cam('lag', [{ t, p: [x,y,z], l: [x,y,z], fov, roll, ap, focus, shake, ease }, ...]);   // camera keys: position, look-at
```

- `t0`/`t1` of neighbours must be equal. The engine blends every such join over 0.22 s while both cameras keep moving
  (`K.makeJoins`). `join: 'flash'` = you hide that join yourself with `K.flashC` / `K.flashO` (0..1) set in both updates.
- `K.set('x', { share: 'hall', t0, t1, look, update })` reuses another set's group; it must come after that set.
- Camera: monotone cubic through the keys (no overshoot); `ease: 'cubicIn'` on the LAST key makes a whip or a dive out.
  `ap` (0.00004 to 0.0006) + `focus` (metres) = depth of field; leave it out for none.
- Meshes with `userData.soft = true` are skipped in the depth-of-field pass (glows, beams, dust, transparent planes).
- Times: `K.L('key')` = [start, end] of a line; `K.Wt('key', 'word', nth)` = start of a word; `K.We` = its end. A word that
  does not match falls back silently to the line start, so check the spelling in `timing.js`.
- `K.event(t, kind, note, dur)` for sound (or a separate cues.py as in the example). `K.pending.push(promise)` for images.

## Helpers

`K.k(a, b, t, ease)` 0..1 between two times, `K.sm` smoothstep, `K.seg` linear, `K.spring(dt, freq, damp)`, `K.pulse(t, at, up, down)`,
`K.win(a, b, t, fade)`, `K.clamp`, `K.lerp`, `K.trk`.

Models: `await K.model('gpu', { size: 0.3, axis: 'x', rot, ground, map: mesh => {} })` (a holder scaled in metres,
`userData.size`); `K.instance(holder, n, i => K.mat4(pos, ry, scale, rx, rz), { cast })`; `K.box3`.
Geometry and materials: `K.mesh(geo, mat, pos, rot)`, `K.rbox(w,h,d,r)`, `K.std(color, rough, metal, opts)`, `K.glow(color, intensity)`,
`K.canvas(w, h, x => {})` (a texture; its 2D context is `userData.g`), `K.tex(url)`, `K.hdr(url)`, `K.gltf(name)`, `K.fbx(url)`.
Light: `K.spot(color, intensity, pos, look, { ang, pen, sh: 2048 })`, `K.point(color, i, pos, dist)`, `K.beam(color, opacity, from, to, r0, r1)`,
`K.dust(n, box, { size, o })`. Interiors: spots 10 to 60, stages 100 to 500, huge halls 500 to 1500; check for blown whites.

Shared (common.js): `K.mac({ w, hi })` and `K.pc({ w })` (front +Z; `userData.draw(fn)`, `.bright(v)`, `.glow(v)`; the PC's `userData.spin(a)`
draws an update ring, `userData.scr` is its screen), `K.logo3d('apple'|'openai'|'win', mat, depth)`, `K.apple` / `K.winP` (paint on a canvas),
`K.wall` (a wallpaper painter), `K.codeTex(seed)`, `K.halo(color, r, o)`, `K.tux(scale)` (`userData.flap`), `K.floor(w, d, opts)`,
`K.trail(points, r, color, i)`, `K.arena({ c1, c2, r, h, dots, bars, i })` (the lit backdrop that stops a place being a black void).

## People (Microsoft Rocketbox, MIT)

```js
const p = await K.people.make('Female_Adult_13', ['m_sit_table_breathe_01', 'm_walk_neutral_01']);
p.group.position.set(...); p.group.rotation.y = Math.PI;                        // they face +Z
p.at({ m_sit_table_breathe_01: { t, w: 1, loop: true } }); p.group.updateMatrixWorld(true);
K.ik(p, 'L', [x,y,z], [pole], weight); K.ik(p, 'R', ...); K.look(p, [x,y,z], 0.6); K.bend(p, 'Bip01_Spine1', [1,0,0], 0.2);
```

Facing +Z their left hand is on +X. Seated at a desk: person at z 0.52 turned by PI, laptop at z -0.02, hands at y desk + 0.045,
z 0.13. Walk clips stay in place (root drift removed): stride 1.2 m per 1.2 s, so move the group at t * 1.0 m/s, or play the clip faster.
Crowds: `await K.people.bake(name, anim, time)` or `bakeX(name, anim, time, I => { pose })`, then one InstancedMesh per mesh
(see `examples/reel53/sets/hall.js`, `hallb.js`, `games.js`). Attach a prop to a hand or head: read the bone's world position each frame.
A rigged skeleton can copy a person's pose: `send.js` (retarget by bone directions).

## Commands (from the project folder; PY = ~/.local/share/onetake/.venv/bin/python)

```bash
PY tools/vstills.py film/comp.html look/a.jpg 0.4,1.2,3 8 270 "only=hall,apps"   # contact sheet: times, columns, width, sets
PY tools/view.py look/models.jpg gpu,desk,city                                   # models alone, with their sizes
PY tools/dbg.py "expression" "only=hall"                                         # console errors + a JS expression
PY tools/captions.py                                                             # place the captions -> film/capplan.js
PY tools/render_gpu.py film/comp.html --out ~/Movies/out/draft.mp4 --samples-min 4 --samples-max 8     # draft, 1.5 to 2 min for 90 s
PY tools/render_gpu.py film/comp.html --out ~/Movies/out/film.mp4 --samples-min 10 --samples-max 28    # final, about 3 min for 90 s
tools/check.sh out/film.mp4 11.5 24.7 ...                                        # jumps, black frames, loudness, joins
PY tools/still.py out/cover.png 2.1 "only=hall&nocaps=1"                         # a clean still for the cover
```
