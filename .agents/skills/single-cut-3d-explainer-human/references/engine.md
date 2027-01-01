# The zoom engine (`film/zoom.js`, `window.ZM`, called `Z` in the steps)

A flat, endless zoom on one 2D canvas, so words stay sharp at any size. Every level is a world of its own; it sits inside a **door** of the level before it and opens out of it.
The 3D part (his clip, the flight, the laptop, the way back) is `human-to-3d`; `story.js` hands over to the zoom at the moment the laptop's screen fills the picture, at exactly the same size.

```js
// film/steps/s2.js
LV.push(async Z => {
  const im = await Z.img('rec/results.jpg');                       // load once, here
  Z.level({ id: 'results',
    open: [8.25, 9.15],                                            // the door opens and the zoom dives (film seconds)
    door: { x: 1796, y: 712, w: 266, h: 62, r: 31 },               // where this level sits, in the units of the level BEFORE
    page: [0, -204, 3210, 2300], bg: '#eef2f6',                    // its own world: pixels of a recording, css px of a page, or plain frame px
    focus: [1065, 1194],                                           // the point that lands on the eye point
    keys: [[9.15, 1.80], [13.22, 2.0]],                            // frame px per unit. First key = [end of opening, size on arrival]; always a little bigger later
    pan: [[31.0, 215, 266], [32.1, 236, 178]],                     // only if the focus must drift inside the level
    draw(x, t, s) { x.drawImage(im, 0, 0); },                      // draw in your own units; x is already placed
    slot: t => ({ big: '104,044', title: 'Keyword map', lines: ['every search gets its own page'], a: Z.win(8.6, 10.2, t), arrow: 1 }),   // the fixed place for words at the top
    clicks: [8.24] });                                             // an orange ring at the eye point
});
```

- **Chain:** levels follow each other in the order of the files in `config.js`. The engine places the small world so that it covers its door completely, and lets the door drift to the eye point while it opens.
- **Cover the frame:** on arrival the page must reach from x -540 / s to +540 / s and y -720 / s to +1200 / s around the focus. Give `page` more room than the picture has (`bg` fills it), put `Z.bar` (browser bar) above recordings.
- **The next door** must really be drawn where the next level says it is. Same words inside and outside.
- **Pure function of `t`.** No clock, no random numbers, nothing kept from the last call: two browsers render every second frame each. Heavy still things go into an off-screen canvas once.
- **Words from the voice:** `Z.say(3, 'map')` = the second at which he says "map" in line 3 (from `window.SAID` in `timing.js`).
- **Frame pixels inside a level:** `x.save(); x.setTransform(1, 0, 0, 1, 0, 0); ... x.restore();`
- **Helpers:** `Z.out`, `Z.io`, `Z.sm(a, b, t)`, `Z.win(a, b, t, in, out)`, `Z.spring(t - t0)`; `Z.font(x, px, weight, family)`, `Z.fit(x, text, maxWidth, px, weight, family)`, `Z.rr`; `Z.wheel(x, position, i => ({ k, v, c }))` a drum of rows that turns through the eye point, its middle row is 1000 x 162; `Z.bar`, `Z.star` (Claude), `Z.search`, `Z.arrow`. Families: `Z.UI`, `Z.GS` (Google Sans), `Z.MONO`.
- **`Z.hud = (x, t) => {}`** stays in its place until the last frame, also over him: keyword and link.
- **Always there:** a soft dark ground under the captions from y 1130 on, a light shade at the sides. Keep what matters above y 1130.
- **`config.js`** holds all times: hook, flight, handover, way home, the pages seen again on the way out, caption heights.

## Looking at it while you build

```bash
$PY tools/vstills.py film/comp.html look/a.jpg 8.3,8.6,8.9,9.2 4 430              # times, columns, width of a tile
$PY tools/render_gpu.py film/comp.html --out out/part.mp4 --t0 8 --t1 14 --shutter 110 --gap 2.5 --samples-min 1 --samples-max 28
```

Look inside the openings too: two or three pictures per door are enough.

## Traps
- The laptop's screen is 344.6 x 231.7 mm. With the wrong height the picture jumps 15 px at the handover.
- A light line, glow or white label disappears on a white page: use full colour, not added light.
- Numbers and labels at the top cover what lies under them: start the content at y 400 while a label is up.
- Pages that rush by need 0.8 s each to be read. With 0.5 s nobody reads them.
- The eye point must never be empty. If a title waits for its turn, it waits there.
- Recordings: 120 fps screen recordings are big; take 5 to 8 pictures a second (`ffmpeg -i rec.mov -vf fps=8 -q:v 2 rec/a%03d.jpg`).
