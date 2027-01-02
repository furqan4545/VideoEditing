# 3D shapes, places and finished scenes

## 1. Shapes made in code (import and use)
| Call | What | File |
|---|---|---|
| `box(name,lo,hi,mat,bevel)` | any box with soft edges | props.py |
| `lathe(name,profile,seg)` with `spl(points)` | anything round: bottles, glasses, cups, lamps, wheels, hubs, shower heads | props.py |
| `strip(name,line,widths,mat)` | ribbons, bands, straps, strings | props.py |
| `Plate('phone'/'card',w,h,img)`, `slab`, `rrect` | phone, tablet, printed card, sign, book cover | parts3d.py |
| `bottle()` | gift wine bottle with bow, label and tag (`tex/label.png`, `tex/tag.png`) | props.py |
| `WineGlass(name)`, `.wine(M,ml)` | glass with wine that stays level while it tilts | props.py |
| `chefknife(length)`, `knifebox()` | knife, slim gift box with the knife | props.py |
| `gbox(...)`, `bow(...)`, `paper`, `glow` | gift box with a hinged lid and light inside | five.py |
| `mugmesh`, `platemesh`, steam | mug with a name plate, 30 names on a shelf | cafe.py, cafetex.py |
| `torus`, `key`, engraved round tag | key ring with a brass tag | house.py |
| bills, `engrave.py` | money that carries a face: "Bank of Good Gifts" (never real currency) | bills.py, billtex.py, ads.py (`billmesh` = flying, bent notes) |
| coins, name cut into steel | copper coins with a face, decals on a blade | blade.py |
| water: jets, drops, splashes, puddle | burst tap | sink.py |
| shower head, streams, foam, steam | bathroom | shower.py |
| big lit sign on a pole with a money slot | billboard | ads.py, adsart.py |
| spoked wheel, tread that wears away, dust, racing road | car wheel of 1900 | tire.py |
| dashboard, steering wheel, moving road, phone holder, map | inside a car | drive.py, drive_tex.py |
| apron, rolled sleeves, flat cap, bowler, book | clothes made round a body | car.py |
| fork, knife, linen, candle flame | restaurant table | pg_kit.py, guide.py |
| old book page with three engravings | any 3D picture as an old print | pg_art.py, pg_engrave.py, pg_tex.py, page.py |
| fur on a scan, collar, tag, tongue | dog | dog.py, dog_tex.py |
| chopping board, peppers cut by physics | hands cutting | handfilm.py |
| megaphones | three customers shout | team.py |
Materials: `mat()`, `glass()`, `image_mat()`, `tex_mat(name,'wood_table_001',scale)` (wood, floor, brick, cobbles, dirt from film3d's textures), `screen_mat()`.
Take one builder out of a scene file: `exec(take('five.py','def paper','def put'))` (from `parts3d.py`), or copy the lines.

## 2. Places
| Place | How |
|---|---|
| kitchen, day / night | `kitchen()`, `night()` (parts3d.py) |
| dinner table in the same kitchen | dinner_final.py |
| workshop | ask.py, you.py (HDRI `carpentry_shop_02`) |
| coffee shop with mug wall | cafe.py |
| front door of a house | house.py |
| street at night | ads.py |
| old shop and road | car.py, tire.py |
| restaurant table | guide.py |
| bathroom | shower.py |
| desk with a laptop | laptop_final.py, ui.py |
| wood table from above | bills.py, blade.py |
| park | dog.py |
| coloured studio wall that changes colour | team.py |

## 3. Free models
- Poly Haven (CC0): `python3 getph.py NAME ...`, then `load_ph('NAME')`. Names: `out/ph_models.json` or `https://api.polyhaven.com/assets?t=models`. Here: drill, tape measure, brass pan and pot, enamel pot, plant, vase, lemon, apple, wooden bowl and plate, candle holders, hanging lamp, shrub, tree, grass, stones.
- film3d's library (`~/Movies/film3d-assets/glb`, 200 models): `load_glb('NAME')`. Used here: chefknife, mbp16hi (MacBook), iphone13, megaph, mugA, cutboard, fordt (old car), oldtires, toolboxM, dogtibu. Also: keys, clocks, cash, cameras, shops, van, house, furniture, gym, trash cans, envelopes, plants. Find and add more with `~/.claude/skills/film3d/scripts/assets.py find "..."` / `get`. **CC BY models need their author in the description** (`assets.py credits`).
- The dog: 3D scan by my-take3D (Sketchfab, CC BY). Write "Dog: 3D scan by my-take3D (Sketchfab, CC BY)" in the description.
- Light photos (Poly Haven, CC0): 10 in `hdri/`, more from `https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/4k/NAME_4k.hdr`.
- Nothing paid, no stock footage of people.

## 4. Finished scenes, ready to reuse (`./reuse.sh NAME`)
Pictures and pixel track are in `~/Movies/3d-explainer-assets/clips`. `t0` in film.json = the second where the clip starts in your film, `rate` makes it faster or slower.
| Clip | Pictures | Shows | Track keys |
|---|---|---|---|
| face | 102, loops | YOU smiles at us (for bubbles, coins, phones) | |
| kit | 172 | he hands the bottle to the couple in the kitchen | |
| gift | 88 (from 84) | he hands over the knife box | |
| din | 126 | the couple drinks wine at night | |
| wine | 36 (1080x1488), winehi | bottle on a table, glass runs empty | |
| cutf, cutw | 73, 40 | a hand chops peppers (cutf loops from picture 15) | |
| team | 132 | three customers lift megaphones, wall turns red | (bell of the megaphone: examples/gift-reels, `BT`) |
| lap | 80 | finger points at a number on a laptop | |
| bl_plain, bl_coins, bl_name, bl_both, billhi | stills | knives, coins, bills from above | plain, coins, name, both |
| love | 72 | she looks at the knife and smiles | |
| sink | 162 | the tap bursts, she looks up at the knife | steel, head |
| friends | 84 | three people look at her phone, then at us | screen, r |
| car | 156 | France 1900: the tire man gives the driver a red book | lamp, book |
| page, guide | stills | the old page (hotels, restaurants, mechanics), the Michelin Guide of 1900 and the bottle | hotels, restaurants, mechanics, wheel / cover, red, label |
| tire | 114 | the wheel rolls, wears out, goes flat | hub, wheel |
| ask | 144 | wine in one hand, knife in the other, he puts the wine down | label, box |
| ads | 102 | he feeds money into a glowing AD sign | door, r |
| five, fivehi | 96, still | five gift boxes open | door, r |
| house | 96 | happy couple, brass key tag THE MILLERS | door |
| drive | 108 | phone holder in a moving car | door, r |
| dog | 99 | white dog with tag BELLA | door |
| shower | 105 | he sings under the shower | door |
| cafe | 120 | the barista hands her the mug SARAH | door |
Don't build a second film only from old clips: viewers notice. Reuse one or two, build the rest new. After approval `./keep.sh NAME` puts new scenes here too; add their line to this table.
