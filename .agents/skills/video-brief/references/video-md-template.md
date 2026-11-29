# Video brief template

Replace the prompts in the example below with the project’s decisions. Remove sections that do not apply. Paths are relative to the project root.

```markdown
# Working title

## Story and audience

- One-line premise and intended audience
- What viewers should understand or do
- Opening image, central visual idea, and final image or CTA
- Required claims and reference links

## Delivery

| Setting | Decision |
| --- | --- |
| Runtime | Seconds |
| Canvas | Aspect ratio and pixel dimensions |
| Frame rate | Frames per second |
| Versions | Platforms, crops, captions, and required safe areas |
| Browser entry point | video/index.html |

## Art and motion direction

- Subject, framing, environment, lighting, and materials
- Color values and roles, font names and weights, typography placement and scale
- Camera and subject motion, pacing, and what connects the shots
- Approved style-frame paths and references, if used

## Timed beats

| Beat | Start–end (s) | Composition and action | Exact text or voice | Transition or hold | Audio cue |
| --- | --- | --- | --- | --- | --- |
| Short stable beat name | Beginning and ending time | What the viewer sees and what moves | Verbatim copy or none | Connection to next beat | Cue, music, or silence |

## Audio

- Voice, music, and effects paths, or explicit silence
- Music input offset, fades, cue times, and beat grid where they affect the picture
- Any relationship between spoken words, sound, and visual timing

## Assets

| Asset | Project-relative path | Source, usage terms, or build recipe | Status or fallback |
| --- | --- | --- | --- |
| Asset name | Location | Provenance or practical implementation details | Ready, planned, or blocking |

## Build notes

- Interaction or project constraints that affect the browser build
- Approved exceptions to the shared visual checks, with pattern ID and where they apply
- Assumptions, dependencies, and how the builder can resolve them
- Verifiable acceptance details for timing, layout, and important visual states
```
