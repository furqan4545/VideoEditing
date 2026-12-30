---
name: tiktok-caption
description: Ali's "TikTok caption" - the caption look of reel 59 (avoid AI detection), approved 9 Dec 2026 ("now save this caption style, whenever i say tiktok caption, you are suppose to write and like this"). Big white Montserrat ExtraBold capitals with a soft shadow and no box, a short phrase stacked on 1-3 lines where EVERY line is scaled to the same 650 px width (so short lines come out huge), centred low on y 1440, each word appearing from grey to white as it is said. Use it whenever Ali says "tiktok caption", "tiktok captions", "TikTok-style captions" or "captions like reel 59", both for how to WRITE the caption lines and for drawing them. Ships one JavaScript file for any HTML film (pixel-identical to reel 59), a word-timing script and a script that burns the captions onto a finished video.
---

# TikTok caption

The caption Ali approved on reel 59 (9 Dec 2026). It copies the creator captions of the TikTok reference reel
(`downloads/reel59/ref/crop_cap_*.png`), measured frame by frame. **Copy it exactly; do not restyle it.**
`tiktok_caption.js` renders it pixel for pixel like reel 59 (checked on 22 times across the whole reel: 0 differing pixels).

## The look (exact numbers, 1080 x 1920 frame)

| | |
|---|---|
| Font | Montserrat (variable, `fonts/MontserratVF.ttf`), **weight 800**, UPPERCASE, letter-spacing 0, line-height 1 |
| Colour | white `#fff`, text-shadow `0 3px 7px rgba(0,0,0,.55), 0 0 2px rgba(0,0,0,.35)`. No box, no plate, no outline |
| Chunk | one short phrase on **1-3 stacked lines** |
| Line size | **every line is scaled so its width is exactly 650 px**: font-size = 650 / (its width at 100 px) x 100, clamped **30-92 px**. A short line comes out huge, a long one small |
| Place | lines **left-aligned at x 215** (540 - 325), so they run x 215-865 |
| Block | centred on **y 1440**: each line counts its cap height (.70 em), **24 px** from one baseline to the next line's cap top; line top = baseline - size x .968 |
| Words | hidden until said; each word appears **0.04 s before** it is spoken and goes from **opacity .36 to 1 over 0.2 s** (cubicOut) |
| Timing | a chunk shows from its first word (t0 - 0.04 s) until the next chunk starts; the last one stays **0.6 s** after its last word |
| Motion | none beyond the word fade. No pop, no bounce, no slide, no colour word, no emoji |

Typical sizes from reel 59: an 8-12 letter line 80-92 px, 15-20 letters 55-70 px, 22-30 letters 34-48 px.

## HOW TO WRITE THE LINES (this is what "write it like this" means)

The caption text is part of the edit, written by hand like a TikTok creator would, not dumped from the transcript.

1. **One chunk = one short phrase** (about 4-11 words), the way he says it. A new chunk starts where the thought turns.
2. **Stack it on 2-3 lines of 1-4 words** (a 1-line chunk only for a very short line). **Break where you would breathe**:
   after a comma, before "from", "on", "by", "and", never in the middle of a name or a number.
3. **Put the punch word alone or on the shortest line.** Every line is stretched to the same width, so the shortest line
   comes out biggest: `it was able to identify / from 61,000 / writing examples.` makes "FROM 61,000" huge;
   `Every one of / those patterns / is gone.` makes "IS GONE." huge.
4. Keep every line **24 characters or fewer** (never past ~30: it shrinks to 30 px and runs past x 865). Short lines are
   the point of this look.
5. **Keep the punctuation** (commas, full stops, question marks, apostrophes): it shows.
6. **Numbers as digits with commas** (`61,000`, `2%`, `$0`), **names spelled right** (Guillaume Meyer, GitHub, Claude).
   If the shown words differ from the spoken ones, write `{spoken|shown}`: `Comment {human|“HUMAN”} / and I'll send you / all three links.`
7. Every spoken word appears in a chunk, in order. Do not skip or paraphrase words (the times map word by word).

### Worked example: reel 59 (18 script lines, 22 chunks, one chunk per line, `/` = new stacked line)

Also in `reference/reel59_captions.txt` (ready to feed to `timing.py`):

```text
This is how I / avoid AI detection / in my blogs.
First, you want the / Claude watermark remover / skill from GitHub.
The highest rated one / is by Guillaume Meyer.
Tell Claude to download / that skill and use it whenever / it does any writing.
Second, you wanna use / an AI humanizer skill.
You can either use the / highest rated one on GitHub,
which is / the Blader skill,
or create your own / skill based on / this paper by Google.
It discusses / all the AI patterns
it was able to identify / from 61,000 / writing examples.
Tell your AI to analyze / all the patterns / discussed in this paper
and then have it / create a skill
to remove all those / AI patterns from / all future writing.
And then have it use / that skill for any / writing you do.
Here's what / that looks like.
Claude wrote / this blog post.
See all the / AI patterns?
Now run both skills / on the same post.
Every one of / those patterns / is gone.
That's it. / Super easy.
Don't get caught by / misguided AI / detection people.
Comment {human|“HUMAN”} / and I'll send you / all three links.
```

(Script lines 6, 8, 10 and 13 were split into two chunks each. "that skill and use it whenever" at 30 letters is the
longest line reel 59 got away with; aim shorter.)

## Word times

```bash
~/.local/share/onetake/.venv/bin/python .agents/skills/tiktok-caption/scripts/timing.py VOICE.wav SCRIPT.txt chunks.json --prompt "Guillaume Meyer, GitHub, Claude, Blader"
~/.local/share/onetake/.venv/bin/python .agents/skills/tiktok-caption/scripts/timing.py - SCRIPT.txt chunks.json --words WORDS.json   # reuse a transcript, no Whisper
```

- `SCRIPT.txt`: the lines written as above (one chunk per line, `/` stacks, `{spoken|shown}`, blank lines ignored).
- Time the **finished** voice track: after the studio finish (`voicestudio/scripts/studio_voice.sh IN OUT --mic` for his own
  mic takes), the 1.10x speed change and the pause cuts. Times from an earlier version of the voice will be off.
- One Whisper medium.en pass (faster-whisper, int8, cpu). Run one Whisper at a time, never next to another heavy model.
  `--prompt` gives it the names. `--words` takes `[{w, t0, t1}, ...]` (or `{"words": [...]}`) and skips Whisper.
- The heard words are mapped onto the script's spelling letter by letter (difflib, as reel 59's `make_timing.py`), so the
  caption keeps the script's spelling even where Whisper mishears. Check the `NOT HEARD` list it prints: those times are
  filled in from the neighbours. Fix wording in SCRIPT.txt, never by editing times.
- Output: `{"chunks": [{t0, t1, text, lines: [[{s, t0}, ...], ...]}, ...], "words": [{chunk, w, t0, t1}, ...]}`.

## Use it in an HTML film (onetake, paper3d, film3d, HyperFrames, any page with a `__seek(t)`)

Copy `tiktok_caption.js` and `fonts/` next to the composition.

```html
<script src="tiktok_caption.js"></script>
<script>
  TikTokCaption.mount(overlayElement, { font: 'fonts/MontserratVF.ttf' });  // positioned element covering the 1080 x 1920 frame
  window.__ready = TikTokCaption.ready.then(() => TikTokCaption.build(CHUNKS.chunks));  // build AFTER the font loads (it measures)
  // every frame, inside __seek(t):
  TikTokCaption.draw(t);                         // { hidden: true } to hide, { opacity } to fade the whole caption
</script>
```

- `build(chunks, { cy, width })`: `chunks` is timing.py's `chunks` (or reel 59's `TIMING.chunks`). Defaults are reel 59's
  (cy 1440, width 650); change them only when the layout forces it.
- `draw(t)` is a pure function of t (no random, no clock): safe to call twice, in any order, under onetake's shutter.
- `mount` options: `font` (URL of the font file, relative to the page; `null` if the page already declares the family),
  `family`, `z` (default 9). A font that arrives after `build` triggers a re-layout on the next `draw`.
- `bounds()` gives the y range any caption can paint (reel 59: y 1285-1606); `key(t)` changes exactly when the picture does.

Preview: open `demo.html?t=1.2` (the reel 59 hook chunk over a dark picture).

## Burn it onto a finished video

```bash
~/.local/share/onetake/.venv/bin/python .agents/skills/tiktok-caption/scripts/burn.py IN.mp4 chunks.json OUT.mp4 [--y 1440] [--width 650]
```

Draws the captions with the same `tiktok_caption.js` in headless Chromium (transparent screenshots of the caption band
only) and overlays them with ffmpeg. Every video frame inside a word fade gets its own image, a still caption is drawn
once. Scaled to the input width (1080 = 1:1). libx264 -crf 17, yuv420p; fps, frame count, duration and colour tags kept;
the sound is copied untouched. Takes timing.py's JSON, a bare chunk list or a film's `timing.js`. HDR footage: tone-map
to SDR first (avconvert).

## Layout rules

- Keep the caption band (**y ~1285-1606**, `bounds()` gives the exact range) clear of every other on-screen text, card and
  meme. Reel 59 put its explainer card at y 505-1305, above the band.
- Everything stays inside the IG safe area **x 100-980**: lines run x 215-865 at 650 px; only a line over ~30 letters
  (clamped at 30 px) runs wider.
- On his talking take the band sits on his chest, under the chin; if it covers his mouth or hands, move it with `cy`
  / `--y` (never restyle).

## Optional companion: the TikTok "Classic" title box (only when Ali asks)

Reel 59 paired the captions with a TikTok "Classic" title at the top: TikTok Sans 600, 76 px, black, on one merged white
box (a wide line over a narrow line with concave fillets, y 274-477). Its `drawTitle()` is copied verbatim into
`reference/reel59_title.js` with what the page needs. Not part of the caption; use it only when asked.

## Font licence

`fonts/MontserratVF.ttf` is Montserrat (Copyright 2011 The Montserrat Project Authors), SIL Open Font License 1.1
(checked in the font's name table). The licence travels with it in `fonts/OFL.txt`; it may be committed and shipped
with films, not sold on its own.

## When not to use it

Other caption looks stay where they belong: `simple-storytell-caption` (quiet black captions for story films),
reel-edit's serif word-lit captions, the handwriting captions of `talkinghead_yap_v1`. Use this one when Ali names it
("tiktok caption", "captions like reel 59").
