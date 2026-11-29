# The Seven Diagnostic Passes

Full definitions, hit criteria, and a worked example.

## Contents
1. Pass 1 — Frame verb
2. Pass 2 — Identity noun
3. Pass 3 — Payload concreteness
4. Pass 4 — Escalation payoff
5. Pass 5 — Reward placement
6. Pass 6 — Opening sentence load
7. Pass 7 — Proof specificity
8. Controlled pair detection
9. Worked example
10. Patterns that are usually noise

---

## Pass 1 — Frame verb

The verb in the first sentence that defines the viewer's relationship to the subject.

| Type | Shape | What it signals |
|---|---|---|
| **Transformation** | "turn X into Y" | Something you already own is one step from better |
| **Task** | "use X to do Y" | Here is new work for you |
| **Capability** | "you can now do Y" | A fact, with no relationship to the viewer |

**Hit criteria:** Record the type for every video's first sentence. Report only if one type
clusters in one bucket at ≥80%.

**Why it usually matters:** transformation framing converts a chore into an upgrade. The viewer
already owns the asset; you're telling them it's secretly better than they knew. Task framing
adds to their to-do list, which is a cost, not a gift.

---

## Pass 2 — Identity noun

The noun in the "X becomes ___" slot. Machine, savant, strategist, analyst, assistant, critic.

**Hit criteria:** Tally which nouns appear in which bucket. Also check for **burnout**: a noun
used 4+ times across the set with declining outlier scores over time is exhausted, and that
decay is itself the finding.

**Watch for:** this pass frequently shows *no* signal while Pass 1 shows a strong one. That's a
useful result — it means the verb is doing the work and the noun is a free variable the user
can vary for freshness without risk.

---

## Pass 3 — Payload concreteness

Does the script hand the viewer a literal, typeable, nameable object — and how early?

- **Concrete:** a slash command, a named skill, a verbatim prompt with specific numbers,
  a named framework
- **Abstract:** "this exact prompt" (never shown), "a full breakdown," "14 different tools,"
  any feature list

**Hit criteria:** Record whether a concrete payload exists and its word position. Compare median
position across buckets. A concrete payload appearing by roughly word 25–30 is typically the
strong pattern; abstract pointers cluster in the losing bucket.

**The tell:** a feature list is a menu. A named object is a plate of food. Menus don't make
people hungry.

---

## Pass 4 — Escalation payoff

Most scripts have a beat like "but here's the best part…". What follows it decides everything.

- **New capability:** a second, concrete thing the tool or method does
- **Adjective upgrade:** "an even more detailed breakdown," "super valuable insights"

**Hit criteria:** Both buckets often *have* the escalation beat — so the beat's presence is not
the variable. Classify what follows it. Adjective-only payoffs open a curiosity loop and put
nothing through it.

---

## Pass 5 — Reward placement

Where the payoff line sits — the line that names what the viewer ultimately gets
("it's like having an employee that works for you 24/7").

- **Earned:** placed after the demo
- **Spent:** placed in the first three lines, before anything has justified it

**Hit criteria:** Record the position. Identical reward lines appearing in both buckets at
different positions is one of the cleanest signals this skill can find — same words, opposite
placement, opposite result.

---

## Pass 6 — Opening sentence load

Word count of the first two sentences.

**Hit criteria:** Compute both. Compare bucket medians. Openings above roughly 15 words per
sentence tend to cluster in the losing bucket — the brain can only hold so much while deciding
whether to keep watching.

Report actual numbers, never "too long."

---

## Pass 7 — Proof specificity

Whether claims carry exact figures or vague quantifiers.

- **Specific:** "went from 1,700 to 1.2M," "6 of 6," "65,019 vs 23,602"
- **Vague:** "way more views," "basically the same," "crushed it"

**Hit criteria:** Count specific vs. vague claims per script, normalize by length. Vague framing
reads as selling because there's no anchor to verify; specific framing reads as evidence.

---

## Controlled pair detection

The strongest evidence this skill can produce.

**How to find one:** compare every winner against every loser on Passes 1–7. A controlled pair is
any two videos matching on 5+ of 7 dimensions but diverging by 2x or more in outlier score. The
dimension where they differ is the isolated variable.

**How to report it:** lead with it. State both videos, both numbers, the shared element verbatim,
and the single difference. One controlled pair outweighs a hundred impressions.

**The inverse case:** two near-identical scripts with wildly different results (say 10x apart) is
evidence *against* a script-level explanation for the gap. That's distribution variance, and it
must be reported as such. It sets a realistic ceiling on what script changes can buy.

---

## Worked example

**Set:** 11 videos, one Instagram account, same topic bucket, ~2 months. Recency guard held out
1 video published that day.

**Split:** 8 winners (≥2.9x), 2 losers (≤1.2x).

**Pass results:**

| Pass | Winners | Losers | Signal |
|---|---|---|---|
| 1. Frame verb | 6/8 transformation | 0/2 transformation, 1/2 task | **Strong** |
| 2. Identity noun | "machine" 4/8 | — | Moderate, confounded with Pass 1 |
| 3. Payload | concrete by word 20–30 in 6/8 | 0/2 concrete | **Strong** |
| 4. Escalation | new capability 6/8 | adjective only 1/2 | Moderate |
| 5. Reward placement | after demo 8/8 | before demo 1/2 | Moderate |
| 6. Opening load | median 11 words | 11 and 28 words | Weak, small sample |
| 7. Proof specificity | mixed | mixed | **No signal** |

**Controlled pair found:** two videos opened with a word-for-word identical first sentence.
65,019 views vs 23,602 — a 2.8x gap on an identical hook. The differences: the winner narrowed to
a named artifact in line 2 and placed its reward line after the demo; the loser spent its reward
line at position 2 and followed with a feature list.

**Distribution check:** the top winner did 656,905 while a near-identical rerun of the same script
did 60,820 — 10x apart on the same structure. Reported explicitly: the pattern explains the ~60–85K
floor, not the 657K. That number was distribution, and attributing it to the script would have been
the report's biggest error.

**Headline finding:** transformation framing over task framing, 6 for 6 in both directions.

**What didn't matter:** the "bridge / magic pipe" metaphor appeared in both a 4.6x and a 1.2x. The
CTA keyword showed no pattern. Video length showed no pattern. All three named explicitly so the
user would stop tuning them.

---

## Patterns that are usually noise

Don't report these unless the signal is overwhelming and survives Step 7:

- **Hashtags.** Essentially never the variable.
- **Posting time**, unless the set is large and the spread is extreme.
- **Video length**, within a 15-second band.
- **CTA keyword choice.** The offer matters; the trigger word rarely does.
- **Emoji or caption formatting.**
- **Thumbnail color**, on short-form specifically.

These are where users *expect* the answer to be, which is exactly why reporting them without
strong evidence is so damaging — it sends people optimizing a dial that isn't connected to anything.
