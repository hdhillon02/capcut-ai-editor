# AI video editor for CapCut (Claude Code)

A Claude Code workflow that takes raw talking-head footage and screenshots and turns them into a **finished, editable CapCut project** plus ready-to-post captions for Instagram, LinkedIn and X.

I built it to edit my own series as a content creator ([@dhillon.diary](https://instagram.com/dhillon.diary)). One editing process, two very different looks:

### ClaudeMas: daily ~30 s Claude tips, 9:16 vertical

Title + hook line on top, word-by-word captions, and screenshots placed between my chin and the captions so they never cover my face.

<p align="center">
  <img src="docs/demo.gif" width="240" alt="ClaudeMas Day 1, edited with this workflow">
</p>

![Frames from ClaudeMas Day 1: title + hook, burned-in captions, screenshots placed below the face](docs/claudemas-day1-frames.png)

### How I'm using Grok Bot as a Marketer & Creator: 16:9 split panel

Me on the left, a white panel on the right with the bot's avatar, iPhone-framed screenshots timed to each beat, and captions underneath.

![Frames from Grok Bot Parts 2 and 3: series title card, bot notification, chat screenshot and bot profile in the side panel](docs/grokbot-frames.png)

## What it does

| Step | What Claude does | Tool |
| --- | --- | --- |
| Transcribe | Local speech-to-text of every take, with word timestamps | `scripts/transcribe.py` (sherpa-onnx Whisper, runs offline) |
| Pick takes | Matches takes to the script and keeps only ones where I'm looking at the camera (checks frame grabs) | `takes.json` |
| Cut tight | Removes dead air, false starts, repeated words and look-downs, without clipping word endings | `scripts/tighten.py`, `scripts/probe.py` |
| Review | Renders a preview with a running clock so I can give timestamp notes | `scripts/preview.py` |
| Layout | Frames screenshots in an iPhone mockup and places them between chin and captions, never over the face | `scripts/frame_phone.py`, `scripts/mockup.py` |
| Captions | Builds word-timed burned-in captions from the script | `scripts/captions.py` |
| CapCut | Writes a real CapCut project, cloned from a finished episode so fonts, animations and SFX match | `scripts/capcut.py` |
| Post copy | Writes Instagram / LinkedIn / X captions in my voice | `.claude/skills/platform-captions` |

I review and export in CapCut myself, so the final call is always human.

## How it's built

Two layers, so a new series doesn't mean a new tool:

- **Process (same for every video):** [`.claude/skills/edit-capcut-episode/SKILL.md`](.claude/skills/edit-capcut-episode/SKILL.md). It works in two rounds: **cut first**, approved by me, **then overlays** (screenshots, captions, title, SFX, CTA).
- **Style (one per series):** `styles/<series>/style.json` plus a template CapCut project. Current styles: `claudemas` and `grokbot-split-panel`.

[`CLAUDE.md`](CLAUDE.md) holds the house rules learned from real feedback, like "delete every moment I look down at the script" and "screenshots never cover my face". Claude adds a new rule there after each episode.

## Results

- Grok Bot Part 2: 4:19 of raw footage → 1:15 final, 21 pieces
- ClaudeMas: a new ~30 s episode each day with the same look every time

## Setup (Mac)

```bash
brew install ffmpeg
bash scripts/setup.sh          # Python deps + offline speech model
```

Then open this folder in Claude Code:

1. Put footage in `episodes/<name>/raw/` and screenshots in `episodes/<name>/screenshots/` (descriptive file names).
2. Say something like `edit claudemas day 4` with a short brief (beats and which screenshot goes with each).
3. Approve the cut preview, then the layout, then open the project in CapCut.

**CapCut has to be closed while a project is written**, or it overwrites the changes when it saves.

## Repo layout

```
.claude/skills/   process skills (editing + platform captions)
styles/           one folder per series: style rules + template CapCut project
episodes/         per-episode plans, cuts and captions (footage stays local, see .gitignore)
scripts/          Python + ffmpeg tools
voice/            examples of my writing per platform
docs/             README images
```

Footage, renders and model files never go to GitHub.

## Notes

- Built with Claude Code and CapCut for Mac. CapCut's project format isn't officially documented, so a CapCut update could need template changes.
- Any copyrighted characters in episodes come only from images I supplied.
