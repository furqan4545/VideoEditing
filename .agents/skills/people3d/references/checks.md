# Checking

## 1. In words: `node scripts/faults.mjs <film> [scene1 …]`
Plays the scene every 0.15 s without drawing (under a second) and says what an eye would stumble over. It is `Kit.faults(id)` from the kit. What it reports:

| sentence | do |
|---|---|
| stands inside something 0.42 m high | move them; for a seat let them sit on it |
| two people stand inside each other | 0.95 m apart |
| the left wrist is bent 80 degrees | stand closer or more in front of the thing, other hand |
| the hand goes into the head | `tuck`, or bring it lower |
| stands between the camera and what it looks at | other `yaw`, or other side |
| hangs in the air, no hand is on it | give it a place to stand, or `put` it |
| the hand does not reach: 9 cm are missing | closer, in front of it, or more time |
| sits on nothing | a seat at the same `at` |
| something solid stands between the two | open the door the other way |
| handing over is awkward | face to face, 0.95 to 1.1 m |
| too little time, do it 0.6 s later | later, or start closer |
| has been moved to [x, y, z] | use these numbers in every scene |
| needs a hand that is full | put something down before |

It does not see: faces, light, hair, gestures without contact, arms through the own body, anything that is only ugly.

## 2. With the eyes: `node scripts/shot.mjs <film> out.jpg 2.8 3.0 3.2`
Full size (1080 for each moment) unless `--wide` is given. Three or four moments fit in one picture. Take the moment of contact, 0.2 s before and after. For the kit itself put a second camera into a test scene: `yaw: 18` and `yaw: 78`, `wide` 1.3 to 1.9 for a body, 0.4 to 0.6 for hands.
Crop with ffmpeg when something is small: a fault you cannot see clearly is a fault you have not checked.

## 3. The tests: `node --test --disable-warning=ExperimentalWarning tests/*.test.ts`
They load the kit without a browser (`tests/world.ts`) and look at numbers. A new test is short:

```ts
test('what must be true, in plain words', () => {
  const w = stage(), a = w.person({ at: [0, 0] }), cup = w.cup({ at: [0.1, 0.75, 0.5] })
  w.table({ at: [0, 0.6] })
  a.take(cup, 1.5)
  w.seek(2.5)
  assert.ok(palm(a, 'R').distanceTo(at(cup)) < 0.12)
})
```
Loop over heights (1.2, 1.7, 1.95), both hands and several seats: most faults only show at the ends. Reusable: `a.spotAt(t)` (place, direction, shoulders), `a.frame.sh`, `a.bends`, `w.goods`, `worst(w)` (biggest sudden change of speed in mm, for jumps).

## 4. A change in the kit
1. Reproduce the fault with a test or a picture. 2. Repair the rule. 3. `node --check`, tests. 4. Draw that scene once, front and side. 5. `faults.mjs` over two or three old films: new alarms are usually wrong alarms. 6. Done; no further rounds.

Speed: 1 to 3 ms for a moment, 0.1 to 0.25 s for the first one. When it gets slower, somebody asks the scene with rays instead of the ground map.
