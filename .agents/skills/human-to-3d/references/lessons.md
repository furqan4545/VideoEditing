# What went wrong on the first film, and the fix that is now built in

- **The lens value in the clip is not the lens in the picture.** The phone writes "20 mm", video stabilisation crops about 1.25x. Two marked frames solve it (1302 px instead of 1018). One frame: the crop is assumed.
- **Front camera = mirrored.** Un-mirror the clip (`--flip`), or the screen and keys of the 3D twin read backwards.
- **Depth models bend.** The model is right on the laptop and wrong at his face by half. So his distance comes from the width between his eyes (63 mm) and the object's from its size.
- **A wall is a plane.** Depth from the model made the wall wobble. The desk and the wall are now exact planes; only he is a relief.
- **The wall cut the laptop's lid in half** because the marked line was the window sill, not the wall. That is what `"behind"` is for.
- **His hand at the edge of the frame looked like orange peel** from the side. Parts of him that are not joined to his body leave in the first tenth of a second (`isle`), and everything fades where the camera sees a side the phone never saw.
- **A hole under his chin:** do not tear him at depth steps. Stretched skin for three fast frames looks right, a hole does not (`tear` is 0).
- **His shoulder vanished behind the laptop** for one frame. He is always forced in front of the desk, the wall and the object.
- **Shirt ghost over the trackpad:** he must be gone by the time the camera slows down (`him`), or the camera must be past him.
- **The seam where his arm had covered the laptop:** the 3D twin was too dark. It is now lit by the room's own picture, and its colour is what the phone sees, not the maker's colour.
- **A shadow plane on the desk flickered** against the desk. The shadow is part of the desk now.
- **The 3D model's own wallpaper** peeked out round our screen: `"hide"` in the object file.
- **On the way back the screen showed the wrong page next to the real one.** Put the real screen picture (`screen.jpg`) back on the 3D screen before the room returns.
- **Footage must come out of the grade untouched.** Everything runs through one highlight curve; footage goes in through its inverse. ACES (film3d's look) cannot do that, so this engine has its own last pass. Footage white is 1.45, glow starts at 1.5: only real lights glow.
- **Skin colours:** the film is written and tagged as BT.709. Without it skin shifts.
- **The studio voice on a short, dull mic take:** one pass left 3 dB. Running the finish on its own result twice more and a gentle correction got it to 1.9.

## Numbers that worked (MacBook film)

Flight out 1.25 s, back 1.1 s. Past his cheek at 0.3 s. Lens 73 degrees at the phone, 66 on the way, 54 at the laptop, 43 for the wide view. He slows to a stop over 0.9 s and is gone at 0.7 s.
The song: start it so that the drop is the take-off; the second hit, 8 beats later, is the moment the pieces snap together.

# What the full-length films added (1 Jan 2027)

- **Do not bring him back in the middle.** The first 62 s version did, with 3D pages sailing round his head: rejected. Full-length explainers are `single-cut-3d-explainer-human`.
- **Waiting clip:** `sway` runs his quiet frames (mouth closed) to and fro as a slow sine; good for the last half second.
- **Words placed in metres end up anywhere.** Place them in pixels at the moment they are read (`S.pin` in `stage.js`), and hide them before the camera moves them off the edge.
- **Small words that fly cannot be read.** Let them come in (0.25 s), stand (0.4 s), then go to their place.
- **Light lines vanish on white** (they only add light): `solid: true`. **Yellow captions on white pages:** dim what is behind them, or `GlowCap.opts.cloud`.
- **Everything must follow from `t` alone.** Two browsers render every second frame each; a value kept from the last frame is a flicker.
- **Logos from SVG come out black:** the picture is flipped, so the faces point inwards. `S.logo` turns them.
- **The MacBook's screen is 344.6 x 231.7 mm**, so its canvas is 3456 x 2324, not 3456 x 2234: only matters when something has to match it exactly.
