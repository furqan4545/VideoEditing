# Every setting (measured from the two approved gift reels, 2 Jan 2027)

## Film
| Setting | Value |
|---|---|
| Size, rate | 1080 x 1920, 30 fps. People are rendered every 2nd picture (15 new ones a second), zooms at the full 30 |
| Length | 60 to 75 s. Voice 1.20x with the pitch kept, about 3.2 words a second |
| Scenes | one per spoken line, 2.5 to 6 s each, about 15 to 18 in a film |
| Opening text | first 3.0 s, still, there from frame 0, fades in the last 0.12 s. White box, radius 20, SF 800, 70 px, line 84 px, black `#0a0a0a`, two lines, top y 196 (300 when something sits above) |
| Captions | TikTok Sans 800, 70 px, white, black outline (two rings of 24 shadows, 3 and 6 px) plus a soft shadow, one yellow word `#ffd60a`, y 1400 (1580 when the thing is there), 1 to 4 words, at most 26 letters (about 880 px), on 0.03 s before the word |
| Safe area | everything that matters inside x 100 to 980 |
| End | 3 s, see "End card" |

## Zoom (film/film.js)
| Setting | Value |
|---|---|
| Curve | `io(u) = u*u*u*(u*(u*6-15)+10)`, the scale grows as a power (equal speed at every size) |
| Length of a zoom | 0.75 to 1.0 s. 1.1 to 1.2 s for a big one (factor over 10) |
| Where the camera looks | the point keeps its place and drifts to the middle (`into`) |
| Between zooms | slow push `exp(.010 * seconds)`; the next zoom starts from that size, so there is no jump |
| Next scene in a door | fills the door completely, fades in during 2 to 30 % of the zoom, the shape opens to full screen from 38 to 97 % |
| Match (steel to steel, red to red, label to label) | into a plain patch until it fills the screen with 6 % to spare (at most 26x), 0.1 s crossfade in the middle, out of the other patch |
| Motion blur | shutter 140 degrees, 5 to 40 captures a picture, one per 1.7 px of movement, added by the page renderer only |

## Blender
| Setting | Value |
|---|---|
| Engine | Cycles, METAL, GPU only, denoising on, `kernel_optimization_level='OFF'`, motion blur OFF (long runs with it stand still for ever) |
| Samples | 46 for the film, 24 for a look, 8 for a pixel track, 56 to 64 for stills |
| Colour | AgX, look "AgX - Medium High Contrast" |
| Camera | vertical sensor 36 mm, f/3.2 (close portrait) to f/7 (several people), depth of field always on |
| Framing | `View()`: level camera at eye height minus 5 cm, 1.12 m away, 2040 px per metre at 1 m, eyes on y 525; waist-up people |
| Time | about 6 s a picture when nothing else renders, 10 to 12 s while tests run; a 1080 x 1920 scene with one person 5 s, dog with fur 11 s |
| Hair | 60,000 to 100,000 strands, 0.05 mm thick; `h=.4` for looks |

## Light
| Place | Recipe |
|---|---|
| Kitchen by day (default) | `day_light()`: HDRI `brown_photostudio_02` at .55; key left (-1.6,-2.3,2.4) 50 W warm (1,.95,.88), size 1.5; fill right (1.8,-1.9,2.0) 22 W; hair light right back 28 W (1,.92,.80) and left back 11 W; low front fill 5.5 W |
| Same kitchen at night | `night()` for the window, HDRI .22 to .34, candles and warm lamps (see dinner_final.py, five.py) |
| Workshop portrait | HDRI `carpentry_shop_02` 1.0, turn 90 to 96.5 (you.py, ask.py) |
| Fine restaurant | `warm_restaurant_night` .13, turn 150, candles (guide.py) |
| Coffee shop | `brown_photostudio_02` and warm areas, brick wall (cafe.py); `warm_restaurant` .42, turn 120 is the other warm room |
| Street at night | `cobblestone_street_night` .58 (ads.py) |
| Morning outside a house | `goegap_soft` .65 plus a sun of 3.3, 9 degrees soft (house.py) |
| Old road, golden hour | `goegap_soft` .85 to 1.25 (car.py, drive.py), `evening_field` .50 (tire.py) |
| Park | `sunny_vondelpark` .42 (dog.py) |
Cream cabinets, dark oak island (top at z 0.94), dark brown table wood `wood_table_001`, floor `wood_floor`.

## Parts over the picture (film.json "parts")
| Part | Look |
|---|---|
| bubble | round picture of the person he thinks of, 290 to 350 px, white dots 16, 23, 32 px leading to the head, pops in with a spring (.5 s), bobs 5 px |
| chip | white pill, TTS 800, 40 px and up; yellow `#ffd60a` for money |
| sign | hanging black sign with a gold line, drops in .6 s and swings out |
| mark | red cross `#d81e12`, green tick `#1fb954`, 124 px, white rim |
| line | hand drawn frame, underline or ring, 10 px, yellow, drawn in .34 s |
| lens | round magnifier, 500 px, white rim 9 px, grows out of the thing and goes back into it |
| count | number that runs (years, dinners), 76 to 84 px |
| screen | a small web page that fills a phone or screen in the scene |
Springs: swift spring "bouncy", .40 to .60 s.

## Sound (sound/mix.py)
| Setting | Value |
|---|---|
| Voice | Ali's clone, VoiceStudio profile `2e476f7b`, engine Fish Audio Drama 3, 4 takes a part, studio finish, 1.20x (rubberband, pitch kept), lines levelled, pause at most 0.16 s |
| Song | Eden Avery, "Melting Glass" (royalty free), from 93.37 s: its drop (96.8 s) lands 3.42 s into the film, on the second line. Another song: put the start so that its first big beat lands on line 2 (`music-intro` or earshot finds the drop) |
| Song level | 15 LU under the voice, one steady level all the way (a 3 s running level is evened out, 0.5 to 2.2x) |
| Effects | his `click.mp3` / `enter_sound.mp3` in turns for everything that pops, `woosh_1` / `woosh_2.mp3` in turns for every zoom, one page sound. All at one level, 23 dB under the voice, below 160 Hz cut. No booms, pops, chimes, generated sounds |
| Cues | air on the middle of a zoom, tick on the word; about one every 1.5 to 2 s |
| Master | -14 LUFS, limiter .84 (about -1.5 dB) |

## End card (film.json "end")
Starts 0.2 s before "Follow". The last picture shrinks in .96 s into a circle of 370 px at (540, 640) and turns into his real profile picture (fade from 66 to 96 % of the move) with the Instagram ring, on the paper of the first frame.
"build_andlift" SF 800, 112 px, at +.58 s, blue Follow button `#3797f0` 580 x 168 at +.76 s, pressed at +1.50 s, "Following" at +1.53 s, then it stays until 3 s.
His words (2 Jan 2027): the brand name with the profile picture, asking them to follow. The voice says "Follow for more ... like this."

## Files out
H.264, crf 18, AAC 192k, plus a phone copy under 30 MB. Cover 1080 x 1920 PNG, one huge real object and one bold spoken line (SF 900, 126 to 142 px, white and yellow), readable at 130 px. Description 1,600 to 2,000 characters, only things the film skipped.
