---
name: explainer-stage
description: THE standard for explainer videos (approved 27 Dec 2026 on the Shopify film - "this is perfect quality, I love this quality, we need to keep this gold standard for explainer videos"). Use it whenever a vertical video explains, teaches, recommends, compares, sells or comments on something, from a voice note, a script or a topic - reel, short, TikTok, faceless explainer, SEO tip, tool demo, business idea - unless another style is named. One moving stage without cuts - real logos, real pages that are typed into and pressed, 3D icons and people, tags, cards - on which something lands every quarter to half second on the word, with a soft sound on every movement, light music and the cloned studio voice. Never stock clips of people, never slow full-screen pages, never a shaky camera. Ships through the Yappy.mov studio on this Mac - engine, about 1,600 icons, sounds, checks, the approved film as a worked example, and one command line from voice to finished film.
---

# The moving stage

You direct the whole film yourself, from the first second to the last, the way the approved one was made. There is no template to
fill in and no other Claude to hand parts to.

Everything lives in the studio, so there is only one version of it:

```bash
S=~/Projects/yapperboard/studio
```

On another Mac: it is the `studio` folder of [yappy-mov](https://github.com/furqan4545/yappy-mov) (open source). Set `S` to it.

**Read these first, all of it, every time:**
1. `$S/kit/styles/real.md` : how the look works, every call, the rhythm in numbers, what went wrong before.
2. `$S/kit/stage/example/film.json` and `act1.js` to `act6.js` : the approved film. Learn how it thinks, never copy its pictures.
   Finished: `~/Projects/yapperboard/samples/shopify-moving-stage-full.mp4`.

## The way

```bash
node $S/dev/stage.ts new film voice.m4a "#14804f"      # voice in, every word with its second out; the colour of the ground
node $S/dev/stage.ts get film wants.json               # real pages (typed into, pressed, scrolled), Google's start page, logos, faces
node $S/dev/stage.ts icons "hot dog" "shopping cart"   # exact names of 3D icons
# write film/video/acts/lines.txt and film/video/acts/act1.js, act2.js ...
node $S/dev/stage.ts build film                        # puts it together, says in words what is wrong and when nothing happens
node $S/dev/stage.ts look film look.jpg 0.2 0.6 1.1    # up to 16 moments side by side; look at the picture with Read
node $S/dev/stage.ts render film out.mp4 hopeful       # sounds, music, picture, at 1.15x; measures how much of it stands still
```

1. **The voice.** The script in the user's words, spoken by the user's cloned voice with the `voicestudio` skill (profile "Ali",
   style tags in English like `[confident]`), unless they gave a finished voice. `reel-script` first when there is no script yet.
2. **The real things.** `wants.json` is a list of `{ id, kind, what, url, steps, show }` (`wantSchema` in `$S/src/pipeline/plan.ts`;
   kinds: page, google, logo, person). Look at every picture it brings. Never open Google's result pages, never sign up anywhere.
   A page that is used needs one step for each thing that is typed or pressed. Watch out for prices in won, cookie bars and adverts.
3. **The cast.** What stays from the first to the last second? Who is in it, always with the same face? What does every sentence do?
4. **The acts**, 9 to 14 seconds each. First line: `// 11.3 to 24.9`. Build after each one, look at 12 to 16 moments close together, fix, go on.
   Direct in the time of the voice as it was spoken: `render` plays everything 1.15 times faster (the user's default since 27 Dec 2026).
5. **The check.** `build` has to end with "Nothing wrong". `render` has to say about 2 % still, 6 % at the very most.
6. **Send it.** A film over 30 MB doesn't reach the phone: make a second copy with
   `ffmpeg -i out.mp4 -c:v libx264 -crf 21 -maxrate 3000k -bufsize 6000k -pix_fmt yuv420p -c:a copy -movflags +faststart phone.mp4`.
   Send the finished film at once. Only fix what the user names.

## What the user said, so it never happens again

- "Real icons, real logos, real people, real videos. Don't just make an animated video without real assets."
- "why always bottom half is free and you are plotting everything in just upper top side, not using full vertical screen": the picture is filled from the upper
  to the lower edge and the words stand in front of it. See "The picture is tall" in `real.md`; `build` lists every quarter that stays empty.
- "B-roll of people doesn't make sense. So much close-up. So boring and so slow. It gets boring on every scene."
- "Things should keep moving. We need to keep things engaging."
- "The cuts are so jarring and the camera is moving so fast and shaky." So: no cuts, a calm camera, all movement comes from the objects.
- Facts, numbers and names only from the script. A claim that is shown as proof (who links to whom, what a tool answers) is checked first.

The engine is own code and may be used for anything. The licences of icons (MIT), sounds, music and fonts lie next to the files.
Notes from the phone go through the same guide and the same example (`$S/src/pipeline/stage/direct.ts`), so a lesson belongs into
`real.md`, not here.
