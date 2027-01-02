# Bodies

A person of scale 1 is about 1.78 m: hips 0.917, shoulders 1.36, eyes about 1.6. `height` scales everything. `turn` 0 looks at the camera (+z),
90 to the right.

## Sitting
`p` sits when it is at the spot of the seat and has the pose `sit`, `slump` or `headback`. To sit down: `p.walk(spotOfTheSeat, at, dur).pose("sit", at2, 0.8)`.
What the kit then does (`seatAt`, `findSeats`), and what your own code has to do as well:
1. **Height**: the middle of six points under the hips, looked up with a small radius (`topNear`), so that slats and gaps count as one seat. Hips = seat + 0.132.
2. **Front edge**: go forward until the height is lost. The hips slide forward (`slide` = edge - 0.235) until the knees are in front of the edge.
   A child on a sofa therefore sits at the front, legs hanging outside, never with the legs in the cushion.
3. **Backrest**: search backwards. Nobody leans on air: without a backrest they sag forward a little instead of leaning back.
4. **High seats** (more than 0.41 m for these legs): thighs slope down; from 0.17 m above that the feet look for a foot ring. A ring needs air above it, or the
   seat itself is taken for one.
5. **Table in front**: hips and chair keep 0.075 m, the hands lie on the wood, on a free spot.
6. **Front of the seat**: chair, sofa and park bench have `userData.front`. Whoever walks there is stopped in front of it, turned to its front and sits back,
   and walks around the bench, not through it. On a log or a low bench they turn away from where they came.

**Getting up and sitting down** happen on feet that stay where they are, in front of the seat: first the chest comes forward over the feet (30 degrees), then the
legs push. At least 0.62 s; from the ground 1.15 s. Nobody walks before they are 72 percent up. At a table the chair is pushed back and the feet
come back in two small steps, and all of it runs backwards when they sit down again. Whoever stands right in front takes a step back (`makeRoom`), so that
0.86 m stay free.

`talk think shrug crossed lookup cheer wave point phone hide facepalm hug reach carry` keep them on the seat, on the knee or on the ground.

## Bending and kneeling (`goTo`, `bendFor`)
- They step to the easy spot by themselves: 0.44 m in front of a thing on a table, 0.33 m for the ground, 0.5 m for a shelf, 0.58 m to somebody's ear.
- **Above 0.5 m** only the back bends, for something at counter height and up to 44 degrees; the knees give way by 0.17 m at most. **Below 0.5 m** one knee goes down (hips 0.525), and
  for something on the ground they sit on that heel (hips 0.315). Next to a low table there is no room for a knee: both feet stay back and the back bends.
- After choosing a bend, the body is really put there and measured: when the arm is still too short it bends a little more, up to seven times. A formula alone was always some
  centimetres short.
- Hands that go to the ground touch it at 1.6 s after the start, not earlier; the way down is part of the movement.

## Walking
- 1.3 m a second, running 3. A step pair is 1.36 m long (running 2.3); the feet are placed from the way, so they never slide.
- Arms swing against the legs. A turn of more than 30 degrees is done with steps, not on the spot like a turntable.
- `route()` goes straight, or over one point beside what stands in the way. `lead()` brings somebody to a spot in time and lets them turn to their goal in the last half second.
- A walk begins and ends softly over 0.35 s. `walk` returns the person, so everything can be chained; as a number it is the moment of arrival.

## Head and eyes
- The head goes from one look to the next on the shortest way, at most 63 degrees to the side; what is behind somebody is not looked at.
- The eyes go to a thing 0.3 s before the hand does. Give both a look at the end: at each other.
- When the head bends down it comes forward, so that the chin stays outside the collar. While drinking the head follows the pose, not the look, or the cup misses the mouth.

## Poses and gestures
`stand proud tired think shrug hips crossed lookup cheer wave point phone talk hide facepalm hug carry reach push sit slump headback drive floor kneel lie sleep lift rack hang curl squat bench jump`
- Hands that lie on the own body (crossed, think, hide, facepalm, hips) are worked out from the real chest, chin and hips, never from fixed points; arms are pushed outside the oval of the body.
- Between two poses a hand goes around on an arc over the shoulder, not on the straight line through the chin.
- **`jump` is a movement**: 0.2 s down into the knees, up and down in 0.48 s, soft landing, cheering on both feet. As a pose that is held, it leaves people hanging in the air.

## Two people
| call | distance | notes |
|---|---|---|
| `a.give(thing, b, at)` | 0.84 to 1.06 m | the giver steps to the side from which the camera sees both faces |
| `a.shake(b, at, seconds)` | 0.92 m | right hands, a real grip, small shake |
| `a.highfive(b, at)` | 0.86 m | the closer free hand |
| `a.hug(b, at, seconds)` | chests touch | heads pass on opposite sides; for a child the grown-up goes down on both knees, for a little difference bends |
| `p.reach("L", person, at, dur, { until })` | beside | on the shoulder; around the neck only when both look the same way, side by side |

They walk around furniture and other people to get there. Leave 0.6 s plus 0.8 s a metre.

## Lying, driving, lifting
- **Lying down** goes through sitting: hips down, a hand on the bed, then the back rolls down, at least 1.6 s; the way up is the same backwards. In bed: `at: [x, 0.52, z]`, pose `sleep`, on the pillow, under the blanket.
- **Driving**: `{ in: car.seat, pose: "drive" }`. The body fits itself to the seat and both hands close around the wheel at 68 degrees left and right.
- **Lifts**: `p.lift(w.barbell(), [1, 3], "overhead"|"deadlift"|"curl"|"bench"|"squat")`. The bar goes with the hands, never the hands beside the bar. For `bench` the person lies at `[x, 0.49, z]`.
