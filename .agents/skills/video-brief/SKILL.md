---
name: video-brief
description: Plan a code-based motion video by writing a build-ready VIDEO.md. Use when the user asks for a video brief, art direction, timed storyboard, or to start the video-brief/video-build/video-review workflow. Offers detailed, general direction, and delegated planning modes.
---

# Video brief

Write `VIDEO.md` at the root of the video project so a new session can build from it. Use the project named in the request, or the current working directory when it is the intended project. Read an existing brief and project instructions before writing. Apply changes to an existing brief in place and preserve decisions the user has already made.

1. Read [slop-video-patterns](../slop-video-patterns/SKILL.md) before offering design options. Inspect relevant assets and references already supplied. Treat user-approved brand and project requirements as authoritative, and carry any requested exceptions into the brief.
2. Use the interview depth the user requests or clearly signals. If the choice is open and the intended depth matters, offer the three modes together using the available user-input picker or a short chat question. Ask only for information the current mode needs and the user has yet to supply.

   - **Detailed.** Work through the [question bank](references/question-bank.md) in relevant rounds. Nail down the brand, references, visual treatment, motion, script, constraints, and sound.
   - **General direction.** Get the subject and audience if missing. Ask one compact round covering visual direction, delivery platform or format, duration, and must-haves. Decide the remaining details consistently with what the user gave you.
   - **Your call.** Start with the subject, honor any constraints the user gave you, and make the remaining creative and technical choices. Ask only if the subject or an essential input is missing.

3. Choose one visual through-line for the story and map it to a timed sequence. When useful to resolve an open art-direction decision, make two or three quick style frames. Show either distinct interpretations of the same decisive beat or representative opening, hero and closing frames for a single direction. Identify what each visual is testing and what is a stand-in. Ask the user to choose when they want control of that choice. With delegated direction, select the direction yourself.
4. Fill the [brief template](references/video-md-template.md). Give each beat a start and end within the advertised runtime, indicate exact visible text and narration when present, and describe what moves, what carries into the next beat, and what sound or silence lands there. Anchor the first frame and ending. Specify aspect ratio, dimensions, frame rate, type, palette, and each required asset or its build recipe. Where product or brand claims matter, verify them against primary sources and put the supporting URLs in the brief.
5. Review the plan against the shared visual checks. Reference assets by project-relative paths, record assumptions that affect the result, and name an authorized action or concrete fallback for a missing asset. Flag an unresolved dependency that genuinely prevents the planned build. Keep technical handoff instructions specific enough to use without chat history.

The default browser build is `video/index.html` with delivery assets kept under `video/`. The companion build skill supplies deterministic seeking through `window.__video.seek(seconds)` and exposes the timeline duration. If the project calls for a different entry point, record it in the brief. Finish by presenting the brief location, the chosen direction, and any unresolved asset decisions. Hand the brief to [video-build](../video-build/SKILL.md) when the user requests the build or has already asked for the complete workflow. A new session can read the file directly.

Adapted from AI LABS’ brief prompt, skill overview, and worked handoff. [Brief prompt at 2:47](https://www.youtube.com/watch?v=eFog2ttK95g&t=167s) · [Skill overview at 3:57](https://www.youtube.com/watch?v=eFog2ttK95g&t=237s) · [Brief walkthrough at 7:46](https://www.youtube.com/watch?v=eFog2ttK95g&t=466s) · [Asset handoff at 8:39](https://www.youtube.com/watch?v=eFog2ttK95g&t=519s)
