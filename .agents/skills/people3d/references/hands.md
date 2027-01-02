# Hands and things

## How a hand is built
- A hand is **22 angles**: four fingers with spread, base, middle and tip (16) and a thumb with six. Every combination of rounded
  angles is made into a shape once and kept (`handFor`), so a hand costs nothing while it stays closed.
- Upper arm 0.285 m, lower arm 0.255 m, for a person of scale 1. The palm centre lies 0.07 to 0.078 m beyond the wrist. Shoulders
  sit 0.155 m left and right of the middle at 1.36 m.
- In a person's own measure **left is +x, right is -x, ahead is +z**.

## Grips: found on the real shape
`gripOf(thing)` looks at the size of a thing and picks a kind. `fit()` puts the palm there and `closeOn()` bends finger by finger,
joint by joint, until it touches the real skin of the thing. No grip is a stored pose.

| kind | for | how |
|---|---|---|
| `wrap` | cup, glass, bottle, flowers, mic, umbrella | palm at its side, fingers around the front, thumb around the back |
| `flat` | plate, book, letter, card | at the edge that is nearest, fingers under it, thumb on top |
| `phone` | phone | at the lower edge; for reading a second grip slantwise in the fingers, screen free |
| `hang` | bags, anything with a handle | hangs from its handle, swings with every step |
| `bar` | dumbbell, handle | tight fist around it |
| `sides` | gift, box (anything thicker than 0.1 m without a handle) | both hands on the two faces that look sideways |
| `tips` | keys | dangle from thumb and finger; who gets them holds the open hand under them |

Tell it when the shape is not enough: `Object.assign(w.add(model), { grip: { kind: "hang", at: [x, y, z], along: "x" } })`. `along` is
the way the handle runs. Things that carry something (a plate with cake) stay level by themselves; a glow lamp inside a thing does not count
as something it carries (that made a phone stand upright).

## The thing leads
Every thing that is touched is a `Good` with two lists:
- **steps**: where the thing is: `take, bring, give, got, put, tip, lay, meet`. Each has `at`, `dur` and `pose(t)`; a step blends from
  wherever the thing was, so it never jumps. While it is carried it is lifted over tables, not through them.
- **grabs**: which hand is on it, from `at` until `until`, and how it got there: `hold` (from the start), `take`, `get` (from
  somebody), `also` (a second hand that helps), `change` (from one hand to the other), `meet` (two hands touch).

The wrist is the grip put onto the place of the thing at this very moment. Remembered places are **copied** (`clone`), never shared:
a shared one moved a cup that had been put down.

## The calls and their times
`at` is always the moment of contact.

| call | what happens by itself | leave before `at` |
|---|---|---|
| `p.hold(thing, "L"\|"R")` | has it from the start; big things in both hands | - |
| `p.take(thing, at, { hand })` | steps up, turns, looks at it first, one knee for the ground | 1.1 s table, 1.6 s ground |
| `p.put(thing, [x, h, z] or a table, at)` | turns to the spot first, then the arm goes out (0.85 s) | 1.2 s after taking, 1.6 s after taking from the ground |
| `a.give(thing, b, at, { dur, to: "L"\|"R" })` | stands right, arm comes out 0.95 s before, both have it 0.36 s (0.55 s with two hands), then `a` lets go | 1.2 s, plus 0.8 s for every metre to walk |
| `p.sip(cup, at, seconds)` | up 0.6 s before, the elbow stays down, the head goes back a little | 1.2 s after getting it |
| `p.bring(thing, "mouth"\|"chest"\|"out"\|"up"\|"carry" or a point, at, dur)` | | 0.3 s |
| `a.tuck(flower, b, at)` | a flower behind the ear on the side of the hand; it stays on the head | 0.9 s |

- `take` picks the nearer free hand once the whole scene is known, after every walk, turn and seat (`untangle`). `{ hand: "L" }` only when the
  story needs that one.
- Two hands that hold one cup for a moment leave room for each other: the giver low, the taker high (`others` in `fit`).
- A hand that is needed gives its thing to the other hand first (`untangle`, `change`): for a handshake, a high five, a hug, an arm
  around somebody.
- When a hand takes something, arms that were up (cheer, wave) come down and stay down.

## Single things
- **Cup**: taken around its side, also from low tables, never from above by its rim. Its steam goes up from the cup, whatever its tilt.
- **Phone**: lies on its back on a table and is put down lying. The hand changes from the reading grip back to the edge grip **before**
  it puts or gives.
- **Letters, cards, keys, a bunch of flowers** lie down when the fingers let go. The way a thing really lies is the turn at which its middle is
  lowest (`dotsOf`), not simply 90 degrees. Cups, glasses, bottles, gifts stand.
- **A thin thing on a table** tips up at the near edge first, so that the fingers find room under it, and goes down the same way.
- **Flowers** are held at the wrapped stalks, leaning outwards, so that two people see each other over them.
- **One flower**: `w.flower({ color })`. Out of a bunch: `w.flower({ in: bunch, at: [0.03, 0.15, 0.035] })`, then `a.take(one, 1.2)` with the other hand.
- **Umbrella**: held at chest height; its edge must be 5 cm above head and hat.

## Resting hands
An empty hand never hangs in the air: standing it hangs along the thigh, sitting it lies on the thigh, kneeling on the knee, at a table on the
wood beside the things that stand there. The empty hand follows the line of the forearm; the wrist never bends more than 66 degrees (the check
says so).
