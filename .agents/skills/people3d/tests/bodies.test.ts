// Bodies in the 3D style: taking, sitting, standing, and what the check says about a scene.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { type Any, THREE, at, g, palm, stage, two, worst } from './world.ts'

test('takes a cup from a table, drinks and puts it back exactly on the table', () => {
  const w = stage()
  const p = w.person({ at: [0, 0] })
  const cup = w.cup({ at: [-0.12, 0.75, 0.5] })
  p.take(cup, 1.2).sip(cup, 2.4, 0.4)
  p.put(cup, [0.15, 0.75, 0.5], 4)
  assert.ok(worst(w, 5) < 4)
  w.seek(1.15)
  assert.ok(at(cup).distanceTo(new THREE.Vector3(-0.12, 0.75, 0.5)) < 0.001, 'it moved before the hand had it')
  w.seek(2.6)
  assert.ok(at(cup).y > 1.25, 'it is not at the mouth')
  w.seek(4.8)
  assert.ok(at(cup).distanceTo(new THREE.Vector3(0.15, 0.75, 0.5)) < 0.003, 'it does not stand on the table')
})

test('things from the floor, from a chair, to a child, and from far away', () => {
  const reach = (w: Any, t: number) => { w.seek(t); const q = [...w.goods.values()][0] as Any, k = q.grabs.at(-1); return palm(k.who, k.s).distanceTo(k.f.at.clone().multiplyScalar(q.how.s).applyQuaternion(q.now.q).add(q.now.p)) }
  const floor = stage(), p = floor.person({ at: [0, 0] })
  p.take(floor.bag({ at: [0, 0.4] }), 1.4)
  assert.ok(reach(floor, 1.42) < 0.12)
  const chair = stage(), s = chair.person({ at: [0, 0], pose: 'sit' })
  s.take(chair.glass({ at: [-0.15, 0.75, 0.55] }), 1.4)
  assert.ok(reach(chair, 1.42) < 0.12)
  const kid = stage(), [a, b] = two(kid, 0.95, { height: 1.15 })
  const present = kid.gift()
  a.hold(present); a.give(present, b, 1.8)
  assert.ok(reach(kid, 2) < 0.12)
  const far = stage(), [c, d] = two(far, 2.2)
  const cup = far.cup()
  c.hold(cup); c.give(cup, d, 3)
  assert.ok(reach(far, 3.1) < 0.12, 'the giver does not come closer')
})

test('a bag built by hand hangs from its handle, not from its side', () => {
  const w = stage(), p = w.person({ at: [0, 0] })
  const bag = w.add(g.Kit.model({ color: 'accent', mat: 'fabric' }).box(0.42, 0.24, 0.22, { at: [0, 0.12, 0] }).tube([[-0.09, 0.23, 0], [-0.07, 0.33, 0], [0.07, 0.33, 0], [0.09, 0.23, 0]], 0.011))
  p.hold(bag, 'R')
  w.seek(1)
  const top = at(bag).y + 0.33
  assert.ok(Math.abs(palm(p, 'R').y - top) < 0.06, `the hand is ${(100 * (palm(p, 'R').y - top)).toFixed(0)} cm from the handle`)
})

test('the hand really gets to things on the ground and on tables, nothing rises towards it', () => {
  for (const [name, y, z] of [['cup', 0, 0.45], ['bottle', 0, 0.6], ['flowers', 0, 0.5], ['phone', 0.42, 0.5], ['mug', 0.75, 0.55], ['gift', 0, 0.6]] as const) {
    const w = stage(), p = w.person({ at: [0, 0] })
    const x = name === 'cup' || name === 'mug' ? w.cup({ at: [0.1, y, z] }) : w[name]({ at: [0.1, y, z] })
    p.take(x, 1.8)
    const from = (w.seek(0), at(x).y)
    for (const t of [1.7, 1.8, 1.88]) { w.seek(t); assert.ok(Math.abs(at(x).y - from) < (name === 'phone' ? 0.02 : 0.012), `${name}: comes short, the thing is ${(100 * (at(x).y - from)).toFixed(1)} cm up at ${t}`) }
    for (const t of [1.82, 1.95, 2.2, 2.6]) { w.seek(t); for (const q of [...w.goods.values()][0].grabs) assert.ok(q.short < 0.015, `${name}: the hand is ${(q.short * 100).toFixed(0)} cm away from it at ${t}`) }
  }
})

test('the same moment always looks the same, in whatever order it is asked for', () => {
  const w = stage(), [a, b] = two(w), x = w.cup()
  a.hold(x); a.give(x, b, 1.6)
  const look = (t: number) => { w.seek(t); return [at(x), palm(a, 'R'), palm(b, 'R')].flatMap(v => v.toArray()) }
  const first = look(1.7); look(4); look(0)
  assert.deepEqual(look(1.7), first)
})

test('shaking hands and a high five really touch', () => {
  const w = stage(), [a, b] = two(w, 0.95)
  a.shake(b, 1, 1.2); a.highfive(b, 3.4)
  for (const t of [1.1, 1.6, 2, 3.42]) { w.seek(t); assert.ok(palm(a, 'R').distanceTo(palm(b, 'R')) < 0.06, `${t}: ${palm(a, 'R').distanceTo(palm(b, 'R'))}`) }
})

test('everybody sits on the seat, short or tall, and rests the hands on the thighs', () => {
  for (const [seat, top] of [['bench', 0.42], ['chair', 0.43], ['sofa', 0.43], ['stool', 0.45]] as const) for (const height of [1.5, 1.74, 1.95]) {
    const w = stage()
    w[seat]({ at: [0, 0], ...(seat === 'bench' ? { kind: 'park' } : seat === 'stool' ? { h: 0.43 } : {}) })
    const p = w.person({ at: [0, 0], pose: 'sit', height })
    w.seek(1)
    const hips = p.body.localToWorld(new THREE.Vector3(0, p.num.seat.get(1), 0)).y
    assert.ok(Math.abs(hips - top) < 0.05, `${seat}, ${height} m: sits at ${hips.toFixed(2)} on a seat of ${top}`)
    for (const s of ['L', 'R'] as const) assert.ok(palm(p, s).y > top + 0.055 && palm(p, s).y < top + 0.3, `${seat}, ${height} m: the ${s} hand is at ${palm(p, s).y.toFixed(2)}`)
    for (const h of p.hands) assert.ok(h.userData.bent < 62, `${seat}, ${height} m: wrist ${h.userData.bent.toFixed(0)} degrees`)
    assert.deepEqual(w.faults(), [])
  }
})

test('says in words what is wrong with a scene, and puts right what it can', () => {
  const w = stage()
  w.bench({ kind: 'park', at: [1.6, 0] })
  const cup = w.cup({ at: [0.62, 0.48, 0.08] })
  w.person({ at: [3.5, 0], pose: 'sit' })
  w.person({ at: [1.6, 0] })
  const said = w.faults().join('\n')
  assert.match(said, /cup .*hung in the air/)
  assert.match(said, /sits on nothing/)
  assert.match(said, /stands inside something/)
  assert.ok(at(cup).x > 0.8 && Math.abs(at(cup).y - 0.42) < 0.03, `the cup stands at ${at(cup).toArray().map((v: number) => v.toFixed(2))}`)
})

test('flowers in a mug are held by the mug', () => {
  const w = stage(), p = w.person({ at: [0, 0] }), mug = w.cup()
  w.add(g.Kit.model({ color: 'leaf' }).tube([[0, 0, 0], [0, 0.2, 0]], 0.005).ball(0.03, { at: [0, 0.2, 0] }), { in: mug, at: [0, 0.05, 0] })
  p.hold(mug, 'R')
  w.seek(1)
  assert.ok(Math.abs(palm(p, 'R').y - (at(mug).y + 0.045)) < 0.05)
})

const foot = (p: Any, k: 0 | 1) => p.feet[k].getWorldPosition(new THREE.Vector3())
const lips = (p: Any) => p.head.localToWorld(new THREE.Vector3(0, -0.05, 0.1))

test('getting up and sitting down: the shoes stay where they are, in front of the seat', () => {
  for (const seat of ['chair', 'sofa', 'bench'] as const) for (const height of [1.5, 1.74, 1.92]) {
    const w = stage()
    w[seat]({ at: [0, 0], ...(seat === 'bench' ? { kind: 'park' } : {}) })
    const p = w.person({ at: [0, 0], pose: 'slump', height })
    p.pose('stand', 1, 0.8).pose('sit', 3, 0.8)
    w.seek(0.9)
    const was = foot(p, 0)
    for (const t of [1.2, 1.4, 1.6, 2.4]) { w.seek(t); const d = foot(p, 0).setY(0).distanceTo(was.clone().setY(0)); assert.ok(d < 0.065, `${seat}, ${height} m: the shoe slides ${(d * 100).toFixed(0)} cm at ${t}`) }
    w.seek(2.4)
    const top = w.topAt(p.position.x, p.position.z - 0.04, 1, 0.12)
    assert.equal(top, null, `${seat}, ${height} m: stands inside the seat`)
  }
})

test('who sits stays seated while talking and thinking', () => {
  const w = stage()
  w.chair({ at: [0, 0] })
  const p = w.person({ at: [0, 0], pose: 'sit' })
  p.pose('talk', 0.5, 0.4).pose('think', 1.5, 0.4).pose('shrug', 2.5, 0.4)
  for (const t of [0.3, 1.2, 2.2, 3.2]) { w.seek(t); assert.equal(p.num.sit.get(t), 1); assert.ok(p.spotAt(t).at.length() < 0.01, `leaves the chair at ${t}`) }
})

test('a cup gets to the lips, standing, sitting and after somebody handed it over', () => {
  for (const how of ['stand', 'sit', 'given'] as const) for (const height of [1.3, 1.74]) {
    const w = stage(), cup = w.cup({ kind: 'mug' })
    if (how === 'sit') w.chair({ at: [0, 0] })
    const p = w.person({ at: [0, 0], height, pose: how === 'sit' ? 'sit' : 'stand' })
    if (how === 'given') { const q = w.person({ at: [-0.95, 0.3], turn: 100 }); q.hold(cup); q.give(cup, p, 1.4) } else p.hold(cup, 'R')
    p.sip(cup, 3, 0.8)
    w.seek(3.4)
    const rim = new THREE.Vector3(0, 0.09, 0), near = Math.min(...Array.from({ length: 24 }, (_, i) => cup.localToWorld(rim.clone().add(new THREE.Vector3(Math.cos(i / 24 * 6.283) * 0.04, 0, Math.sin(i / 24 * 6.283) * 0.04))).distanceTo(lips(p))))
    assert.ok(near < 0.035, `${how}, ${height} m: ${(near * 100).toFixed(1)} cm between the rim and the lips`)
  }
})

test('sitting at a table: in front of it, not in it, hands on it, and nothing sinks into the wood', () => {
  for (const z of [0.55, 0.62, 0.7]) {
    const w = stage()
    w.table({ at: [0, z], w: 1.3, d: 0.7 }); w.chair({ at: [0, 0] })
    const p = w.person({ at: [0, 0], pose: 'sit' }), cup = w.cup({ kind: 'mug', at: [-0.1, 0.75, z - 0.12] })
    p.take(cup, 1.5).put(cup, [0.1, 0.75, z - 0.1], 3.5)
    const chest = () => p.body.localToWorld(new THREE.Vector3(0, 0.9, p.num.slide.get(1) - 0.1 + 0.12)).z
    w.seek(1); assert.ok(chest() < z - 0.35 + 0.03, `the belly is ${(100 * (chest() - z + 0.35)).toFixed(0)} cm inside the table`)
    for (let t = 1.4; t < 4; t += 0.07) {
      w.seek(t)
      assert.ok(at(cup).y > 0.74, `the cup is under the top at ${t.toFixed(2)}`)
      for (const s of ['L', 'R'] as const) { const h = palm(p, s); if (h.z > z - 0.33 && Math.abs(h.x) < 0.63) assert.ok(h.y > 0.74, `the ${s} hand is in the wood at ${t.toFixed(2)}: ${h.y.toFixed(2)}`) }
    }
  }
})

test('nobody kneels at a table, everybody kneels for the ground', () => {
  for (const [y, low] of [[0.75, false], [0.9, false], [0, true]] as const) {
    const w = stage(), p = w.person({ at: [0, 0] })
    if (y) w.table({ at: [0, 0.75], w: 1.2, d: 0.7, h: y })
    p.take(w.cup({ kind: 'mug', at: [-0.1, y, 0.55] }), 1.6)
    w.seek(1.6)
    const hips = p.num.hy.get(1.6) && Math.min(...p.bends.map((b: Any) => b.legs?.hy ?? 0.917))
    assert.equal(hips < 0.7, low, `at ${y} m the hips are at ${hips.toFixed(2)}`)
  }
})

test('the giver goes around the other one, and the right hand turns up in the drink afterwards', () => {
  const w = stage(), a = w.person({ at: [0, -1.6] }), b = w.person({ at: [0, 0] }), cup = w.cup()
  a.hold(cup); a.give(cup, b, 2.5)
  for (let t = 0; t < 3; t += 0.1) { w.seek(t); const d = a.position.clone().setY(0).distanceTo(b.position.clone().setY(0)); assert.ok(d > 0.6, `they walk through each other at ${t.toFixed(1)}: ${d.toFixed(2)}`) }
})

test('a bench with slats is a seat at every spot and every angle, also for small people and their cups', () => {
  for (const turn of [0, 35, 90, 200]) for (const along of [-0.45, -0.1, 0.2, 0.45]) for (const deep of [-0.03, 0, 0.03]) {
    const w = stage(), a = turn * Math.PI / 180, spot = (x: number, z: number) => [x * Math.cos(a) + z * Math.sin(a), z * Math.cos(a) - x * Math.sin(a)]
    w.bench({ kind: 'park', at: [0, 0], turn })
    const [cx, cz] = spot(along > 0 ? along - 0.35 : along + 0.35, 0.05)
    w.cup({ kind: 'mug', at: [cx, 0.42, cz] })
    w.person({ at: spot(along, deep), turn, pose: 'sit', height: along > 0 ? 1.6 : 1.75 })
    assert.deepEqual(w.faults(), [], `bench turned ${turn}, ${along} along, ${deep} deep`)
  }
})

test('a child on a sofa, a bed or a chair has the legs in front of it, not in it', () => {
  for (const seat of ['sofa', 'chair', 'bench', 'bed'] as const) for (const height of [1.1, 1.3]) {
    const w = stage()
    w[seat]({ at: [0, 0], ...(seat === 'bench' ? { kind: 'park' } : {}) })
    const side = seat === 'bed' ? 0.62 : 0
    const p = w.person({ at: [side, 0], turn: seat === 'bed' ? 90 : 0, pose: 'sit', height })
    w.seek(1)
    for (const k of [0, 1] as const) { const f = foot(p, k), top = w.topAt(f.x, f.z, 0.42, f.y - 0.02); assert.equal(top, null, `${seat}, ${height} m: the foot is inside it, at ${f.toArray().map((v: number) => v.toFixed(2))}`) }
  }
})

test('a car follows its road, on its own side and with the nose ahead', () => {
  const w = stage(), road = w.road({ points: [[2, 16], [-1, 8], [1.5, -2], [-2, -14], [0, -30]], w: 3.6 }), car = w.car({})
  w.drive(car, road, { from: 0.1, to: 0.8, dur: 4 })
  let before: Any = null
  for (let t = 0; t <= 4; t += 0.2) {
    w.seek(t)
    const p = car.position.clone(), near = Math.min(...road.path.map(([x, z]: number[]) => Math.hypot(p.x - x!, p.z - z!)))
    assert.ok(near < 1.2, `off the road at ${t.toFixed(1)}: ${near.toFixed(2)} m`)
    if (before) { const way = p.clone().sub(before).normalize(), nose = new THREE.Vector3(Math.sin(car.rotation.y), 0, Math.cos(car.rotation.y)); assert.ok(way.dot(nose) > 0.95, `drives sideways at ${t.toFixed(1)}`) }
    before = p
  }
})

test('somebody comes out of the cabin through its own door', () => {
  const w = stage(), c = w.cabin({ at: [0, -3], turn: 20 }), p = w.person({ at: c.spot('inside'), turn: 20, height: 1.6 })
  w.to(c, { open: 1 }, 0.2, 0.6)
  p.walk(c.spot('door'), 0.9, 1); p.walk(c.spot('step'), 2, 1.1)
  assert.deepEqual(w.faults(), [])
  w.seek(3.5)
  assert.ok(Math.abs(p.position.y) < 0.02, `ends ${p.position.y.toFixed(2)} m above the ground`)
})

test('an open door between two people is noticed, and they do not stand in it', () => {
  const w = stage(), door = w.door({ at: [0, 0], turn: 90, swing: 'out' }), a = w.person({ at: [-0.8, 0.45], turn: 90 }), b = w.person({ at: [0.9, 0.45], turn: -90 }), cup = w.cup()
  w.to(door, { open: 1 }, 0.1, 0.4)
  a.hold(cup); a.give(cup, b, 2.4)
  w.seek(2.6)
  const meet = at(cup)
  assert.ok(Number.isFinite(meet.x))
  assert.deepEqual(w.faults().filter((f: string) => /inside something/.test(f)), [])
})

test('a full right hand: the cup changes hands before the handshake and never hangs in the air', () => {
  for (const what of ['cup', 'phone', 'keyring', 'flowers']) {
    const w = stage(), a = w.person({ at: [-0.5, 0], turn: 90 }), b = w.person({ at: [0.5, 0], turn: -90 }), x = w[what]({})
    a.hold(x, 'R'); a.shake(b, 1.4, 1.1); a.highfive(b, 3.4)
    assert.deepEqual(w.faults().filter((f: string) => !/wrist/.test(f)), [], what)
    w.seek(1.8)
    assert.ok(palm(a, 'L').distanceTo(at(x)) < 0.2, `${what}: not in the left hand while they shake`)
    assert.ok(palm(a, 'R').distanceTo(palm(b, 'R')) < 0.07)
    assert.ok(worst(w, 4) < 6, `${what} jumps ${worst(w, 4).toFixed(1)} mm`)
  }
})

test('putting down is the same drawn frame by frame and drawn at once', () => {
  for (const [y, z] of [[0.45, 0.5], [0.75, 0.55], [0, 0.45]] as const) {
    const w = stage(), p = w.person({ at: [0, 0] })
    if (y) w.table({ at: [0, 0.65], w: 1, d: 0.6, h: y })
    const cup = w.cup({ kind: 'mug', at: [-0.1, y, z] })
    p.take(cup, 1.4); p.put(cup, [0.15, y, z], 3.2)
    for (let t = 3; t < 3.6; t += 1 / 60) { w.seek(t); assert.ok(at(cup).y > y - 0.004, `sinks into the table ${y} at ${t.toFixed(2)}`); if (t > 3.21) assert.ok(Math.abs(at(cup).y - y) < 0.015, `${(100 * (at(cup).y - y)).toFixed(1)} cm above ${y} m at ${t.toFixed(2)}`) }
  }
})

test('for a handshake they walk around a table and around other people, and turn to each other', () => {
  const w = stage()
  w.table({ at: [0, 0], w: 0.8, d: 0.8, kind: 'round' })
  const a = w.person({ at: [-1.4, 0], turn: 90 }), b = w.person({ at: [1, 0], turn: 20 })
  a.shake(b, 3.2, 0.7)
  assert.deepEqual(w.faults().filter((f: string) => !/wrist/.test(f)), [])
  w.seek(3.5)
  assert.ok(palm(a, 'R').distanceTo(palm(b, 'R')) < 0.07)
  const v = stage(), c = v.person({ at: [-1.6, 0], turn: 90 }), d = v.person({ at: [1.2, 0], turn: -90 })
  v.person({ at: [0, 0] })
  c.shake(d, 3.4, 0.5)
  assert.deepEqual(v.faults().filter((f: string) => !/wrist/.test(f)), [])
})

test('keys, letters and phones lie on a table, flowers that are put down lie too, a cup stands', () => {
  const w = stage(), p = w.person({ at: [0, 0] })
  w.table({ at: [0, 0.65], w: 1.4, d: 0.6, h: 0.75 })
  const tall = (g: Any) => { const b = new THREE.Box3().setFromObject(g, true); return [b.min.y, b.max.y - b.min.y] as [number, number] }
  const keys = w.keyring({ at: [-0.4, 0.75, 0.5] }), phone = w.phone({ at: [0.4, 0.75, 0.6] }), mug = w.cup({ kind: 'mug', at: [0, 0.75, 0.7] }), bunch = w.flowers()
  p.hold(bunch, 'R'); p.put(bunch, [0.1, 0.75, 0.5], 1.6)
  const held = w.phone({})
  p.hold(held, 'L'); p.put(held, [0.25, 0.75, 0.45], 1.6)
  w.seek(0.5)
  for (const g of [keys, phone]) { const [y, h] = tall(g); assert.ok(Math.abs(y - 0.75) < 0.006 && h < 0.05, `lies at ${y.toFixed(3)}, ${h.toFixed(3)} high`) }
  assert.ok(tall(mug)[1] > 0.07)
  w.seek(3)
  assert.ok(tall(held)[1] < 0.05 && Math.abs(tall(held)[0] - 0.75) < 0.006, `the phone that was put down is ${tall(held)[1].toFixed(2)} high`)
  const [y, h] = tall(bunch)
  assert.ok(Math.abs(y - 0.75) < 0.01 && h < 0.24, `the flowers: at ${y.toFixed(3)}, ${h.toFixed(2)} high`)
})

test('getting up at a table: the chair goes back and nobody stands in the wood', () => {
  for (const height of [1.5, 1.74, 1.92]) {
    const w = stage(), chair = w.chair({ at: [0, 0] })
    w.table({ at: [0, 0.64], w: 1.3, d: 0.7 })
    const p = w.person({ at: [0, 0], pose: 'sit', height })
    p.pose('stand', 0.6, 1).pose('sit', 2.6, 1)
    w.seek(2.2)
    assert.ok(p.position.z < 0.29 - 0.13 * p.scale.x, `${height} m: the belly is in the table, z ${p.position.z.toFixed(2)}`)
    assert.ok(chair.position.z < -0.1, `${height} m: the chair stays, ${chair.position.z.toFixed(2)}`)
    w.seek(3.9)
    assert.ok(Math.abs(chair.position.z) < 0.01 && Math.abs(p.position.z) < 0.02, `${height} m: not back on the chair`)
  }
})

test('nobody squats to hand something over a counter or to somebody who stands a bit far away', () => {
  for (const gap of [1.1, 1.3, 1.5]) for (const h of [0.9, 1.05]) {
    const w = stage(), a = w.person({ at: [0, -gap / 2] }), b = w.person({ at: [0, gap / 2], turn: 180, height: 1.62 }), cup = w.cup({ kind: 'paper' })
    w.table({ kind: 'counter', at: [0, 0], w: 1.6, d: 0.5, h })
    a.hold(cup, 'R'); a.give(cup, b, 1.8)
    w.seek(1.9)
    for (const p of [a, b]) for (const z of p.bends) assert.ok((z.legs?.hy ?? 0.9) > 0.7, `${gap} m, counter ${h}: the hips go down to ${z.legs?.hy.toFixed(2)}`)
  }
})

test('the giver has arrived before the hand goes out', () => {
  for (const from of [[-2.2, 0], [-1.6, 1.2], [1.4, 1.4]] as const) {
    const w = stage(), a = w.person({ at: [...from], turn: 90 }), b = w.person({ at: [0, 0], turn: -60 }), cup = w.cup()
    a.hold(cup); a.give(cup, b, 3)
    w.seek(2.2); const early = a.position.clone()
    w.seek(3.1)
    assert.ok(a.position.distanceTo(early) < 0.12, `still walks ${a.position.distanceTo(early).toFixed(2)} m while handing over`)
    assert.ok(a.position.distanceTo(b.position) < 1.25)
  }
})

test('a flower goes behind the ear, never through the face, and stays there', () => {
  for (const hand of ['L', 'R'] as const) for (const sit of [false, true]) {
    const w = stage()
    if (sit) w.chair({ at: [0, -0.4] })
    const a = w.person({ at: [0, -0.4], pose: sit ? 'sit' : 'stand' }), b = w.person({ at: [0.1, 0.35], turn: 180, hair: 'bob', pose: sit ? 'kneel' : 'stand' }), one = w.flower({})
    a.hold(one, hand); a.tuck(one, b, 2)
    b.look([2, 1, 0], 2.6, 0.4)
    const inHead = (v: any) => b.head.worldToLocal(v)
    for (let t = 1; t < 2.6; t += 0.05) {
      w.seek(t)
      const h = a.hands[hand === 'L' ? 0 : 1], v = inHead(h.localToWorld(new THREE.Vector3(0, 0.08, 0)))
      assert.ok(Math.hypot(v.x / 0.1, (v.y + 0.01) / 0.12, v.z / 0.105) > 0.95, `${hand} ${sit} at ${t.toFixed(2)}: the hand is inside the head`)
    }
    const at = (t: number) => { w.seek(t); return inHead(one.localToWorld(new THREE.Vector3(0, 0.18, 0))) }
    const worn = at(2.5), later = at(3.4)
    assert.ok(Math.abs(worn.x) > 0.09 && Math.abs(worn.x) < 0.18 && worn.y > 0 && worn.y < 0.1, `the flower sits at ${worn.toArray().map((x: number) => x.toFixed(2))}`)
    assert.ok(worn.distanceTo(later) < 0.004, `it moves ${worn.distanceTo(later).toFixed(3)} on the head`)
    assert.equal(Math.sign(worn.x), hand === 'R' ? 1 : -1)
  }
})

test('a hand in somebody\'s face is reported', () => {
  const w = stage(), a = w.person({ at: [0, 0] }), b = w.person({ at: [0, 0.6], turn: 180 }), one = w.flower({})
  a.hold(one, 'R'); a.bring(one, [0, 1.5, 0.56], 0.4, 0.6)
  assert.match(w.faults().join('\n'), /goes into the head/)
})

test('a jump goes up and comes down again', () => {
  const w = stage(), a = w.person({ at: [0, 0], height: 1.2 })
  a.pose('jump', 0.6, 0.4)
  const hips = (t: number) => { w.seek(t); return a.frame.sh.L.y }
  const rest = hips(0.3), top = hips(1.05)
  assert.ok(top > rest + 0.08, `only ${(top - rest).toFixed(2)} m up`)
  assert.ok(Math.abs(hips(2.2) - rest) < 0.05 && Math.abs(hips(4) - hips(2.2)) < 0.03, 'still in the air')
})

test('who walks to a bench sits down with the back to the backrest, from every side', () => {
  for (const kind of ['bench', 'chair', 'sofa']) for (const from of [[-1.8, 1.4], [1.6, 0.2], [0.2, 2], [0.4, -1.8]] as const) {
    const w = stage(), turn = 30
    kind === 'bench' ? w.bench({ kind: 'park', at: [0, 0], turn }) : w[kind]({ at: [0, 0], turn })
    const p = w.person({ at: [...from], turn: 90 })
    p.walk([0, 0], 0, 1.7).pose('sit', 1.9, 0.8)
    w.seek(3.5)
    const z = p.spotAt(3.5), off = Math.abs(Math.atan2(Math.sin(z.r - turn * Math.PI / 180), Math.cos(z.r - turn * Math.PI / 180)))
    assert.ok(off < 0.05, `${kind} from ${from}: ${(off * 57.3).toFixed(0)} degrees off`)
    assert.ok(Math.hypot(z.at.x, z.at.z) < 0.3, `${kind} from ${from}: sits ${Math.hypot(z.at.x, z.at.z).toFixed(2)} m beside it`)
  }
})

test('nobody gets up into the one who stands in front', () => {
  for (const gap of [0.8, 0.95, 1.05]) for (const kind of ['chair', 'sofa']) {
    const w = stage()
    w[kind]({ at: [0, 0] })
    const a = w.person({ at: [0, 0], pose: 'sit', height: 1.85 }), b = w.person({ at: [0, gap], turn: 180, height: 1.65 })
    a.pose('stand', 1, 0.7)
    w.seek(2.4)
    const A = a.spotAt(2.4).at, B = b.spotAt(2.4).at
    assert.ok(Math.hypot(A.x - B.x, A.z - B.z) > 0.72, `${kind} ${gap}: ${Math.hypot(A.x - B.x, A.z - B.z).toFixed(2)} m apart`)
  }
})

test('after cheering, somebody who puts a thing on the floor keeps the arms down', () => {
  const w = stage(), kid = w.person({ at: [0, 0], height: 1.18 }), box = w.gift({ at: [0, 0, 0.6] })
  kid.pose('cheer', 0, 0.3).take(box, 2).put(box, [0.1, 0, 0.55], 3.4)
  for (let t = 3.5; t < 4.6; t += 0.1) { w.seek(t); for (const s of ['L', 'R'] as const) assert.ok(palm(kid, s).y < kid.frame.sh[s].y - 0.03, `${s} is up at ${t.toFixed(1)}`) }
})

test('nobody puts a thing down behind the back', () => {
  const w = stage()
  w.table({ at: [-0.6, -0.6], w: 1.3, d: 0.7 })
  const book = w.book({ at: [0.6, 0, 0.5] }), he = w.person({ at: [-0.4, 0.35], turn: 180 })
  he.take(book, 1.7).put(book, [0, 0.75, -0.5], 2.9)
  for (let t = 1.8; t < 4; t += 0.05) {
    w.seek(t)
    const z = he.spotAt(t), v = at(book).sub(z.at).setY(0)
    if (v.length() > 0.2 && [...w.goods.values()][0].grabs[0].until > t) assert.ok(v.normalize().dot(z.ahead) > -0.1, `behind the back at ${t.toFixed(2)}`)
  }
  assert.ok(Math.abs(at(book).y - 0.75) < 0.05)
})

test('the nearer hand takes a thing, also when a walk and a seat come after the line, and the wrist stays easy while drinking', () => {
  const w = stage()
  w.bench({ kind: 'park', at: [0, 0] })
  const cup = w.cup({ kind: 'mug', at: [-0.5, 0.42, 0.08] }), p = w.person({ at: [-1.9, 1.3], turn: 90 })
  p.take(cup, 3.1); p.walk([-0.1, 0], 0, 1.5).pose('sit', 1.75, 0.8); p.sip(cup, 4.2, 0.5)
  w.seek(0)
  assert.equal([...w.goods.values()][0].grabs[0].s, 'R')
  for (let t = 3.4; t < 5; t += 0.1) { w.seek(t); assert.ok(p.hands[1].userData.bent < 66, `${p.hands[1].userData.bent.toFixed(0)} degrees at ${t.toFixed(1)}`) }
})

test('an umbrella is above the head, whoever holds it', () => {
  for (const height of [1.2, 1.6, 1.95]) {
    const w = stage(), p = w.person({ at: [0, 0], height }), u = w.umbrella({})
    p.hold(u, 'R'); w.seek(1)
    const top = p.head.localToWorld(new THREE.Vector3(0, 0.12, 0)).y, edge = u.localToWorld(new THREE.Vector3(0, 0.11 + 0.79, 0)).y
    assert.ok(edge > top - 0.03, `${height} m: the cloth ends ${(top - edge).toFixed(2)} m below the top of the head`)
  }
})

test('the hand goes to the handle of a door, and an arm around somebody never goes over the own head', () => {
  const w = stage(), door = w.door({ at: [0, -1] }), p = w.person({ at: [0.1, -0.35], turn: 180 })
  p.reach('R', door, 1, 0.6, { until: 3 })
  w.seek(2)
  assert.ok(palm(p, 'R').distanceTo(door.touch(0, 1).p) < 0.09, `${palm(p, 'R').distanceTo(door.touch(0, 1).p).toFixed(2)} m from the handle`)
  const v = stage(), a = v.person({ at: [0, 0], turn: 0, height: 1.3 }), b = v.person({ at: [0.65, 0], turn: -60, height: 1.9 })
  b.reach('L', a, 1, 0.6, { until: 2.4 })
  for (let t = 1; t < 3.2; t += 0.05) { v.seek(t); assert.ok(palm(b, 'L').y < b.frame.eye.y, `over the head at ${t.toFixed(2)}`) }
})

test('who kneels already goes lower for what lies on the ground, and the thing does not jump to the hand', () => {
  const w = stage(), p = w.person({ at: [0, 0], pose: 'kneel', height: 1.62 }), f = w.flowers({ at: [0, 0, 0.5] })
  // Meadow flowers all around are not a table.
  for (let k = 0; k < 14; k++) w.add(g.Kit.model({ color: 'leaf' }).ball(0.022, { at: [0, 0.27, 0] }), { at: [Math.sin(k * 2.4) * 0.3, 0, 0.35 + Math.cos(k * 1.7) * 0.25] })
  p.take(f, 1.2)
  w.seek(1.16); const before = at(f)
  w.seek(1.24)
  assert.ok(at(f).distanceTo(before) < 0.05, `it jumps ${at(f).distanceTo(before).toFixed(2)} m`)
})

test('a flower pulled out of a bunch in the other hand leaves the wrist straight', () => {
  const w = stage(), p = w.person({ at: [0, 0] }), bunch = w.flowers({}), one = w.flower({ in: bunch, at: [0.03, 0.15, 0.035] })
  p.hold(bunch, 'L'); p.take(one, 1.2)
  for (let t = 0.4; t < 2.4; t += 0.1) { w.seek(t); assert.ok(p.hands[1].userData.bent < 70, `${p.hands[1].userData.bent.toFixed(0)} degrees at ${t.toFixed(1)}`) }
})
