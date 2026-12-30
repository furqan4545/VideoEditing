---
name: voicestudio
description: Generate local speech with saved or designed voices, transcribe audio, and automate dubbing or narration workflows through VoiceStudio's REST API or MCP server. Use when the user wants to work with VoiceStudio audio or connect it to an agent or automation.
---

> **Ali's REAL voice (any video or mic take he gives): use `scripts/ai_studio_voice.py IN OUT [--ref AI_VOICE.wav ...]`** with `~/.local/share/onetake/.venv/bin/python`.
> It replaces `studio_voice.sh --camera` for real takes since 30 Dec 2026: same AI de-reverb and chain, plus an EQ fitted to his AI Studio voice from 80 Hz to 16 kHz.
> The last line must say under 2 dB. `studio_voice.sh` stays for generated voice.


# VoiceStudio

> **On this Mac.** App: `/Applications/VoiceStudio.app`, **0.5.9-beta.11** since 29 Nov 2026 (installed from the GitHub pre-release
> DMG over the Homebrew cask `debpalash/tap/voicestudio`, which still says 0.5.7; betas update in-app). If
> `GET http://localhost:3900/health` fails, start it **hidden** with `open -gj -a VoiceStudio`, wait for
> `/health`, then hide the window it opens anyway:
> `osascript -e 'tell application "System Events" to set visible of process "VoiceStudio" to false'`.
> Never bring its window forward. MCP: `http://localhost:3900/mcp` (in the repo's `.mcp.json`).
> "Offload after generation" is on, so models load per request and unload after: expect a few seconds of load
> time per call, and never turn it off.
>
> | Job | Engine (`engine` / model) | Notes |
> |---|---|---|
> | Emotional, realistic voiceover | `voxcpm2` (openbmb/VoxCPM2, Apache-2.0, 48 kHz, Mac GPU) | Put the delivery direction in brackets at the start of the text: `(warm, smiling, slightly excited) Welcome back...`. Clone from a 5-30 s clean clip whose delivery matches the mood. |
> | Dubbing / many languages | `omnivoice` (k2-fsa/OmniVoice, 600+ languages, CC-BY-NC) | Tags `[laughter]` `[sigh]` work; no emotion direction. |
> | Transcription / subtitles | Whisper large-v3 turbo | Step one of every dub. |
> | Translation for dubs | `nllb` (facebook/nllb-200-distilled-600M, CC-BY-NC-4.0) | Or translate the transcript yourself. |
> | Clone a voice with Fish Audio | `audiocpp-drama3` (Fish Audio Drama 3, 35B-A3B MoE GGUF Q3_K_S, 44.1 kHz, audio.cpp runtime) | Opt-in, never the default. Clone only (no voice design, no step/guidance sliders, `instruct` is ignored). **Emotion goes in the text as tags**: point tags where the sound lands (`[laughs]`, `[sighs]`) and scoped tags around words (`<shouting>...</shouting>`, `<sad>...</sad>`, `<whisper>...</whisper>`); tags are not read aloud. Takes vary: make 3-4 and keep the best. Ali's profile: `2e476f7b`. Needs ~20-24 GB of GPU memory: one heavy model at a time. Fish Audio Community License v1.0: non-commercial / under $500k revenue, no cloning a real person without consent; credit "Built with Fish Audio". |
>
> **curl gotcha:** send text fields with `--form-string`, never `-F`. A `-F` value that starts with `(` opens a
> nested multipart part in curl, and the engine then reads the request's own headers aloud. Example:
> `curl -X POST localhost:3900/generate -F engine=voxcpm2 -F language=English --form-string "text=(warm, excited) Hi!"`
> Check every take by transcribing it (`/v1/audio/transcriptions`) before you call it done.
>
> **Ali's standard voice workflow (29 Nov 2026: "this will be my audio settings", "we will reuse them whenever we
> generate a new audio").** Every new generated audio of his voice goes through these steps, in order:
> 1. **Script** with Drama 3 tags, kept short: point tags `[pause]` `[laughs]` `[sighs]` `[creepy, slow horror laugh]`,
>    scoped tags `<whisper>..</whisper>` `<shouting>..</shouting>`, a short style prefix `[low, hushed storyteller voice,
>    slow]`. Round brackets are spoken. A long prefix made the model replay the reference sentence first. Model script:
>    `downloads/voices/ali-fish-drama3/story/script.txt` (the approved horror story).
> 2. **Generate + check + finish in one command:**
>    `.agents/skills/voicestudio/scripts/make_voice.py SCRIPT.txt OUT_DIR [--takes 4]`. It uses engine
>    `audiocpp-drama3`, profile `2e476f7b` "Ali (Fish Drama 3)" and VoiceStudio's default effect preset. It makes
>    4 takes, transcribes each, rejects missing or wrong words ("Ollie" for "Ali", a dropped line, a scream instead of
>    words) and spoken tags, then finishes every passing take with `studio_voice.sh`. Writes `report.txt`.
> 3. **Studio finish** (`scripts/studio_voice.sh IN OUT`, also usable alone): MelBand-Roformer mono de-reverb
>    (`~/.local/share/voice-clean`) -> `scripts/chains/tight.txt` (high-pass 70 Hz, soft expander that takes the room
>    tail out, +3 dB at 120 Hz, +1.5 at 230, -2.5 at 450, +1.5 at 3.2 kHz, air shelf at 11 kHz, de-esser, 3:1
>    compressor) -> one gain to -16 LUFS, peak -1.5 dBFS, mono 48 kHz. It rebuilds the reference
>    `downloads/voices/ali-fish-drama3/STANDARD_take3_final_tight.wav` bit for bit, and prints the room-tail drop
>    (`scripts/tail_drop.py`: raw Drama 3 ~19 dB, standard ~38 dB).
> 4. **Emotion check** with earshot `match` on each passing final (e.g. "a man shouting loudly and urgently",
>    "a man laughing while talking", "a sad man speaking softly with a sigh", with the other moods as `alts`).
> 5. **He picks by ear** from the passing finals; send them with the script lines.
> `--natural` (studio_voice) keeps a little more room: only when he asks. **His own camera / lav takes ALWAYS get the
> studio finish before any edit** (30 Nov 2026: "always convert our raw mic audio into studio level"; this replaces the old "stay raw, ask first").
> **Every video Ali gives (phone / camera take, `IMG_*.MOV`): `studio_voice.sh IN OUT --camera`** (rule 9 Dec 2026, reel 59:
> "whenever I give you my video you need to apply AI Studio voice enhancement on my audio"). `--camera` = the AI de-reverb
> + `chains/tight.txt`, the same "AI Studio" finish his AI voice gets. On reel 59 `--mic` left the iPhone room in (earshot
> "a man talking in a room with echo, recorded on a phone" z 3.2, room tail 2.2 s, noise floor -30 dBFS, brightness 644 Hz);
> `--camera` gave z 2.5, "clean dry studio voice" 96%, tail 0.87 s, brightness 849 Hz, the closest match to his Drama 3 parts.
> Output is 5 ms late: shift it back. After the finish, ALWAYS check it with earshot `match` ("a man talking in a room with
> echo, recorded on a phone" against "a clean dry studio voice recording close to the microphone") and `compare` against
> his AI voice; the room query must not be strong (z >= 3).
> `--mic` (his pick "B", 29 Nov mic test, no AI) only for a separate dry lav / USB mic file, and only if that earshot check
> passes; otherwise use `--camera`. It skips de-reverb and uses `scripts/chains/mic_thick.txt`: +6 dB at 105 Hz and +3 at 180 (thickness), -4.5 at 400
> (box), -3 at 900 (honk), -4.5 at 4.5 kHz (thin bite), air shelf, 4:1 compression, -16 LUFS. Reference:
> `downloads/voices/mic-test-2026-11-29/STANDARD_mic_thick_B.wav`. Never match a real mic to the Drama 3 standard's tone:
> it made him "boxy" (the generated voice has little 2-6 kHz and a 1.25 kHz bump). Before/after = the raw at its TRUE
> level first ("in raw you increased loudness?"). `scripts/ltas.py A B` prints tone side by side.
>
> The user accepted the non-commercial licenses for **personal use only**: say so if they ask for client or
> monetized work. Save generated voice and dubs under the VideoEditing repo's `downloads/` (git-ignored). Clone
> only voices the user is allowed to use.

Use the user's running [VoiceStudio](https://github.com/debpalash/VoiceStudio) backend. Prefer local processing; cloud translation, model downloads, remote-backend connections, and external integrations require the user's choice. Installed models can run offline; do not promise that every configured workflow is offline.

## Connect and discover

The default backend is `http://localhost:3900`; honor the user's configured address. Electron's renderer and development proxy are separate services, not the public backend API.

1. Check `GET /health`.
2. Discover the running version's contracts with `GET /openapi.json`, and voices/engines with `GET /v1/audio/voices`. Do not invent profile IDs or infer installed models from a catalog listing.
3. If unavailable, launch the installed app. For an existing source checkout, follow its Electron README (`bun install`, `bun run setup:api`, then `bun run dev` from the repository root). Do not install a second backend or overwrite an existing checkout.
4. Local configurations may permit unauthenticated calls; protected deployments require the configured credentials. Treat 401/403 as authentication failures, not permission to disable auth. Never print tokens or use a placeholder key as if it were a real credential.

## Generate speech

Save this JSON to `speech-request.json`, replacing `voice` with a discovered profile ID when the user selected a voice:

```json
{"model":"tts-1","voice":"alloy","input":"Every voice has a story. Let's tell yours.","response_format":"wav"}
```

```sh
curl --fail-with-body --show-error http://localhost:3900/v1/audio/speech \
  -H 'Content-Type: application/json' --data-binary @speech-request.json \
  --output speech.wav
```

`tts-1` and `tts-1-hd` are aliases, not quality guarantees. OpenAI voice names are compatibility aliases, not those providers' actual voices. Prefer a discovered saved voice for repeatable narration. Check the installed engine's language and voice-design capabilities before promising a result.

Check the HTTP status and decode/probe the output before calling it audio: an error response can be written to the output path. Report the saved path and actual duration/format. Never fabricate a successful generation, transcript, or job completion.

## Transcribe

```sh
curl --fail-with-body --show-error http://localhost:3900/v1/audio/transcriptions \
  -F file=@clip.wav -F model=whisper-1 -F response_format=verbose_json
```

Use `json` or `text` for plain transcripts, `verbose_json` for timestamps, and `srt`/`vtt` for subtitles when supported by the running schema. Check transcription-model readiness before long recordings; explain a missing model and obtain download authorization rather than silently installing it.

## Cloning, design, dubbing, and longer workflows

Use the installed OpenAPI schema to discover profile creation, reference uploads, generation, dubbing, and long-form job operations. Their native endpoints are broader than the OpenAI compatibility API and evolve independently.

- Clone only voices the user is authorized to use. Preserve reference files and existing profiles.
- For design, capture the requested tone, delivery, language, and sample text; check engine support.
- For dubbing, retain original media, speaker assignments, segment timing, and background-audio intent. Translation completion is not rendered-dub completion.
- For asynchronous work, use returned job IDs and documented progress/status endpoints. Inspect terminal errors; avoid blindly resubmitting timed-out generation.
- Return usable files and honest limitations, including missing models or unavailable capabilities.

## MCP and automation

The running backend mounts an MCP endpoint at `http://localhost:3900/mcp`. Use the client's supported HTTP transport and discover its tools at runtime. Reuse an existing connection rather than spawning another service. For stdio-only clients, consult the project's [MCP guide](https://github.com/debpalash/VoiceStudio/blob/main/docs/mcp.md) for its shim.

For n8n, calling agents, containers, or other hosts, make the backend address reachable from that environment: container `localhost` refers to the container. Keep authentication and explicit remote-routing choices intact. An integration-directory listing does not mean the integration is connected.

On errors, read the response body, distinguish unavailable backend, missing model, unsupported capability, authentication, and busy hardware. Fix the reported condition; do not switch to a hosted provider or download a model without authorization.

## Desktop workflows and readiness

The Electron app includes voice cloning and design, saved profiles and gallery,
stories/audiobooks, dubbing projects, transcription, tools, and integrations.
Prefer its existing project and voice identifiers over creating duplicates.
For desktop automation, inspect the actual UI and current Settings shortcuts;
do not assume shortcut bindings or microphone permissions are the same on every host.

Before dictation, verify an installed speech-to-text model and a working input
device. Distinguish recording, paused recording, transcription processing, and
completed text. Copying a transcript and inserting it into another app are different
operations; confirm the intended target before typing and preserve clipboard content
where supported. Never report text delivered just because transcription completed.

For dubbing, inspect missing/failed segments and timing overflow before export.
Preserve music and non-speech audio when requested; do not silently replace the
whole soundtrack. Preserve the source and make the output a separate artifact.
Translation style prompts belong to the selected translation operation, and remote
agent translation requires the user's configured provider choice.

Use the integrations directory as discovery and setup guidance, not proof of a
working connector. Verify actual credentials, endpoint reachability, and supported
operations before describing a connection as ready. Container deployments need
persistent data volumes and a backend URL reachable by the calling client.
