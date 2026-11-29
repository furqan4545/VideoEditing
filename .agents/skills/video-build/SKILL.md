---
name: video-build
description: Build an agreed VIDEO.md brief as playable HTML, CSS, and JavaScript motion graphics with a seekable browser preview. Use for the build phase of the video-brief workflow or when asked to implement the project's video brief.
---

# Video build

Build the composition from the brief and give the user a URL to play and scrub. This stage delivers source and measured browser checks. Release video export belongs to `video-review`, after the cut is approved.

1. Find the existing project's `VIDEO.md` (or an existing `video.md`), referenced assets, and approved style frames. Read [slop-video-patterns](../slop-video-patterns/SKILL.md) and follow the project's chosen exceptions. When the user has already settled the creative decisions, carry them straight into the build.
2. Implement the composition at `video/index.html` unless the project specifies another entry. Start from [assets/index.html](assets/index.html) when helpful. Use plain HTML, CSS, and JavaScript for layout, type, and motion. Add Three.js for real 3D or Lottie for supplied animation only when the brief calls for it. Keep the scene times, approved copy, and editable motion values together so small revisions are targeted. Keep required assets and runtime libraries local to the project.
3. Use the approved audio. If music starts later or has fades, or if there is VO or SFX, prepare one project-local premix aligned at zero and long enough for the planned cues. It can be a WAV, MP3, or other browser-playable audio file. Record any asset decision and any unresolved audio in the handoff. A silent brief can omit audio.
4. Start the browser player and perform the measured checks below. Share the player URL, entry path, format/duration, and the measured results. Leave any open creative notes with their scene and time for `video-review`.

## Composition contract

Declare `window.__video = { duration, width, height, fps, scenes, ready, seek, audio }` in the composition.

| Field | Value |
| --- | --- |
| `duration` | Runtime in seconds, aligned to whole frames at `fps` |
| `width`, `height`, `fps` | Positive numeric frame size and frame rate |
| `scenes` | Ordered timeline ranges `{ id, label, start, end }` in seconds, covering the whole runtime with unique IDs. Give transitions a range where they can be identified in notes. |
| `ready` | Optional promise that resolves after fonts, assets, and renderer are ready |
| `seek(seconds)` | Draw the state at any time from zero through `duration`, even after a backward seek. It may return a promise for the finished frame. |
| `audio` | Optional URL relative to the composition entry for the aligned local premix. The review player starts and syncs the track. |

Derive visuals from the absolute seek time. For CSS/Web Animations, stop their own clocks and set progress from the seek. For timed media or canvas, finish each seek after the requested frame is available. The browser player and export both use these calls on the same source.

## Browser checks

From the workspace, set `project` to the folder holding the brief and run this in a terminal or a managed background session.

```sh
"$HOME/.local/share/onetake/.venv/bin/python" .agents/skills/video-review/scripts/review.py serve "$project"
```

Use the player URL printed by the server. Its default composition address is `<base URL>/project/video/index.html`. For an alternate entry pass `--entry` and use the matching address below. With the workspace's Playwright Python, run this in another terminal or tool call.

```sh
"$HOME/.local/share/onetake/.venv/bin/python" .agents/skills/video-build/scripts/measure.py \
  "$composition_url"
```

Mark the full-frame DOM root with `data-video-stage` and elements that should always fit on screen with `data-video-check`. Choose `--at SECONDS` for any additional beat or copy sample. Read the results against the brief for canvas size, scene frames, copy and font, positions and overflow, and loaded audio length. Add project-specific numerical checks for facts the helper cannot see, such as canvas text widths, an object crossing a safe area, or the transient frame when a music hit lands. Use the browser DOM or exposed scene state as evidence during the build. Leave visual contact sheets to `video-review`.

Adapted from the tutorial's build prompt and skill walkthrough. [AI LABS](https://www.youtube.com/watch?v=eFog2ttK95g&t=338s).
