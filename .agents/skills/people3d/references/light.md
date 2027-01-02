# Light and camera

## The look
What makes a small 3D film look expensive is not detail, it is light:
1. **Two lights that disagree.** One warm lamp close by from the side, the cold night from the other.
2. **Half of the picture is nearly black.** Behind the subject the light falls off.
3. **Only one thing is sharp.** Something soft in front gives depth.
4. **Close.** A face or two hands fill the picture at least in every third shot; a new picture about every 2 to 3 seconds.

`light: "lamplight"` (inside) and `"coldnight"` (outside) do 1 and 2. Their numbers: main light from 58 degrees at 18 to 22 degrees height, very soft; blue edge light from the other side, nearly as strong; sky light only
0.17 inside and 0.5 outside; fall-off 0.8 and 0.62. The lamp follows the camera (`follow: 1`), so a face is lit well from everywhere. In a flight through several scenes use `follow: 0` and the same `from` in all of them.

- Put a lamp, a window or a screen into the picture that could be that light.
- The lamp stands on the side the person looks to: `w.light("lamplight", 0, 0, { from: -58 })` puts it to the left.
- Change with `w.light("dawn", at, seconds)`. The glow of the sun goes out and comes up again; it never wanders over the sky.

Others: `night dusk dawn day inside dim studio black golden moonlit`. `golden` has the sun behind the subject and shines through grass and petals.

## Lamps near faces
- A lamp between 0.3 and 1.5 m from an eye is dimmed down to a quarter by itself, or it turns the face into white paper. Still: **no lamp in front of a face**. A phone in the hand lights it already.
- Light on a face stays pale (`#ffdcb0`). A strong colour belongs on things.
- Very dark skin: the mouth inside almost black, the lips darker than the skin, a little more fill light; look at it at full size.

## Camera
- `wide` is how many metres fit across the picture: face 0.55, head and shoulders 0.9, waist up 1.3, whole person 2.3, two people 2.8. Most pictures under 3.
- Close-up: `{ look: p.head, wide: 0.75, yaw: <where they look> + 30, pitch: 3, lens: 30, blur: 2 }`; hands: `wide: 0.5`.
- From within 40 degrees of the front of a face. For handing over: from the side, never from behind a back; the check names a back that is in the way.
- From wide to close with a cut on the word, not with a long zoom. No shot stands longer than about 3 seconds.
- Fast camera moves need more moments per picture for the blur; the kit does that. A ghost picture in a single still of a whip is normal.

## The camera is calm
The user watched a film with a flying camera and asked whether they sat in a roller coaster. Measured: typical speed 0.77 picture widths a second,
peaks near 6, 57 percent of the time in fast motion. After the change: typical 0.02, at most 0.2.

- **Shots, not flights.** 1 to 3 shots in a scene, 2 to 5 s each. In a shot the camera stands nearly still (it creeps 1 percent a second) or makes ONE slow move.
- **Limits in one second** (`CALM` in the kit): pan 0.17 picture widths, size 15 percent, 8 degrees round, 4 degrees up or down. `buildPath` turns anything
  faster into a cut and leaves out what would stand less than 1.1 s; `this.directed` and `faults` say so.
- **A cut is one key with `cut: true`** on the word. Never two keys 0.02 s apart: the motion blur mixes both pictures. The blur never crosses a cut (`shotAt`).
- **A cut changes the size by half or more, or the angle by 30 to 90 degrees.** Less is a jump, more than 110 degrees swaps left and right.
- **No whip pans, no sway.** What moves is the people. A car drives through a still picture; it is not followed.
- **`{ dip: true }`** between scenes for a jump in time; `{ cut: true }` otherwise; a shared view only when one action goes on over the border.
- **Judge movement as movement**: measure the speed (`tests/camera.test.ts`) and look at 8 pictures around every cut. Still pictures hide a bad camera completely.

- **The kit keeps the camera from chasing** (`letPass`): what moves fast passes through a wider, still picture; a person who walks takes the camera along only by
  what would leave the picture. **Faces are always seen** (`lightAt`): with people in the scene even `black` keeps a little light on them.

### A shot list that worked
29 seconds, 12 shots, approved by the user ("ok awesome"). Every line is one shot; the person does the moving.

| Seconds | Shot | Why it cuts there |
|---|---|---|
| 0 to 3.6 | room, `wide` 1.6 to 1.45, `yaw` 18 to 21: sits with the phone, puts it down, gets up | one whole action in one shot |
| 3.6 to 5.2 | road, 9 m, still: the car drives away through the picture | `{ dip: true }`, another place |
| 5.2 to 7.0 | landscape, 12 m, still: a small person walks in it | "there was nobody there" |
| 7.0 to 10.3 | behind the person, 3.5 to 3.0 m | on "mountains" |
| 10.3 to 13.1 | the cabin door, 3.7 m: it opens, the old man comes out | new person |
| 13.1 to 15.1 | both, 1.95 to 1.7 m, from the side: the cup is handed over | on "and he just gives", 1.2 s before the hands meet |
| 15.1 to 18.5 | both from behind on the log, 3.6 m | `{ dip: true }`, time goes by |
| 18.5 to 21.2 | one face, 0.98 m, `lens: 30, blur: 1.6` | on "when": the thought |
| 21.2 to 22.9 | picking the flowers, 1.9 m | `{ dip: true }` |
| 22.9 to 25.8 | the giving, 2.6 to 2.4 m, goes on over the border of two scenes (a shared view) | one action, no cut in it |
| 25.8 to 27.5 | the flower behind the ear, 1.3 m | a hand that acts |
| 27.5 to 29.5 | both and the lake, 2.6 to 3.0 m, slowly back | the last word |

Measured in the finished file (mean change of a small grey picture from frame to frame): typical 0.9 instead of 6.2, busy frames 4 instead of 66 percent.
