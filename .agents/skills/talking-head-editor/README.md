# Talking head editor

Give Claude a raw video of you talking. You get back a finished vertical video: bad tries and long pauses cut, voice cleaned, eyes on one line, captions right under your chin, pictures where
nothing covers them, music and soft sounds.

The editing runs on your own computer, with free tools only. Claude reads the words you said and looks at a few still pictures to check the edit.

Made and run on a Mac. The script is written for Windows and Linux too, but nobody has tried it there yet: tell us if something breaks.

## Install

Paste this into Claude Code:

> Install the skill from https://github.com/furqan4545/VideoEditing/tree/main/.agents/skills/talking-head-editor into ~/.claude/skills/talking-head-editor. Then check that uv and ffmpeg are installed, and help me install them if not.

Or do it yourself:

```bash
git clone --depth 1 https://github.com/furqan4545/VideoEditing.git videoediting-tmp && mkdir -p ~/.claude/skills && cp -R videoediting-tmp/.agents/skills/talking-head-editor ~/.claude/skills/ && rm -rf videoediting-tmp
```

You need [uv](https://docs.astral.sh/uv/) and ffmpeg. Mac: `brew install uv ffmpeg`. Windows: `winget install astral-sh.uv Gyan.FFmpeg`.

## Use

Start a new Claude Code session in the folder with your video and say:

> Edit take.mov with the talking head editor.

The first time takes longer, because it downloads the speech model (about 1.5 GB).

## Film it like this

![The template](reference/template.png)

Phone upright on a tripod at eye height, 1.5 to 2 times further away than a selfie. Sit down, leave some wall above your head, and keep your chest and hands in the picture.

The music, the sounds and the other skills we use are listed in [SKILL.md](SKILL.md#music). The template is Robert McKeaveney's, from [this reel](https://www.instagram.com/reel/Dg6x99WzwX5/).
