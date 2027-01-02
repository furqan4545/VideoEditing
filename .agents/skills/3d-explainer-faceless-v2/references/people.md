# People made in code

Blender + MPFB (free human generator) + the MakeHuman packs (CC0) + own hair, strand by strand. Files: `person.py` (body, skin, light helpers), `groom.py` (hair), `anim.py` (hair and lashes follow the skin, rendering), `cast.py` (the same people in every scene).

## The cast
| Key | Who | Look |
|---|---|---|
| YOU | the business owner, the "you" of the story | brown hair, beard, blue shirt. Face loop: `youfilm.py` (clip `face`, 102 pictures, loops) |
| W | the customer | red-brown bob, green knitted sweater, jeans |
| M | her husband | short brown hair, grey polo |
| B | young friend | dark skin, short hair, mustard sweater (in `friends.py`, `team.py`) |
| C | older friend | white hair, glasses, navy shirt (in `friends.py`, `team.py`) |
| K | hand at the laptop | `laptop_final.py` |
| tire man, driver | France 1900: moustaches, flat cap, apron, bowler hat, suit | `car.py` |
| barista | young man, dark tee, leather apron | `cafe.py` |
Keep the same people through a whole film. YOU is a made-up face: never make the face of a real person.

## A new person
```python
import cast
cast.SPEC['X']=dict(macro=dict(gender=1.0,age=.5,muscle=.6,weight=.5,proportions=.75,height=.5,race=dict(asian=.9,caucasian=.1,african=.0)),
  skin='young_asian_male', tone=(.95,1.0,.5), face=SM(.66), clothes={'top':C_('male_worksuit01')})   # adults only: age .5 and up
a=Actor('X',(0,0),0)
```
`tone` = saturation, brightness, hue of the skin photo (calm it: saturation .8 to .95). `SM(x)` = a smile. Clothes and skins: folders in `blender-home/extensions/.user/user_default/mpfb/data/{clothes,skins}` (70 clothes: suits, work suit, shirts, sweaters, hoodies, cardigans, glasses, hats, shoes; skins for young, middle-aged and old African, Asian and Caucasian people).
Cast only grows head hair for YOU, W and M. For others append your own to `a.hs` right after creating the actor: `haircut`, `longhair`, `brows`, `sideburn`, `moustache` from groom.py, `strand(body,'wild_thick_beard',mat,length=.3)`. Copy the calls for B and C in `friends.py`. `hair_mat(name, melanin 0..1, redness 0..1)`.
Recolour clothes with `paint(part,(r,g,b),strength)` or `tint(part,hue,sat,val)`.

## Moving
1. Finger poses once: `a.hand('R','hold',(60,74,40),thumb=[...])`. kind `fist` = closed round something, kind `palm` = lying on or behind something.
2. For every frame: `a.start()`, sways, `a.look()`, `a.fingers()`, `a.reach()`, `a.save(f)`. The thing leads, the hand follows: first the matrix of the thing at second t, then the hand from it.
3. `a.ready(FR)` keys the bones and grows the hair. In `step(f)`: `a.expr(...)`, `view_layer.update()`, `a.follow()`.
- Always wrap posing in `un=hide_all(); ...; un()`, or it takes minutes.
- `eyes_to(a, world_point, pose, t)` puts the eyes exactly on a pixel. Do this for every person in the frame.
- Two people never stand frozen: sways of 1 to 2 degrees, `sin(t*1.3)` with a different number (1.1 to 1.5) and start for each person, blinks every 1 to 2 s, the head turns to the thing and then to us.
- Nods: 2.5 to 3.6 degrees at 1.5 a second. Expressions change over .3 to .8 s.

## Traps
- Order in `person()`: body, face, skeleton, THEN eyes and clothes, or skin pokes through.
- Jeans and shirt are one garment in the MakeHuman outfits. `Actor` throws the shirt away when a separate top is worn.
- Tops need a push outwards of 2 to 8 mm (modifier `room`), or elbows poke through.
- The ready-made haircuts and moustaches of the packs look bad. Only the beard `wild_thick_beard` at a third of its length is good.
- TOO FAR in the log = a hand misses. Move closer or lean, never stretch.
- Hands: fingers never cover the middle of a door, and the thumb lies on the rim (`house.py` closes it until it touches).
