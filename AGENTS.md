# VideoEditing

Workspace for finding, downloading, watching and editing videos with AI agents
(Claude Code, Codex and any other harness that reads `AGENTS.md`).

## Skills

Every skill lives in `.agents/skills/<skill-name>/SKILL.md`.
`.claude/skills` is a link to that same folder, so Claude Code and Codex share one copy.

| Skill | What it does |
|---|---|
| `agent-reach` | Search and read YouTube (video info, subtitles, transcripts), GitHub, web pages and more. Command: `agent-reach` |
| `video-watch` | Download a video (any yt-dlp site) or take a local file, then grab frames + timestamped subtitles so you can watch it. Script: `.agents/skills/video-watch/scripts/watch.py` |
| `match-cut` | Cut photos or footage on the approved opening shutter, looped at 10 clicks per second. One picture per click, fixed framing and radial blur in all four corners. Photo edits default to 10 seconds. Use `--shutter-speed 0.5` for half speed or `2` for double. Run `.agents/skills/match-cut/scripts/match-cut`. |
| `slowmo_matchcut` | Match Cut V2. Recreate the 10.067-second Wasted loop with the original hook, moving portraits, a flash freeze, silhouette flicker, optical-flow slow motion and a cyan hold. Run `.agents/skills/slowmo_matchcut/scripts/slowmo-matchcut`. |
| `earshot` | Hear sound you can't: describe, match, find moments, check sync to picture, critique a film's audio, make sound effects. Command: `earshot` |
| `real-sound` | Full soundtrack process for a video from real licensed recordings: cue list, sourcing, mix, QA, mastering, credits, mux. Uses earshot. |
| `voicestudio` | Local voiceovers with emotion (VoxCPM2, or Fish Audio Drama 3 with inline tags like `[laughs]`, `<whisper>`), voice cloning and design, transcription and dubbing in 600+ languages (OmniVoice). Talks to the VoiceStudio app at `localhost:3900` (REST or MCP). Every new generated audio of Ali's voice follows his standard workflow: `.agents/skills/voicestudio/scripts/make_voice.py SCRIPT.txt OUT_DIR` (Drama 3 clone, 4 takes, word check, studio finish via `studio_voice.sh`, then earshot emotion check). Every raw mic take of his gets `studio_voice.sh IN OUT --mic` before any edit. Personal use only. |
| `sound-effects` | Quick measured sound pass for a motion-graphics video: cue list, beat grid checked against the kicks, one real CC0 sound per cue from a bundled 110-sound kit, mix to -16 LUFS, swap report and credits. From [Barty-Bart/motion-graphics](https://github.com/Barty-Bart/motion-graphics). Script: `.agents/skills/sound-effects/scripts/sound_pass.py` |
| `real-sfx` | Sound design with real recordings from your own sound libraries: finds the moments (cue list, synth script, HyperFrames timeline, screen recording or the picture), places each sound on the frame at the original level, swaps out synthesized sound instead of doubling it, keeps music and voice, returns MP4 + SFX track + critique. Libraries: `sound-effects`' CC0 recordings + uisfx; add your own with `scripts/setup.py add-library`. By Clipwing. |
| `onetake` | Short product launch films, teasers and feature demos (10–60 s) as one continuous take: one HTML composition on a library of measured moves, rendered with real motion blur (1080p30 drafts, 4K60 finals) and checked by an oracle that fails a slideshow. From [feitangyuan/onetake](https://github.com/feitangyuan/onetake). **Noncommercial use only** (PolyForm Noncommercial). |
| `hyperframes` | Edit and make videos as HTML rendered to MP4 with [HyperFrames](https://github.com/heygen-com/hyperframes) (HeyGen, Apache-2.0): launch films, explainers, captions, overlays, charts, title cards, edits on your own footage. Four skills from tag v0.10.7: `hyperframes` (read first), `hyperframes-cli`, `hyperframes-registry` (about 450 ready-made blocks), `media-use` (music, SFX, voice, grades). CLI: `npx hyperframes`. Usage telemetry is turned off by `setup.sh`. |
| `sfx-cloud` | The main sound library, in a private Cloudflare R2 bucket (`sfx-r2:soundeffects`): Sonniss GDC 2024 + 2026 (real recordings) plus the earshot, CC0 and uisfx sets and `ali-own` (the user's own effects from `MY VIDEO EDITING STUFF/Ali_BG_MUSIC`: cinematic booms, whooshes, click, heartbeat, plus an IShowSpeed meme pack), every sound described (catalog + sidecar JSON). Use it while editing: `sfx-cloud search WORDS` prints a ready path per hit (mounts `~/Music/SFX/cloud` read-only, sounds download on first use, 10 GB cache), `sfx-cloud path ID`; `real-sfx` picks from it; add new packs with `sfx-cloud ingest`. |
| `music-intro` | Start background music naturally instead of fading it in: about 1 s of lead-in that swells into the song's first beat, landing on a time you choose in the video. Styles: reversed end cut, stem cut (demucs), riser + deep whoosh + mid whoosh (kits from `sfx-cloud`, rotate with `--kit`), filter open, and a plain fade for A/B. Finds the drop itself and writes `compare.wav`. `--video` mixes the music under the voice with ducking. From @iam_ar_un's reel. Command: `music-intro SONG --out DIR [--style riser --hit 3.4 --at 38.8 --video cut.mp4]` |
| `reel-edit` | Ali's reel style, from phone takes to the Instagram description: hook on camera, takes cut tight (no gap over 0.5 s), always-on subtle zoom, whips, punch-ins, tool panels and hand zoom-throughs hiding every take change, serif word-lit captions, STOP/START cards, demo voices made in the tool, music cut to the words, one-level real SFX, -14 LUFS. Reel 4 is the template; reel 3 (with the cartoon) is an example. Scripts: `new_reel.sh`, `check_pieces.sh`, `verify.py` in `.agents/skills/reel-edit/scripts/` |
| `text-behind` | Big title text behind the speaker for ~2 s (editorial look: tall condensed serif, red/white, background dimmed). The person matte comes from Apple's Vision framework (built into macOS, no model download). Works on a finished video or an onetake take's frame folder. Script: `.agents/skills/text-behind/scripts/textbehind.py` |
| `film3d` | **The default for every 3D film** (Ali, 1 Dec 2026, reel 53 v2: "THIS IS FUCKING AWESOME, next time this is how we are supposed to design 3d films"). Dark cinematic film with real downloaded 3D models, real rigged 3D people (body motion, hands that touch things, crowds), a fast camera that never rests, blended joins instead of cuts, and no on-screen words except captions and real screens. Ships the three.js film engine, shared laptops / logos / lights, the asset library script (`scripts/assets.py`: Objaverse, Microsoft Rocketbox, Poly Haven, all free, into `~/Movies/film3d-assets`), caption placement, checks and the fast GPU renderer (90 s final in about 3 min). Start: `.agents/skills/film3d/scripts/new_film.sh downloads/reelN/film`. Reel 53's 13 scenes are the worked example. Needs `onetake`. |
| `film-relight` | Ali's "late night film" (1 Jan 2027, "i love it"): one real clip from a camera that stands still, relit on this Mac from day to a rainy night with no AI video generator and no credits. Sunset outside his window, lights across the street, rain on the glass, the laptop as the light on his face, headlights, lightning, then dark. Slow push in with real depth, focus blur, grain and cinema bars; wide and tall versions; real rain and thunder, music landing on the lightning. **Use it when he wants a clip of himself "cinematic" or "film worthy".** Start: `.agents/skills/film-relight/scripts/new_film.sh ~/Movies/NAME CLIP.mov START 530`, places in `scene.json`, then `tools/finish.sh`. |
| `paper3d` | **Only when Ali asks for the white-paper look** (3D films use `film3d`). 3D explainer films on white paper in one continuous take (how-it-works reels, "like reel 15"): a three.js world rendered with real motion blur by its fast GPU renderer (`tools/render_gpu.py`: reel 15 in 4 min instead of 18), a camera that dives from the whole scene into the device and back, a library of ready 3D models (full-body person, shop gates, security tag, field lines, bag, checkout, jeans, washing machine and more), the simple story tell captions, a thumbnail scene and reel 15 as the worked example. Rules inside: people full body, object whole first then zoom in, short close-ups, no on-screen footnotes, voice on top; plus the cinematic rules from reel 40 (approved: real photo from frame 0, wrapped paper, joins through watch glass, cut-open hand then inside, fill 9:16, semibold captions placed by `capplan.py`, frame audit) with reel 40 in `examples/reel40/`. Script: `.agents/skills/paper3d/scripts/new_film.sh` |
| `simple-storytell-caption` | Ali's "simple story tell caption": the plain black captions of reel 15 (a few words at a time near the top, SF medium, spoken words near-black and coming words grey, no bold, no movement; white over footage). One JS file for any HTML film and `scripts/burn.py` to burn them onto a finished video. Default captions of `paper3d`. |
| `tiktok-caption` | Ali's "TikTok caption" (reel 59, approved 9 Dec 2026): big white Montserrat 800 capitals, soft shadow, no box, a short phrase stacked on 1-3 lines each scaled to 650 px wide, centred on y 1440, words fade in grey to white as said. Use it whenever he says "tiktok caption", for how to write the lines and to draw them. `tiktok_caption.js` for HTML films (pixel-identical to reel 59), `scripts/timing.py` for word times, `scripts/burn.py` to burn onto a finished video. |
| `html-canvas-animation` | The "html canvas animation skill": Ali's clean 2D white-paper cinematic movie (reel 16 loading bar, reel 17 Instagram likes). One HTML canvas, every frame a function of time, one camera that whips, dives and pulls out over a paper desk, premium black-and-white components with soft shadows, hidden joins instead of cuts, his footage as a photo card, reel 13 captions, 0.2 s after every sentence, rendered with motion blur by `tools/render_fast.py` (onetake's frames bit for bit: reel 17 in 3 min instead of 16.5). Start: `.agents/skills/html-canvas-animation/scripts/new_film.sh downloads/reelN/full`. Reel 17 is the worked example. Needs `onetake`. |
| `talk-and-point` | Ali's "talk and point" reel (reel 31, "awesome editing style"): his talking take full frame ↔ animation scenes on white paper, every change a motion-blurred whip; his fingertip tracked with Apple Vision so the button or card appears where he points and flips when he taps; subtle zoom + sudden punch-ins; real posts piled behind his head; grey BEFORE that snaps to colour on "Now"; the tool's real UI rebuilt on paper. Built on `html-canvas-animation`. Start: `.agents/skills/talk-and-point/scripts/new_reel.sh downloads/reelN/full`. Reel 31 is the worked example. |
| `talkinghead_yap_v1` | Ali's talking-head reel format from reel 50 ("the editing is banger"): one talking take (landscape or vertical) becomes a creator-style vertical reel. He sits low with free wall above, his handwriting captions on his chest, big cream words over and behind his head, real screenshots and pages popping round him, black and paper collage scenes with his small window, morphs instead of jump cuts, studio-finished voice, his click / enter sounds at one very low level. Use it when he names it. Start: `.agents/skills/talkinghead_yap_v1/scripts/new_reel.sh downloads/reelN/full TAKE.MOV`. Reel 50 is the worked example. Needs `onetake` and `voicestudio`. |
| `talkinghead-template-wants-and-needs` | **The default for every talking-head video** (Ali, 31 Dec 2026: "so we dont change template"). Robert McKeaveney's screen template, measured to the pixel: eyes on y 668, 1-3 lowercase words at a time in white Proxima Nova with a black outline right under the chin, pictures only above the head or under the words, nothing at the edges, under the buttons or on the description. Ships fixed numbers (`template.json`), the caption maker, face-tracked framing, a fast renderer and a check picture with the template on top. A take filmed too close keeps the same captions and gets its own places. Start: `.agents/skills/talkinghead-template-wants-and-needs/scripts/new_edit.sh downloads/NAME TAKE.MOV`. Needs `talkinghead_yap_v1`, `voicestudio` and `tiktok-caption`. |
| `talking-head-editor` | **The public version for viewers** (1 Jan 2027, for the "comment EDIT" stitch reel). The same screen template as one script that needs only uv and ffmpeg: cuts tries and pauses, cleans the voice, captions, pictures, free music and sounds by name, and a list of the songs, sounds and skills behind Ali's talking videos. **Never for Ali's own videos**: those use `talkinghead-template-wants-and-needs`. Install steps in its `README.md`. |
| `funky-edit` | Ali's "funky edit" (reel 33, the Kubai icons reel): a faceless reel in a dark voxel room at night with a voxel host and the Claude block, every spoken word on screen as big moving type, whips inside a room and pixel-block wipes between rooms, the mechanism as a 3D drawing that swings round and comes apart, real screenshots and a recorded demo card (before / after), silent dog and cat meme stickers on the funny words, the Dr.pimp voice with a bro-style script, low music cut to the words and light real effects at one level (16 dB under the voice). Built on `paper3d`, rendered by its fast GPU renderer. Start: `.agents/skills/funky-edit/scripts/new_reel.sh downloads/reelN/full`. Reel 33 is the worked example. |
| `insta_zoom_pw_story` | **Only when Ali asks for it by name; never the default story shape.** A script pattern from Hari Ganesh's "AI hears your password from your keyboard" reel: impossible-sounding claim → proof with one name and one number → "how it works and how you'd build one" → a thing the viewer knows → one tiny question (E key against R key) → four drawn steps → the name at the midpoint → why → build recipe → honest catch → close. Beat sheet with word limits, topic test, picture rules, the reference reel's breakdown, an example script. Checker: `.agents/skills/insta_zoom_pw_story/scripts/check_story.py script.md` |
| `no-cut-edit` | **The default style for every edit of Ali's own video** (since 24 Nov 2026), unless he names another style. Built from two charles.zhengg reels (GPS / quasar, "How does sand think?"). One continuous take with no cuts and no transitions. Zoom OUT for the bigger picture, keep zooming IN while explaining, teach inside a dark cinematic 3D world. The voice calls each zoom ("Let's zoom in. Further."), with scale labels on screen. His face is home base: his room, with the same 3D object floating above his shoulder. He comes back at each new question; joins are pull-backs, push-ins, lean-ins or screen dives. The ending recaps the chain and lands on the opening frame. Built on `paper3d` with `kit/cine-dark.js`, rendered by its fast GPU renderer. Breakdown: `.agents/skills/no-cut-edit/references/breakdown.md`. |
| `motion-design` | Short brand / SaaS / app motion ads (8–20 s) as code, rendered to 4K: a guided chat flow (brief → assets → ending → numbered storyboard → build + stills review → render → sound), real logo and screenshots as UI flying through 3D space, every shot transforming into the next. Say "start motion design". Not for edits of Ali's own footage. On this Mac: set `CHROME` to Playwright's Chromium and use onetake's Python (see the note at the top of its `SKILL.md`). Scripts: `.agents/skills/motion-design/scripts/` |
| `opening-hooks` | **Loaded with every video script** (his rule, 1 Jan 2027). The bank of fill-in-the-blank opening hooks Ali picked (76 lines in 7 groups: hot takes, only you'd get it, explain it, how-to, recommendations and rankings, habits, curiosity openers), a table from the kind of video to the lines that fit it, and the gates a filled line must pass (cat video test, opens a question, true, provable on screen). The script shows the winner and two more to test. His own hook or a reference's hook always wins over it. From lana.k.social's "100 hooks" reel. |
| `app-launch` | Write app launch scripts that explain why to care, expose the familiar workaround, show the real product and result, and give viewers the exact steps to try it. |
| `claude-story-audit` | **Use it whenever Ali asks to analyze his videos / reels** (why some did better, why one flopped, what to change in scripts). Compares winners with losers on one account by outlier score, runs seven script checks, hunts near-twin pairs, reports one finding with counts and a swap list. Made for Sandcastles (not connected); the note at the top of its `SKILL.md` says how to run it on Instagram Insights numbers and the scripts in `downloads/`. |
| `video-brief` | Plan a coded motion video in `VIDEO.md` with detailed, general, or delegated direction and optional style frames. |
| `slop-video-patterns` | Apply a shared checklist for framing, typography, transitions, motion, and sound while planning, building, and reviewing. |
| `video-build` | Build the approved brief as a seekable HTML composition and check measurements in the browser. |
| `video-review` | Play and scrub the composition, check a per-second contact sheet, send timestamped notes by scene, and render after approval. |

For this workflow, send small copy, size, color, and within-beat timing fixes to the workspace `video-fixer` agent. Claude Code loads it from `.claude/agents/` and Codex loads it from `.codex/agents/`.

## Saved voices

- **Dr.pimp voice** (also “Dr.pimp”, “Dr pimp voice” or “Dr Pimp”): the approved clean young male narrator from the VLC + Kakao design reel. When the user asks for this voice, read [its reuse instructions](downloads/voices/dr-pimp/README.md) and use the saved reference and settings in that folder. VoiceStudio profile `71a38679` is named **Dr.pimp voice**; engine **VoxCPM2**. Preserve this identity; do not design a replacement. The folder includes the original clean reference, an approved delivery preview, settings, and a portable profile bundle. Media stays local in ignored `downloads/`.

- **Grumpy Coach voice** (also "the coach voice", "voice 4410"): a 40-year-old teacher, deep, warm, slightly soft and
  husky, a hint of grumpiness, with range from a curious hush to loud hype and a real laugh. Approved 25 Nov 2026. Read
  [its README](downloads/voices/grumpy-coach/README.md); VoiceStudio profile `27e7671d`, engine **VoxCPM2**, one line per call
  with its own direction. First use: the "this design tool will change your life" hook, mixed on Thunderstruck
  (`downloads/voices/grumpy-coach/mix/mix_hook.py`).

## Sound effects library

The big library (Sonniss GDC bundles, real recordings) is in Cloudflare R2, not on this Mac: use the `sfx-cloud`
skill (`sfx-cloud search ...`, `sfx-cloud mount`). Sonniss licence: media production only, no redistribution, no AI
training, so the bucket stays private. The R2 token is entered once per Mac by the user: `./scripts/r2-connect.sh`.

All 252 earshot sound effects (whooshes, hits, risers, pops, clicks, drips, bells, keys and more) are rendered as WAVs
in `~/Music/SFX/earshot/<category>/<member>.wav`, listed in `~/Music/SFX/earshot/INDEX.md`. It lives outside this repo
on purpose (media never goes in git). New takes with a set length, peak time or pitch: `earshot sfx render ID -o x.wav`.

## Adding a skill

1. Put it in `.agents/skills/<name>/`, never directly in `.claude/skills`.
2. If it needs a tool installed, add that install step to `setup.sh`.
3. Add a row to the table above.
4. Run `./setup.sh` so the skill also works outside this folder.

## Asset catalog (read before choosing footage)

Every media folder of Ali's has saved metadata in `downloads/asset-catalog/<folder name>/`: per-clip format,
iCloud state, face data every 0.25 s (eye positions, face size, head angle, gaze, eyes open, hands near face),
contact sheets and hand-written notes on what happens in each clip, good moments and what to exclude.
Read it instead of watching clips again: `python3 scripts/asset_catalog/catalog.py show "<folder>" [NAME]`
and `... moments "<folder>" --sep 0.125` (close-ups that fit a template crop). After new files arrive run
`~/.local/share/onetake/.venv/bin/python scripts/asset_catalog/catalog.py update "<folder>"` (only new or changed
files are scanned; `--fetch` downloads iCloud-only ones first). Whenever you watch a clip, add what you learned
to that folder's `notes.json`. See [downloads/asset-catalog/README.md](downloads/asset-catalog/README.md).

## Rules

- **The opening hook of every video comes from `opening-hooks`** (his rule, 1 Jan 2027). Whenever Ali asks for a script, read
  `.agents/skills/opening-hooks/SKILL.md`, go through the whole bank, and use the line that fits this video best. Skip it only when he
  gave the hook himself or sent a reference to remake.
- **Talking-head videos: `talkinghead-template-wants-and-needs`, always the same template** (his rule, 31 Dec 2026). When the video is Ali talking
  to the camera and he names no other style, use its captions, eye line and picture places exactly. Never restyle or move them for one video.
- **Default for every other edit: `no-cut-edit`.** When Ali gives his video, takes or a topic for an edit that is more than him talking (something to explain in a
  world, a story, a process) and does not name another style, read `.agents/skills/no-cut-edit/SKILL.md` and make it that way. That means one continuous take with
  no cuts or transitions, zoom out for the bigger picture, zoom in while explaining, a 3D world to teach in, and his
  face as home base inside the take. Use another skill only when he names it (reel-edit, talk-and-point, funky-edit,
  html-canvas-animation, white-paper paper3d, match-cut, slowmo_matchcut, insta_zoom_pw_story, talkinghead_yap_v1) or for ranking /
  quick-fire reels.
- **3D films use `film3d`** (his rule, 1 Dec 2026). When Ali asks for a 3D film, reel or cinematic 3D explainer, use it without asking for a style:
  real 3D models, real 3D people, dark cinematic light, fast camera, every spoken claim shown as an action, captions as the only on-screen words.
  White-paper 3D (`paper3d`) only when he asks for paper.
- **His raw mic never goes into an edit unfinished.** Every real take of Ali's voice (iPhone, camera, clip-on mic), in every edit style, first goes through the
  AI Studio finish: `.agents/skills/voicestudio/scripts/ai_studio_voice.py IN OUT [--ref AI_VOICE.wav ...]` (run with onetake's Python). It is the AI de-reverb, an EQ fitted
  to his own AI Studio voice over the whole range, and the chain his AI voice gets. It prints the distance to his AI Studio voice: it must be under 2 dB, or the voice is not
  finished (his rule, 30 Nov, 9 Dec and again 30 Dec 2026: `studio_voice.sh --camera` alone and the old `enhance.py` left a clip-on mic boxy and he heard no finish).
  Then cut, 1.10x and one gain per line. Always say in the delivery message that it was applied, with the number, and send a short raw / finished clip. Generated voice still
  uses `make_voice.py`. Use a raw take only when he asks for it.
- **Sound effects:** one very low level, nothing pokes the ear. Emphasis is his `click.mp3` / `enter_sound.mp3`, moves are soft air,
  rings and underlines are soft air (never a marker sound). No booms, pops, chimes or generated effects unless he asks.
- Downloaded videos and audio go in `downloads/`, which git ignores. Never commit media files.
- Update Agent Reach with `AGENT_REACH_LANG=en agent-reach update` so its skill stays in English.
- Choose polished footage of Ali with a clear action, expression or pose. Scrub the full selected interval, including slow-motion handles. Exclude nose wiping or picking, face cleaning and other personal grooming from edits.
- For slowmo_matchcut, use the named source folder for every clip and photo. Follow an establishing view with a hard cut to the same person in the same take. Then keep portraits tight and align the eyes and gaze direction across cuts.
- Match cuts use fixed framing throughout each shot. The warp blur stays in the four corners, and footage keeps its recorded motion.
- Other video styles get subtle camera motion: a slow zoom in and out (about 1.00 to 1.045, turning at each beat, a little
  further on the punchline) on the picture, so the frame is always changing. Captions and titles stay still, and
  the zoom never goes below 1.0, so no edge shows.
- Every video that teaches a tool shows it working. One real demo is recorded on this Mac and put in the video: the
  tool actually being installed or used (a screen recording of the real thing, not a redrawn screen), and what it made
  as a before and an after (for icons: the app with its old icons, then the same app with the new ones). Every example
  is shown that way, before then after. The agent records it (Ali only films himself); tools installed for a demo go in
  `downloads/reelN/demo-tools/` with a `CLEANUP.md`. Write the demo and the before / after into the script's picture
  column before anything is built, and keep the demo short and about the result, never a click-by-click tutorial.
- Render with the fast renderers by default: `tools/render_gpu.py` for `film3d`, `paper3d` and `funky-edit` films, `tools/render_fast.py` for
  `html-canvas-animation` and `talk-and-point` films. The old screenshot renderers (`render3d.py`, `render_local.py`)
  are only the fallback when a fast one refuses a page. An older project without them: re-run the skill's
  `new_film.sh` on it (it only adds missing files).
