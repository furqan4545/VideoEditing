---
name: talking-head-editor
description: Edit a raw video of someone talking to the camera into a finished vertical reel, short or TikTok. Cuts bad tries and long pauses, cleans the voice, puts the eyes, captions and pictures in one fixed screen template, and adds music and soft sounds. Use it when someone gives a raw talking video and asks to edit it, cut it, caption it or make a reel from it. Needs only uv and ffmpeg (Mac, also written for Windows and Linux), no paid tools and no editing account.
---

# Talking head editor

One script, one template, the same look on every video. The template is Robert McKeaveney's ([his reel](https://www.instagram.com/reel/Dg6x99WzwX5/)),
measured on its frames. All numbers are in `template.json`. Never restyle, move or resize anything for one video.

## The four rules

1. **Eyes** on one line, about a third of the way down the screen.
2. **Words** right under the chin, 1 to 3 at a time.
3. **Pictures** above the head or under the words, never at the edges.
4. **Nothing** on the right side or at the bottom: the app's buttons and the description sit there.

`reference/template.png` shows it. Send it to the person before they film.

## Edit a video

Needs [uv](https://docs.astral.sh/uv/) and ffmpeg (Mac: `brew install uv ffmpeg`. Windows: `winget install astral-sh.uv Gyan.FFmpeg`). If one is missing, ask before you install it.
The first run downloads Python packages and the Whisper speech model (about 1.5 GB). All the editing runs on this computer. So far it was only run on a Mac.

```bash
T="<this skill's folder>/scripts/talk.py"
uv run --script "$T" start TAKE.MOV myvideo        # cleans the voice, writes every try with its time into myvideo/tries.txt
uv run --script "$T" cut myvideo                   # after you filled myvideo/lines.json
uv run --script "$T" captions myvideo              # writes captions.txt, then the caption pictures
uv run --script "$T" render myvideo --music take-this-higher --land "the key word"
```

1. **start.** Read `tries.txt`. For every line pick the **last full try**. Never join two tries of one line. If the person gave a script, follow its order.
   Not English? Add `--language es` (or fr, de, ...). A voice that was cleaned elsewhere: `--voice FILE`.
2. **lines.json:** `"lines": [{"from": 2.40, "to": 5.20, "text": "The line, spelled the way it should read."}]`, times from `tries.txt`. `speed` 1.10 is a little faster than they
   spoke, same pitch. Use 1.0 to keep their pace.
3. **cut.** It must say `pauses over 0.2 s: none`. Read each `heard` row: the same words twice in a row is a hidden false start, so move `from` past it and run cut again.
4. **captions.** Read `captions.txt`, one caption per line. Fix names and bad breaks, run the step again. `{spoken|shown}` shows other words than the ones said.
5. **pictures.json** (optional): `[{"src": "site.png", "place": "bottom", "from": "a website", "to": "and it"}]`. Places: `top`, `bottom`, `top-wide`, `bottom-wide`, `full` (an upright
   1080x1920 capture). `from` and `to` are words that are said, or seconds. Paths are inside the project folder. Screen recordings work too. Show the real thing being talked about, captured at twice the size.
6. **sounds.json** (optional): `[{"sound": "click", "at": "a website"}]`.
7. **render.** Look at `check.jpg`: eyes in the green, nothing in the red. Fix, render again, then hand over `final.mp4` with `credits.txt`. Pass on what it says about the camera distance.

## Captions

White, black outline, no box, no colours, no emoji, lowercase, no punctuation. They change exactly on the word and stay in one place. The font is TikTok Sans (free, in `fonts/`). The original
reel looks like Proxima Nova Semibold, a paid font: someone who owns it can put `ProximaNova-Semibold.ttf` into `fonts/`.

## Music

One steady level, 15 LU under the voice. The song starts a few seconds before it kicks in, so it builds under the first line. `--land "WORDS"` makes it kick in on those words. Without `--land` it kicks in at 4.5 s.

**Free, fetched by name.** If nobody names a song, use the first one.

| `--music` | Song | Artist | Kicks in at | Licence |
|---|---|---|---|---|
| `take-this-higher` | Take this Higher (124 BPM) | Michael Ramir C. | 0:11.6 | [Mixkit Stock Music Free License](https://mixkit.co/license/#musicFree): social posts and ads are fine, no TV, radio or games |
| `lets-move` | Let's Move (120 BPM) | Michael Ramir C. | 0:16.0 | same |

**Songs from Ali's own reels.** They are commercial songs. They are not in this skill, and it gives no right to use them. Find the song in Instagram's or TikTok's own music picker when you
post (business accounts often can't use it), or use a file you have the rights to: `--music FILE --drop SECONDS`.

| Song | Artist | Kicks in at | Reel |
|---|---|---|---|
| The Less I Know The Better (instrumental) | Tame Impala | 0:09.6 | competitor ads |
| Not Like Us (instrumental) | Kendrick Lamar | 0:07.2 | talking AI avatar, AI avatar for business owners |
| Righteous | Mo Beats | 0:23.5 | which Claude model for which job |
| Every Living Breathing Moment | not known, the file has no artist name | builds slowly | Google Trends |

## Sounds

The template itself has no sound effects. Add them only when they help: `click` or `enter` on a word that matters, `air` or `air2` when a picture comes in, `typing` when something is typed.
About one a second at most, never the same one twice in a row. The script puts all of them on one very low level, 23 dB under the voice, so none of them pokes the ear. No booms, pops or dings.

| Name | Sound | Made by | Licence |
|---|---|---|---|
| `click` | [Click Tick](https://freesound.org/people/malle99/sounds/384187/) | malle99 | CC0 |
| `enter` | [Interface Sounds, click 001](https://kenney.nl/assets/interface-sounds) | Kenney | CC0 |
| `air` | [Whoosh](https://freesound.org/people/qubodup/sounds/60013/) | qubodup | CC0 |
| `air2` | [Fast simple chop 5](https://freesound.org/people/dave.des/sounds/127197/) | dave.des | CC0 |
| `typing` | [Keyboard typing](https://freesound.org/people/Breviceps/sounds/447909/) | Breviceps | CC0 |

Ali's reels use his own `click.mp3`, `enter_sound.mp3`, `woosh_1.mp3`, `woosh_2.mp3` and `typing.mp3`. We don't know who made those files, so they are not here. The five above are free sounds that do the same jobs.

## The skills behind Ali's talking videos

This skill works alone. These are the skills his own videos use, for anyone who wants more. The ones with a link are in
[the same repo](https://github.com/furqan4545/VideoEditing/tree/main/.agents/skills). They are built for his Mac and most need that repo's `setup.sh`.

| Job | Skill | Here? |
|---|---|---|
| Write the script: hook, open question, payoff, one ask | `reel-script` | no, his private skill. Short version below |
| Cut the tries and the pauses | [`talkinghead_yap_v1`](https://github.com/furqan4545/VideoEditing/tree/main/.agents/skills/talkinghead_yap_v1) | yes, built in |
| Studio voice: AI room echo removal, matched to his own AI voice | [`voicestudio`](https://github.com/furqan4545/VideoEditing/tree/main/.agents/skills/voicestudio) | a simpler clean-up is built in. It does not remove a strong room echo |
| Time of every word | [`tiktok-caption`](https://github.com/furqan4545/VideoEditing/tree/main/.agents/skills/tiktok-caption) | yes, built in |
| The template on his Mac | [`talkinghead-template-wants-and-needs`](https://github.com/furqan4545/VideoEditing/tree/main/.agents/skills/talkinghead-template-wants-and-needs) | yes, this is its public version |
| Find where a song builds and kicks in, check the mix | [`earshot`](https://github.com/furqan4545/VideoEditing/tree/main/.agents/skills/earshot) ([source](https://github.com/Leonxlnx/earshot)) | the times above came from it and from measuring |
| Start a song on its build | [`music-intro`](https://github.com/furqan4545/VideoEditing/tree/main/.agents/skills/music-intro) | a simple version is built in (`--land`) |
| Free sounds and music | [`sound-effects`](https://github.com/furqan4545/VideoEditing/tree/main/.agents/skills/sound-effects) ([source](https://github.com/Barty-Bart/motion-graphics)) | five sounds and two songs |
| Watch a reel you want to learn from | [`video-watch`](https://github.com/furqan4545/VideoEditing/tree/main/.agents/skills/video-watch) | no |
| Check the caption of the post | `ig-caption` ([source](https://github.com/Jakeschincariol/instagram-agent-skill)) | no |

**A short script check:** the first line is about the viewer and raises a question. The answer waits until the last third. One idea per line, words a ten-year-old knows, one real example with
one number. One ask, at the end. 60 to 90 seconds is about 170 to 250 words.

## Filming

Upright phone on a tripod at eye height, sitting, phone about 1.5 to 2 times further away than a selfie, wall above the head, chest and hands in the picture. Quiet room. A head that is too
big cannot be made smaller later: the script then keeps the eye line and moves the captions down under the chin.

## Credits

Template idea: Robert McKeaveney (@robertmckeaveney). Face finder: YuNet by Shiqi Yu, MIT (`assets/`). Font: TikTok Sans, SIL Open Font License (`fonts/OFL.txt`). Speech to text: OpenAI Whisper
through faster-whisper. Skill by Ali.
