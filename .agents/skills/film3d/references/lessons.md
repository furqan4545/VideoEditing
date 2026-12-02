# What went wrong on reel 53 and what fixed it

- **Toy look:** v1 (code-drawn models on white paper, numbers and words on screen) was rejected. Real downloaded models, real people,
  dark light, words only in the captions and on real screens: "THIS IS FUCKING AWESOME".
- **Every claim is an action.** Money: a man hands over a case, notes burst out. "Mac first": a man carries the cube past the Windows
  desk and gives it to the Mac user. "Won't connect": a presenter shrugs at the camera with the whole hall asleep behind him. "When the
  update is done": the man becomes a skeleton under cobwebs, the ring keeps spinning. Find the person and the object before the lens.
- **Black void:** a set with only spots is black. Add `K.arena` (or a sky), hemisphere 0.6 to 0.9, `envI` 0.4 to 0.8, light strips on walls.
- **Blown whites:** laptops, shirts and wet floors blow out first. Cut the spot, not the exposure. A coloured spot aimed at a glossy
  floor makes a hot blob: keep those under 150 (arena) or move them out of the mirror angle.
- **9:16:** a tug of war, a seesaw or a street does not fit sideways. Stage it along the depth, or walk the camera along it.
- **Turning round:** a camera that turns 180 degrees shows the empty side of the place. Turn the person instead, or put strips there.
- **A camera key whose look-at passes through the camera** gives black frames: add a key in the middle that looks sideways.
- **Never name a helper like an engine helper** (a logo painter called K.win broke the time-window K.win).
- **Order of `const`s in update():** a value used above its line throws only at that moment of the film: check stills of every second.
- **Image sequences:** wrap the index with ((i % n) + n) % n; a negative index is a broken image and stops the render.
- **Walk clips** carry root drift; the engine removes it. If feet slide, match the group speed to the stride.
- **Falling objects:** let the camera fall with them for a full second, so the size is felt, then land on the word.
- **Wide rooms are dark in thumbnails:** light the crowd from above (spot 1000+ in a big hall), make the stage wall brighter.
- **Captions:** lower third only, white 600, shadow; black ink only on a bright calm picture. Re-run captions.py after every picture change.
- **Sound:** cues from the words (`cues.py`), his click / enter and soft air at one very low level, 74 cues in 90 s; music 15 LU under him,
  silence on the punchline. Realness needs the film's own audio check with earshot.
- **Review order that worked:** stills per set while building, a contact sheet of the whole film, a draft render, the join sheet, then fix,
  draft 2, final. Send an early clip of the hook so he can stop you.
