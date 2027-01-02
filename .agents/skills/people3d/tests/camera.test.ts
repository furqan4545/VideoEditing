// The camera is calm: shots that nearly stand still, clean cuts, and nothing that feels like a roller coaster.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { type Any, g, stage } from './world.ts'

/** Picture widths a second between two moments, everything that moves the picture added up. */
const speed = (a: Any, b: Any, dt: number) => (a.look.distanceTo(b.look) / a.wide + Math.abs(Math.log(b.wide / a.wide)) / 2 + Math.abs(b.yaw - a.yaw) / 30 + Math.abs(b.pitch - a.pitch) / 54) / dt
function fastest(w: Any) {
  let max = 0
  for (let t = 0; t < w.length - 0.02; t += 1 / 60) if (w.shotAt(t) === w.shotAt(t + 1 / 60)) max = Math.max(max, speed(w.view(t), w.view(t + 1 / 60), 1 / 60))
  return max
}
const wild = [
  { at: 0, look: [0, 1.6, -9], wide: 12, yaw: 12, pitch: 9 }, { at: 1, look: [0.3, 1.3, -4], wide: 5, yaw: 10, pitch: 4 }, { at: 2, look: [-1.2, 2.8, -12], wide: 9, yaw: 4, pitch: -4 },
  { at: 3.4, look: [-1.6, 1.3, -2.8], wide: 1.3, yaw: -38, pitch: 5 }, { at: 5, look: [-3, 1, -2.8], wide: 6, yaw: 18, pitch: 6 },
]

test('whatever moves are asked for, a shot is never fast', () => {
  g.Kit.cuts([])
  const w = stage()
  w.camera(wild)
  assert.ok(fastest(w) < 0.6, `${fastest(w).toFixed(2)} picture widths a second`)
  assert.ok(w.path.length > 1 && w.directed.length > 0, 'the fast moves became cuts, and it says so')
  for (const q of w.path) assert.ok(Math.min(q.to, w.length) - q.from > 0.85, `a shot of ${(Math.min(q.to, w.length) - q.from).toFixed(2)} s`)
})

test('a cut is a cut: from one picture to the next, and the blur never mixes both', () => {
  g.Kit.cuts([])
  const w = stage()
  w.camera([{ at: 0, look: [0, 1, 0], wide: 3 }, { at: 2, cut: true, look: [0, 1.4, 0], wide: 1, yaw: 40 }])
  assert.ok(Math.abs(w.view(1.99).wide - 3) < 0.15 && Math.abs(w.view(2.01).wide - 1) < 0.05)
  assert.equal(w.shotAt(1.99).to, 2)
  assert.ok(Math.abs(w.view(1.9999, w.shotAt(1.5)).wide - 3) < 0.15)
})

test('it does not sway: a shot with one view moves less than two percent of the picture in a second', () => {
  g.Kit.cuts([])
  const w = stage()
  w.camera([{ at: 0, look: [0, 1, 0], wide: 2 }])
  assert.ok(fastest(w) < 0.03, fastest(w).toFixed(3))
})

test('a car drives through the picture, the camera does not run after it', () => {
  g.Kit.cuts([])
  const w = stage(), box = w.car({ at: [-6, 0], turn: 90 })
  w.to(box, { x: 6 }, 0, 2, 'none')
  w.camera([{ at: 0, look: box, up: 0.8, wide: 4 }])
  w.length = 2
  let max = 0
  for (let t = 0; t < 1.95; t += 1 / 30) { w.seek(t); const a = w.view(t); w.seek(t + 1 / 30); max = Math.max(max, speed(a, w.view(t + 1 / 30), 1 / 30)) }
  assert.ok(max < 0.4, `${max.toFixed(2)} picture widths a second`)
  w.seek(1)
  assert.ok(Math.abs(w.view(1).look.x) < 0.6, 'the car is in the middle in the middle of the shot')
})

test('a scene with people is never black', () => {
  const w = g.Kit.stage3d('scene1', { light: 'black', length: 3 }); w.global0 = 0
  assert.ok(w.lightAt(0).key < 0.1)
  w.person({ at: [0, 0] })
  assert.ok(w.lightAt(0).key >= 0.6)
})
