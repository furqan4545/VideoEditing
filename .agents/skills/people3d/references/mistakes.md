# Every mistake, and how it is prevented

Each entry: what it looked like, why, the rule, and what catches it now. **B** = `tests/bodies.test.ts`, **H** = `tests/hands.test.ts`, **F** = `faults()`, **eye** = only a full-size picture shows it.

## Sitting and getting up
1. **Half inside the bench.** The hips had a fixed height. → The seat is measured under the hips, for every furniture and every height of person. B "everybody sits on the seat".
2. **"Sits on nothing" on a bench with slats**; a stool was added into the bench because of it. The point under the hips fell into a gap. → Look with a radius of 2 cm (`topNear`), take the middle of six points. B "a bench with slats".
3. **A child's legs inside the sofa.** The seat is deeper than the thigh. → Slide forward until the knees are in front of the edge. B "a child on a sofa".
4. **Feet on a foot ring that is not there.** The solid cushion was taken for a ring. → A ring has air above it. B "a child on a sofa".
5. **Leaning back against air** on a stool. → Without a backrest they sag forward. B "everybody sits".
6. **Getting up into the table.** → Chair and feet go back first. B "getting up at a table".
7. **Shoes slide while getting up, body rises like a lift.** → Feet stay, chest forward first, then the legs push. B "the shoes stay where they are".
8. **Gets up into the person in front.** Nobody looked who stood there. → `makeRoom`: the other one steps back, 0.86 m. B "nobody gets up into".
9. **Sits down the wrong way round after a walk**, legs through the bench. The direction of the walk was taken as the direction of the seat. → Seats have a front. B "who walks to a bench".
10. **Walked off while still half sitting.** → A walk waits until 72 percent up. B "the shoes stay".
11. **Stands inside the seat before sitting down.** `at` of the walk was the seat. → The kit stops them in front of it. F "stands inside something".

## Hands at rest
12. **Twisted hands on the legs.** The palm had its own direction while the forearm came from somewhere else. → An empty hand goes on along the forearm; resting hands lie on the measured thigh, palm down. B "rests the hands on the thighs", F wrist over 66 degrees.
13. **Forearms through the belly, hands through the chin** between two poses. The hand took the straight line. → Around on an arc, outside the oval of the body and the ball of the head. eye.
14. **Crossed arms that do not cross, a chin nobody touches.** Fixed points in the air. → Worked out from the real body. eye.
15. **Cuffs open like tubes, gaps at swinging legs, knuckles like sausages.** → Every end is rounded and closed. eye.

## Taking and holding
16. **The cup flies beside the fist.** The cup was moved to the hand, one step late and with a guessed offset. → The thing leads, the hand gets its wrist from the grip. H, F "does not reach".
17. **The hand goes near the thing but does not hold it.** Built from `reach`. → `hold take give put`; fingers close on the real shape. H.
18. **Silly crouch while picking flowers**, both knees out like a frog. → One knee, down to the heel only for the ground. B "everybody kneels for the ground".
19. **Kneels or squats at a table or counter**; squats to give something to somebody a bit far away. The bend stopped only at the reach. → Knees only below 0.5 m; for what is far the back bends to 44 degrees and the feet step closer. B "nobody kneels at a table", "nobody squats".
20. **Hand ends some centimetres before the thing.** A formula for the bend. → Bend, measure the real shoulder, bend on, up to seven times. B "the hand really gets to things".
21. **The thing jumps up to meet the hand.** The take step began before the contact. → It begins 0.09 s after it. B "nothing rises towards it".
22. **A bag held at its side, a box by its rim.** → Kinds of grip; more than 0.1 m thick means two hands. B "a bag built by hand".
23. **Elbow up at the ear while drinking.** The same elbow rule as for lifting. → Holding arms keep the elbow down, more so when the hand is close. B "a cup gets to the lips". But not straight down either: then the wrist breaks at 73 degrees. The elbow goes out by about 25 degrees and the wrist stays below 66. B "the wrist stays easy while drinking".
24. **The cup misses the mouth** because the head looks at somebody. → While drinking the head follows the pose. B "a cup gets to the lips".
25. **A flower picked from the ground comes out of the shoe / a cup is taken by its rim from above.** → Low things have a grip of their own, high on the stalk or around the side. H.

## Putting down
26. **The cup sinks into the wood or hangs above it.** → Its lowest corner after turning is what stands. B "puts it back exactly".
27. **After putting it down it floats away with the hand.** The place that was remembered was the same object that later moved on. → Copy every remembered place. B "drawn frame by frame and drawn at once".
28. **A phone or keys stand on end.** The phone had a lamp inside, and that counted as "carries something, stay level". → Lamps do not count; phone, keys, letters, flowers lie. B "keys, letters and phones lie".
29. **Stretches the arm behind the back towards the table, then whips round.** The arm began before the turn was done. → `inTime`: first face the place within 57 degrees, then the arm; `at` moves later and the check says by how much. B "behind the back".
30. **Squats with both fists in the air after putting a present down.** She had cheered before, and the arms went back to it. → A hand that takes something ends raised arms. B "after cheering".

## Giving
31. **Both hands in the same place, or a gap between them.** → The taker's grip leaves room for the giver's; both hold it 0.36 s. H.
32. **The giver still walks while handing it over.** A step waited for its own hand-over to end. → Only earlier hand-overs block the feet. B "the giver has arrived".
33. **Back to the camera, face hidden.** → The giver steps to the side from which both faces are seen. F "stands between the camera".
34. **Through an open door or a wall.** → `movedAt`, F "something solid stands between".
35. **Too little time after picking it up**, so the arm swings through the body. → F "too little time"; 1.2 s, from the ground 1.6 s.
36. **A cup stays in the air when somebody shakes hands.** → It goes to the other hand first. B "a full right hand".
37. **The hand goes into the mouth, then the flower jumps into the hair.** There was no movement for it, so it was faked with `bring` and a second flower that appears. → `tuck`; F "goes into the head". When a movement is missing, build it in the kit, do not fake it in a scene.

## Two people
38. **Walks through a table or another person to shake hands.** → `route`. B "they walk around a table".
39. **Hug in which nobody holds anybody**, chests inside each other. → Chest depth of both, heads on opposite sides, hands on the back, knees for a child. eye.
40. **A friendly hand on the shoulder that first flies up over the own head.** Anybody within 72 degrees of the same direction counted as "beside". → Around the neck only side by side; otherwise straight onto the shoulder, over chin height at most. B "never goes over the own head".
41. **An arm around somebody with flowers in that hand**: the hand dives to the ground, because the target was the origin of the person, their feet. → Change hands first; a person is touched at the shoulder. eye.

## Poses
42. **Jumps for joy and stays in the air.** The highest point was a pose. → `jump` is a movement that lands. B "a jump goes up and comes down". Whatever cannot be held in real life is a movement.
43. **Lies down like a felled tree, gets up like a vampire.** → Through sitting, at least 1.6 s. eye.
44. **The bar rises by itself, fists beside it.** → The bar goes with closed hands. eye.

## Places and light
45. **Grass on the road, a road through a hill, a car beside it.** → `road` and `drive`; land is level along it. B "a car follows its road".
46. **A second door in front of the cabin door; somebody comes through the wall.** → The cabin's own door and `spot()`. B "comes out of the cabin".
47. **A window right through a door.** The room put a window there by itself. → A door in a wall moves it away and gets an opening. eye.
48. **A hand "opens" the door while hanging down.** The target was the origin of the door, on the floor. → Big things say where they are touched (`touch`): a door at its handle. B "the hand goes to the handle".
49. **Umbrella over the eyes.** Short stick, held at the belly. → Longer stick, held at the chest, edge 6 cm above hair or hat. B "an umbrella is above the head".
50. **Milky face behind a hanging lamp.** → Weak visible cone in rooms. eye.
51. **A face white as paper.** A lamp close in front of it. → Dimmed within 1.5 m; no lamp in front of faces. eye.
52. **Very dark skin loses its mouth when laughing; a beard looks like a mask from the side.** → Mouth and lips go by the skin; the beard runs up as a sideburn into the hair and has the same material. eye.
53. **The sun wanders over the sky** when the light changes. → Its glow goes out and comes up again. eye.

## How we worked
54. **Called good from small overview pictures.** The twisted hands, the bench and the flying cup were all visible at full size and invisible at 300 pixels. → Judge contact only at 700 pixels and more.
55. **Only the end poses were looked at.** → 0.2 s before and after every contact.
56. **State between pictures.** A smoothing that remembered the last position: right in the preview, wrong in the film, because several workers draw it in pieces. → Pure function of time. B "the same moment always looks the same".
57. **Patched one scene.** The next scene had the same fault. → Repair the rule, add a test and a sentence in `faults()`.
58. **A false alarm costs as much as a fault**: the scene writer obeyed it and built a stool into a bench. → A new check runs over all old scenes first.
59. **Two helpers changed the same function**, and the join glued two functions together. → Separate parts, own copies, a three-way merge, `node --check`, all tests.
60. **The film was sent without its voice.** The drawing has no sound. → `render.sh` with the sound file; `ffprobe` before sending.
61. **Four hours of review rounds while the film lay ready.** → Send it, say what is open, ask.

## Added later
62. **The wrong arm reaches across the body.** The hand was chosen when the line was written, before the walk, the turn and the seat that came after it. → Choose the hand when the whole scene is known (`nearer`, in `untangle`). B "the nearer hand takes a thing".
63. **Everything that depends on where somebody is must be worked out after all moves are known** (bends, walks and turns still shift while the scene is settled). Seen three times: the hand, the arm before the turn, the giver who still walks.
64. **A camera like a roller coaster**: zooms from 12 m to 1.3 m inside one sentence, whip pans of 70 degrees in 0.3 s, a constant sway. The guide asked for "a camera that never stops". → Shots and clean cuts, with limits in the kit. `tests/camera.test.ts`, F "camera:".
65. **A fake cut**: two keys 0.02 s apart. The blur laid two pictures over each other. → `cut: true`; blur stays inside a shot. camera test.
66. **Only still pictures were checked**, so nobody saw how fast the camera was. → Measure speed over the whole film before sending.
67. **The check said "nothing" because it had crashed** (a drawing call that was missing in the test world, on every scene with trees). → A check that cannot run says so. After every change to the kit run it once on a scene with a known fault.
68. **Flowers in a meadow were taken for a low table**, so nobody knelt down far enough and the bunch jumped 24 cm to the hand. → A table is a surface (`boardAt`), not single points. B "who kneels already goes lower".
69. **A wrist folded by 130 degrees while pulling a flower out of a bunch**: its place was taken from the start of the scene. → A thing inside a held thing is where that is held at that moment (`hostOf`). B "a flower pulled out of a bunch".
70. **One empty picture between two scenes**, seen as a flash: one scene ended at 15.0666 s, the next began at 15.0667 s. → Start times are rounded down on both sides (`sceneTimes`); look for pictures without contrast in the finished film.
71. **The first shot was so dark that nobody saw the face** (`light: "black"` and one small lamp). → Where people are, key, sky and surroundings have a lowest value. camera test "never black".
72. **The camera ran after a car** although the guide said not to. A rule that matters belongs into the code, not only into the guide. → `letPass`. camera test "a car drives through".
