# Places

Metres; y is up, the camera starts on the +z side.

## The ground map (what stands where)
`mapOut()` makes one map of everything solid around the people, seen from above: cells of **20 cm**, each with the triangles that lie over it. It is made once, from how the
world is at second 0, and only within 9 m of where people are or walk to.

**Why not rays:** a ray through a forest with 100,000 blades costs milliseconds, and one moment of a scene asks hundreds of times (every seat, every step, every carried cup). With rays a moment
took 50 to 200 ms, with the map 1 to 3 ms.

| question | call |
|---|---|
| how high is what stands here, between two heights | `topAt(x, z, from, to, but)`; null = nothing |
| the same for slats, gaps and edges | `topNear(…, r = 0.02)` |
| how high must a thing this wide be to pass over it, with a slope before every edge | `clearOf(x, y, z, wide, but, cap)` |
| which thing is the seat or table here | `whatAt(x, z, y)` |
| what stands somewhere else by then (doors that open) | `movedAt(t)` |
| can somebody stand here, walk there, get there around things | `free`, `wayTo`, `route` |

What moves is not in the map: doors are checked with `movedAt`, people with their distance.
Things that are held by somebody are given as `but`, or a cup is lifted over itself.

## Putting things on things
- `at: [x, height, z]` is the point a thing **stands on**: bench seat 0.42, table 0.75, counter 1.0, bed 0.52.
- Something small that hangs up to a few centimetres above or sinks into a surface is put right, and the check tells the right numbers: use them in every scene.
- Something inside something: `{ in: mug, at: [0, 0.05, 0] }`. It then moves with it.

## Land, road, car
- `mountains forest meadow lake waterfall mist clouds` make their own ground (`land()`), so leave `floor` out. One place is built by one function and is the same in every scene.
- Layers for depth: person at z 1 to -8, lake around -14, waterfall -27, forest `clear: 15` or more, mountains `clear: 80`.
- `w.road({ points: [[x, z], …], w: 3.6 })`: the land is made **level along the road** and rises beside it, the road lies on it, grass keeps off it, the edge is gravel that begins under the ground. Never build a road from boxes: it cuts through hills or floats.
- `w.drive(car, road, { from: 0, to: 0.6, at, dur })`: on its own side (22 percent of the width from the middle), nose ahead, wheels turned by the way. `road.at(u)` gives the place for camera and trees.
- Grass is made of cards in the wind and follows the real outline of what stands in it; people, logs and cabins press it down.

## Houses and rooms
- `const c = w.cabin({ at, turn })` has its **own** door (`w.to(c, { open: 1 }, at, 0.8)`) and a warm room behind it. Out they come: start at `c.spot("inside")`, walk to `c.spot("door")`, then `c.spot("step")`. Never put a `door` in front of it.
- `w.room({ w, d, h, wall, floor, window })` has three walls, open to the camera. Without `window` it has one in the middle of the back wall; `window: false` for none. A door that stands in a wall gets its own opening and the window keeps out of its way.
- `w.door({ at, swing: "in" })` opens away from the people who stand in front of it. A door that opens towards them passes through them.
- Four to eight things in a room, something behind everybody outside within 4 to 12 m. An empty floor makes people look like dolls.
- A hanging lamp gives a weak cone of visible light; a strong one lies like milk over who sits behind it.

## Surfaces
Eight scans from Poly Haven (CC0): `jersey denim linen oak leather concrete rock asphalt`. Only their relief and their light and dark are used, the colour comes from the palette. They are loaded once and shared; the first picture
is drawn again when they are there. Clothes: jersey for tops, denim for trousers. Too strong a relief makes a person look like a rug: keep it so fine that it is only seen in a close-up.
