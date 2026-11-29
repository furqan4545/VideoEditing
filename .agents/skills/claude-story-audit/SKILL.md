---
name: claude-story-audit
description: >
  Diagnose exactly why some videos outperform others on the same channel by finding the
  hidden language and framing patterns that separate winners from losers. ALWAYS use this when
  Ali asks to "analyze my videos", "analyze my reels", "audit my videos", why his best videos
  beat his worst ones, why certain videos flopped, what the winners have in common, what to
  change in his scripts, or to compare or diagnose a set of his own or a competitor's videos.
  Trigger even on just a channel handle or a list of video URLs with "why did these do better
  than those." Needs real performance numbers: Sandcastles MCP, or Instagram Insights. Do NOT
  use for watching or summarizing one video (use video-watch) or for editing footage.
---

# Claude Story Audit

> **On this Mac (local note, added 30 Nov 2026; it overrides the Sandcastles-only lines below):**
> Sandcastles is not connected. Do not stop because of that. Use real numbers from another source, in this order:
> 1. Sandcastles MCP, if its tools are present (check with ToolSearch). It costs credits: ask first, as Step 0 says.
> 2. Instagram Insights: numbers or screenshots Ali gives, or read (only read) in his signed-in browser if he says yes.
>    Per reel: publish date, views, and where shown watch time, skip rate / 3-second hold, shares, saves, follows.
> 3. Public view counts and dates only (competitor channels). Say in CONFIDENCE that retention is unknown.
>
> No real numbers from any of these → ask Ali for them and stop. Never guess.
> Without Sandcastles, outlier score = the reel's views / the median views of the account's reels in the window.
> Transcripts: Ali's final scripts and narration in `downloads/reelN/` (check that it is the published version), else
> `video-watch` on the link or file. Match each published reel to its folder by what is said, not by its number.
>
> Always add to the report:
> - **Edit style per reel** (no-cut-edit, talk-and-point, funky-edit, paper3d ...), topic and length beside the score.
>   If winners and losers split by style or topic, say so: it is a confound and may be the real driver.
> - **Hook type and first-frame picture**: the seven passes only read words.
> - **Hold vs views**, if retention is known: low hold points at the opening; good hold with low views points at
>   distribution, not the script.
>
> Keep the skill's own bar: 3+ videos per bucket and 80% in both buckets. The worked example in
> `references/diagnostic-passes.md` misses both (2 losers, 6 of 8 = 75%); do not copy its headline's certainty.
> Where a near-twin pair differs on two things, name both; only one difference isolates a variable.

Find the one thing separating a channel's winners from its losers — and prove it.

Most creators guess why a video worked. They guess wrong, because the real driver is usually
a language pattern they can't see in their own writing. This skill finds it by running a
controlled comparison across a set of videos and reporting only what the evidence supports.

**The output is one primary finding with hard evidence — not a list of observations.**

---

## Prerequisites

Sandcastles MCP must be connected. If its tools aren't available, say so plainly and stop —
this audit is worthless without real performance data. Do not substitute impressions for numbers.

---

## Workflow

### Step 0 — Lock the scope, then confirm cost

Establish three things before touching a tool:

1. **The set.** A channel handle, a list of video URLs, or "my last N videos."
2. **The window.** Default 90 days. Go wider only if the set is thin.
3. **The question.** Default is "why do the winners win." If the user has a narrower
   question (hooks only, CTAs only), keep it but still run the full diagnostic — the answer
   often sits in a dimension they didn't ask about.

Then check how many videos in the set are unanalyzed. Analysis costs one credit each.
**State the count and get a yes before spending.** Never analyze silently.

> "14 of these 22 aren't analyzed yet. That's 14 credits to get the full read. Want me to
> run all 14, or start with the top and bottom 5 each?"

Top-and-bottom-only is a legitimate cheaper option — the middle of the distribution
contributes little to a winner/loser diff.

### Step 1 — Pull the set

Use `channel_recap` for a single channel, or `get_video_details` / `analyze_video` for a
specific URL list. If a handle is ambiguous across platforms, ask which one — never guess.

**Pull more than you think you need.** Patterns that look real across 6 videos frequently
dissolve across 15.

### Step 2 — Apply the recency guard

**Exclude any video published in the last 14 days.** A video's outlier score is unstable
until distribution settles. A 3-day-old video sitting at 0.3x is not a loser; it is a newborn.

Treating fresh videos as failures is the single most common way this audit produces a
confidently wrong answer. State clearly which videos were held out and why.

### Step 3 — Split by outlier score, never by raw views

Outlier score already normalizes against the channel's own average. Raw views do not.

- **Winners:** top third by outlier score, or everything ≥2.5x, whichever is cleaner
- **Losers:** bottom third, or everything ≤1.2x

Require **at least 3 videos in each bucket.** Below that, say the sample is too thin and
offer to widen the window instead of manufacturing a finding.

### Step 4 — Extract the comparable text

For every video, pull:

- The spoken hook (verbatim)
- The **first 45 words** of the script — this is where nearly every real pattern lives
- The escalation beat, if there is one ("but here's the best part…")
- Where the payoff/reward line sits relative to the demo
- The CTA

Work from the transcript, not the summary. If a video is analyzed, stitch the transcript
from `analysis.narrative_structure.structure_sections[].transcript_sentences`.

### Step 5 — Run the seven diagnostic passes

Read `references/diagnostic-passes.md` for the full definition of each pass, what counts as
a hit, and a worked example. Run all seven, even when one looks like an obvious winner early.

1. **Frame verb** — transformation vs. task vs. flat capability
2. **Identity noun** — what the subject is being turned into
3. **Payload concreteness** — is there a literal, typeable, nameable object, and at what word
4. **Escalation payoff** — a genuinely new capability, or just a bigger adjective
5. **Reward placement** — is the payoff spent before the demo earns it, or after
6. **Opening sentence load** — word count of the first two sentences
7. **Proof specificity** — exact figures vs. vague quantifiers

Score each pass as a hit rate: *N of M winners, N of M losers.*

### Step 6 — Hunt for controlled pairs

**This is the highest-value step in the skill.** Search the set for two or more videos that
are near-identical on most dimensions but diverged sharply in performance — same hook, same
topic, same format, very different outcome.

A controlled pair is worth more than any aggregate pattern, because it isolates a single
variable the way an experiment does. If you find one, it becomes the centerpiece of the report.

Also search for the inverse: **near-identical scripts that performed similarly far apart.**
That's a distribution finding, not a script finding, and it must be reported as such (Step 7).

### Step 7 — Apply the confounds filter

Before reporting anything, try to kill your own finding:

- **Distribution check.** Is one video a massive outlier relative to the rest of the winners?
  If a 30x video sits alongside 3x videos running the same script, the script explains the
  3x floor — not the 30x. Say so explicitly. Never let a single lucky video carry a causal claim.
- **Topic confound.** Are the winners also all on a different topic than the losers? If so, the
  language pattern may be riding on topic demand. Flag it.
- **Recency confound.** Are winners clustered in one time period? Could be an algorithm shift.
- **Threshold.** A pattern is only reportable if it holds in **at least 80% of both buckets.**
  Below that it goes in "weak signals," not the headline.

If nothing survives, **say nothing survived.** A clean "the data doesn't support a single
driver here, and here's what I'd need to find one" is a correct and valuable answer. Inventing
a pattern to fill the report is the worst possible failure mode for this skill.

### Step 8 — Write the report

Use the output format below. Lead with the finding, not the method.

---

## Output format

**THE FINDING**
One sentence. The single variable that best separates winners from losers. Name it concretely —
a verb, a phrase, a structural position. Not a category like "better hooks."

**THE EVIDENCE**
- The hit rate, stated as raw counts: "6 of 6 winners, 0 of 4 losers."
- The controlled pair, if one exists, with both numbers.
- Never state a causal claim stronger than the counts support.

**WHY IT WORKS**
The mechanism, in plain language, in two or three sentences. This is what makes the finding
usable rather than trivia. Explain what the winning pattern does to the viewer that the losing
pattern doesn't.

**THE SWAP LIST**
A concrete before/after table. Losing phrasings on the left, winning replacements on the right,
drawn from the channel's own language — never generic copywriting advice.

**WHAT DIDN'T MATTER**
The dimensions that showed no signal, named explicitly. This is as valuable as the finding —
it stops the user from optimizing neutral slots. If the metaphor, the CTA keyword, or the video
length showed up in both buckets equally, say so.

**CONFIDENCE**
Sample size, what was held out and why, and which confounds remain open. Be honest about thin data.

**THE NEXT TEST**
One specific, cheap experiment that would confirm or kill the finding — ideally a rewrite of an
existing underperformer changing only the identified variable.

---

## Rules

**Report counts, not certainties.** "6 of 6" is honest. "This is why your videos fail" is not.

**Quote the channel's actual words.** Every claim should be traceable to a specific line in a
specific video. Link videos by their `sandcastles_url`.

**One finding, not ten.** If three patterns are real, lead with the strongest and demote the
others to a short "secondary signals" list. A report with ten equal findings is a report the
user can't act on.

**Never blame the topic when the language is testable.** Topic-level advice ("make better
content") is unfalsifiable and useless. Stay at the level of things the user can literally
change in a script tomorrow.

**Hold the fresh videos out loud.** Always name which videos were excluded for recency. Users
will otherwise assume they were ignored.

---

## Reference files

- `references/diagnostic-passes.md` — full definition of the seven passes, hit criteria, and a
  complete worked example with real numbers. Read this before Step 5, every time.
