// Somebody walks to a bench in the evening, sits down, takes the cup that stands there and drinks.
const w = Kit.stage3d("scene1", { light: "golden" })
w.meadow({ flowers: "daisy", h: 0.22 })
w.lake({ at: [0, -14], w: 40, d: 18 })
w.forest({ kind: "pine", clear: 26 })
w.bench({ kind: "park", at: [0, 0] })
const cup = w.cup({ kind: "mug", color: "cream", at: [-0.5, 0.42, 0.08] })   // on the seat (0.42 high), on the side of the right hand
const me = w.person({ at: [-1.9, 1.3], turn: 90, hair: "bob", top: "accent", wear: "hoodie", skin: "skin2" })
// To sit down: walk to the spot ON the seat and take the pose. The kit stops them in front of the seat, turns them to its front
// and lets them sit back. Beside the seat they would sit on nothing, and the check says so.
me.walk([-0.1, 0], 0, 1.5).pose("sit", 1.75, 0.8)
// 3.3 is the moment the hand touches the cup. The nearer hand is chosen by itself.
me.take(cup, 3.3)
me.sip(cup, 4.6, 0.7)
me.face("happy", 5.3)
// Two calm shots with one clean cut. In a shot the camera nearly stands still; the person moves.
w.camera([
  { at: 0, look: [-0.5, 1.0, 0.4], wide: 3.0, yaw: 28, pitch: 5 },
  { at: 3.9, cut: true, look: [0, 1.0, 0.1], wide: 1.2, yaw: 58, pitch: 3, lens: 30, blur: 1.5 },
])
