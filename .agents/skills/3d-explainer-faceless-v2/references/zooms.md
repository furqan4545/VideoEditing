# Zooms and joins

## Three ways over (film.json, `leave.mode`)
| Mode | What happens | Needs |
|---|---|---|
| `in` (default) | the next scene opens inside this scene's door and grows to full screen | `door` on this scene |
| `out` | this scene shrinks into a place in the next one (a laptop screen, a phone, one tile of a wall) | `enter` on the next scene |
| `match` | into a plain patch of one colour, out of a patch of the same colour in the next scene. The nicest one | `patch` on this scene, `enter` on the next, both `[x, y, half width, half height]` |
A door is `[x, y, r]`, `[x0, y0, x1, y1]` or an oval `{"x":,"y":,"rx":,"ry":}`, or the name of a key in the scene's pixel track (then it follows the picture).

## Scene keys
`name`, `clip` (folder in human/clips, default = name), `frames`, `t0` (film second of its first picture), `step` 2 when every second picture is new, `rate` (speed), `loop`, `off` (start at a later picture), `drift` (slow push, default .010), `leave`.
`"kind":"wall"`: a wall of small pictures (`tiles`: 30 files, 32 x 32 on screen), with `portrait` a big face forms out of them (`face`: [from, to] seconds). Enter it with `out`, leave it with `in` and a door.

## Joins that worked in the gift reels
| From | Point | To |
|---|---|---|
| wine glass | the bowl of the empty glass | a knife cutting |
| cutting | pull back | wall of 1,000 dinners that forms his face |
| his face in a thought bubble | the bubble | his portrait |
| three customers | the mouth of the megaphone | the book, the kitchen, the five boxes |
| book title | the letter O | the kitchen |
| kitchen | the bottle | the dinner, seen in the glass of the bottle |
| money | his portrait on the bill | the kitchen again, now with the knife |
| laptop | the picture on the screen, out and in again | ad numbers |
| gift box | the knife inside | cutting |
| wood table | pull back, one long zoom out | coins, one knife, both knives |
| knife | the little heart after the name | she smiles |
| steel in her hand | steel of the knife on the wall | the burst tap |
| his bubble | his face is the contact picture | her phone with three friends |
| phone | the screen | the marketing department |
| megaphone (goes dark) | glass of an old headlight, a year counter runs back | France 1900 |
| red book | its cover opens into its page | the old page |
| printed wheel on the page | the same circle | the real wheel rolls |
| red hub cap | plain red of the cover | the Michelin Guide |
| wine label | wine label | the workshop |
| gift box / key tag / phone / dog tag / shower head / mug | the flat shape itself | the next business |
| last picture | shrinks into a circle | his profile picture |

## Rules
- Plan the chain before building: write one point per join. "Nothing connects them" = a cut, so change the picture.
- The word leads: a zoom starts about 0.1 s after the last word of a line and lands just before the first key word of the next line.
- Round and upright shapes fill best. A wide shape shows only a strip of the next scene at first: put its hero in the middle.
- The same colour on both sides (steel, red, paper, black glass) hides the join completely.
- Never two zooms right after each other without at least 1 s of rest.
- A scene that is used twice with other words: give it another `t0`, `rate` or `off`.

## The page
`film/comp.html?play` plays it in a browser, `?t=12.5` shows one moment. `window.FILM_API` has `over(f)`, `add`, `tf`, `show`, `E`, `sp`, `scene(name)`, `track(scene,key,t)` for `film/scenes.js`. Everything must be a pure function of t.
