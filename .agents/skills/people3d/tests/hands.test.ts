// Hands in the 3D style: things stay in the hand, two hands meet on one thing, nothing jumps, nothing is left in the air.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { type Any, THREE, at, palm, stage, two, worst } from './world.ts'

const things: Record<string, (w: Any) => Any> = {
  'paper cup': w => w.cup({ kind: 'paper' }), mug: w => w.cup({}), bottle: w => w.bottle(), glass: w => w.glass(), phone: w => w.phone(), book: w => w.book(),
  letter: w => w.letter(), card: w => w.card(), plate: w => w.plate({ food: 'cake' }), keys: w => w.keyring(), gift: w => w.gift(), box: w => w.box({ w: 0.34, h: 0.24 }), flowers: w => w.flowers(),
  'gym bag': w => w.bag(), 'shopping bag': w => w.bag({ kind: 'shopping' }), microphone: w => w.mic(), umbrella: w => w.umbrella(), dumbbell: w => w.dumbbell(),
}

for (const [name, make] of Object.entries(things)) {
  test(`${name}: from one person to the other without a jump`, () => {
    const w = stage()
    const [a, b] = two(w)
    const x = make(w)
    a.hold(x)
    a.give(x, b, 1.8)
    const jump = worst(w)
    assert.ok(jump < 4, `jumps ${jump.toFixed(1)} mm`)
    const good = [...w.goods.values()][0] as Any
    // How far the palm is from the spot it holds, at every moment it holds it.
    const off = (p: Any, side: 'L' | 'R', t: number) => {
      w.seek(t)
      const k = good.grabs.find((q: Any) => q.who === p && q.s === side)
      // Something that is read, like a phone, is held in a second way in between.
      return Math.min(...[k.f, k.f2].filter(Boolean).map((f: Any) => palm(p, side).distanceTo(f.at.clone().multiplyScalar(good.how.s).applyQuaternion(good.now.q).add(good.now.p))))
    }
    for (const k of good.grabs) {
      const times = k.who === a ? [0.1, 0.9, 1.5, 1.9] : [1.82, name === 'phone' || name === 'keys' ? 2.4 : 2.1, 2.6, 4]
      const d = times.map(t => off(k.who, k.s, t))
      for (const v of d) assert.ok(v < 0.12, `${k.who === a ? 'the giver' : 'the taker'} is ${(v * 100).toFixed(0)} cm away from it`)
      assert.ok(Math.max(...d) - Math.min(...d) < (name === 'keys' ? 0.03 : 0.012), `it slides ${((Math.max(...d) - Math.min(...d)) * 1000).toFixed(0)} mm in the hand`)
      // Keys hang from thumb and two fingers and a thin cord is narrower than a hand, but one finger alone holds nothing.
      assert.ok((k.f.missed ?? []).length <= 2, 'fingers that hold nothing')
    }
    // Afterwards the giver's hand is empty and far from it.
    w.seek(3.4)
    assert.ok(palm(a, 'R').distanceTo(at(x)) > 0.3)
  })
}
