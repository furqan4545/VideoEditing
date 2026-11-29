# Handoff for Claude

Ali wants to revise the direction of the current 27-second edit. Watch the latest export alongside the reference before changing the shot list. Treat the current picture edit as a draft. The music passage and high-note cue are already in place.

## Reference and music

Match Cut V2 uses the sped-up “Wasted” audio from the linked upload. Its picture repeats a 10.067-second sequence. A moving portrait flashes into a held pose at 2.50 seconds, silhouettes flicker at 3.57, a violet portrait enters at 4.13, a gesture slows and releases from 5.10, and a cyan close-up settles at 7.57. The separate `match-cut` skill is the earlier shutter-loop edit. [Watch the V2 reference](https://www.youtube.com/watch?v=mPcD-wWNBLk)

The 27-second version uses the continuous passage from **0:43 to 1:10** at original playback speed. The first five seconds lead into the requested **0:48–1:10** high-note section. The white flash peaks at output **0:05.000**. The short version uses reference audio from 0:10.067–0:20.133.

## What Ali wants fixed

- Use both videos and photos, sourced exclusively from `~/Desktop/MY VIDEO EDITING STUFF/Ali_Insta` and its subfolders. Earlier drafts used unrelated wide street views and anonymous detail shots. Ali rejected those choices.
- Show the set and the person once, then hard-cut straight to a closer crop of **the same person, scene and take**, continuing the action. For a photograph, use the same image for the wide and close crops. Change scale at the cut and keep scale steady within the shot.
- Keep the remaining portraits close. Place the eyes in the same part of the frame and choose compatible gaze directions. The last pass targeted the eye midpoint at 50% across and 40% down. Scrub both sides of each join to judge where the person is looking, their expression and whether the action carries across.
- Choose deliberate, flattering moments. A previous edit held on a nose wipe in the café projector clip `IMG_3158.MOV`, source 9.13–11.29 seconds. Exclude that interval and other grooming gestures. The separate cyan portrait from 12.07 seconds was accepted.

## Current state on Ali’s Mac (22 Nov 2026, Claude template pass)

Paths are relative to the VideoEditing repository. Footage, reference, plans and exports are local.

| Artifact | Path |
|---|---|
| Latest 27-second export (story cut) | `downloads/slowmo-matchcut/slowmo-matchcut-story.mp4` |
| Rejected: all close-ups at the template size | `downloads/slowmo-matchcut/slowmo-matchcut-template.mp4` |
| Its editorial shot list (edit this) | `downloads/slowmo-matchcut/edit-high-notes.json` |
| Its generated renderer plan | `downloads/slowmo-matchcut/shots-high-notes.json` |
| Rejected Codex draft and plan | `downloads/slowmo-matchcut/slowmo-matchcut-eye-match.mp4`, `shots-high-notes.codex.json` |
| Saved metadata for every clip in Ali_Insta | `downloads/asset-catalog/Ali_Insta/` (read `notes.json` first) |
| Downloaded audiovisual reference | `downloads/slowmo-matchcut/reference/Youtube-mPcD-wWNBLk/video.mp4` |

Why the Codex draft failed: it held the eye midpoint at 50%/40% but the face size jumped between 0.13 and 0.23 of the
frame width (reference close-ups: 0.10-0.15), so faces were up to 2x too big ("right in my mouth") and each eye jumped at
every cut. It also used a nostril-angle selfie (IMG_2267) and a tea-bag take with the gaze down (IMG_2635).

Ali rejected the all-close-up template pass ("why are all the scenes super close up", "don't show my face all the
time", "show a story"). The story cut follows the reference's rhythm: mostly wide and medium scenes with him centred,
only three zoom-ins (the pantry punch-in, the laughing flash, the cyan finish) and two photo bursts with the eyes on
one point. Story: pantry wide (IMG_2482) -> zoom in -> lifting (Gym/IMG_2589 7.8) -> flash freeze arms wide on the hill
(IMG_1635) -> gym physique silhouette (IMG_2449) -> driving (IMG_9029, violet) -> night pool (IMG_1568, gesture) ->
night out with friends (IMG_2157) -> burst: forest smile, ocean hands-frame, event booth, paintball laugh -> eating
(IMG_8528) -> on stage (IMG_3771) -> laughing flash (IMG_9092, zoom in) -> puts headphones on at the desk (IMG_2641 16.2,
gesture) -> burst: laptop by the palms, working late -> ocean (IMG_9130) -> portrait (IMG_1456) -> cyan close (IMG_3158
12.07, zoom in). Wide shots with no face use `focus`; close-ups use eye spacing 0.09, bursts 0.07.

Limits of the footage: almost every video is a 1080x1920 arm's-length selfie whose face is already bigger than the
template in a 16:9 crop, so only a few moments fit; the only true establishing wides (IMG_2482, IMG_2641, IMG_2635) have
faces so small that their punch-in is a ~3x blow-up. A vertical 1080x1920 version would fit far more of the selfies.

Rebuild from the repository root:

```sh
project=downloads/slowmo-matchcut
skill=.agents/skills/slowmo_matchcut/scripts
~/.local/share/onetake/.venv/bin/python $skill/template_plan.py $project/edit-high-notes.json $project/shots-high-notes.json
$skill/slowmo-matchcut --plan $project/shots-high-notes.json \
  --reference $project/reference/Youtube-mPcD-wWNBLk/video.mp4 -o $project/claude-review.mp4
~/.local/share/onetake/.venv/bin/python $skill/check_eyes.py $project/claude-review.mp4 $project/shots-high-notes.json $project/work/check
```
