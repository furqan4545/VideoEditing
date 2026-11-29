---
name: video-review
description: Review a VIDEO.md animation in a local browser, inspect a per-second contact sheet, batch timestamped feedback, and export the approved version to MP4. Use for the review stage of the code-based video workflow.
---

# Video Review

Reconstructed for this workspace from [AI LABS' review prompt and walkthrough](https://www.youtube.com/watch?v=eFog2ttK95g&t=396s). The review runs the live composition from `video-build`.

## Open the review

Use `scripts/review.py` from this skill. The workspace's onetake Python has Playwright and Pillow. The recorder uses its Chromium and FFmpeg.

```sh
PY="$HOME/.local/share/onetake/.venv/bin/python"
REVIEW="<workspace>/.agents/skills/video-review/scripts/review.py"
"$PY" "$REVIEW" serve "<project>"
```

Start `"$PY" "$REVIEW" wait "<project>"` in a separate background command before sharing the printed loopback URL. It returns a JSON event when notes are sent or an approved render finishes. Keep the review server available and monitor the wait command while the review is active. After handling an event, wait again with `--after CURSOR` from the event, so a quick submission between rounds is still picked up.

The project contains `VIDEO.md` and `video/index.html`, or pass `--entry path/from/project.html`. Give the reviewer the URL while the server is running. The viewer reads the composition's duration, frame rate, scenes, and optional mixed soundtrack from `window.__video`.

Before asking for notes, make and inspect a contact sheet with one frame per second. Review the whole sequence against `VIDEO.md` and [slop-video-patterns](../slop-video-patterns/SKILL.md). Play the draft at speed and scrub transitions that need a closer look. For a specific note, capture the relevant timestamp and crop when a region is available.

```sh
"$PY" "$REVIEW" inspect "<project>"                # .video-review/contact-sheet.jpg
"$PY" "$REVIEW" inspect "<project>" --at 2.4      # .video-review/frame-2.4.jpg
"$PY" "$REVIEW" inspect "<project>" --at 2.4 --region 0.1 0.2 0.5 0.4
```

The region values are fractions of frame width and height in x, y, width, height order. Use the same `--entry` in inspect and serve when using a custom entry point.

## Route one round of notes

1. Pause at the intended frame and add a note. Drag on the paused picture to pin a region, or choose the whole-video checkbox for feedback that spans the timeline. **Send notes** writes one scene-grouped JSON batch under `.video-review/`.
2. Read the batch at the path in the notes event. Send all isolated text, size, color, and timing-within-a-beat edits to the workspace `video-fixer` agent in one call. Include relevant source paths, the scene and exact timestamp, and any selected region. Keep its edits in one writer's hands. Handle new motion, layout, redesigns, beat-boundary changes, and unclear visual direction in the main session.
3. Verify each change and check its immediate neighbors. Keep the brief and its project-wide design decisions in scope. Refresh the viewer after changes and report what was applied so the reviewer can play the new round.

Use **Approve & render** after the reviewer is happy with the live cut. It captures the composition at its declared size and frame rate, muxes the optional mix, and reports the saved MP4 path. Use a fresh approval for a revised cut. Keep drafts and output inside the project.
