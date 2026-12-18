---
name: edit-capcut-episode
description: Edit a new episode from raw footage into a finished CapCut project in a series style (cut, panel screenshots, captions, title, sfx, CTA). Use when Harneet says "edit grokbot ep N" or drops new footage in episodes/.
---

# Edit a CapCut episode

Inputs: `episodes/epN/raw/<video>` and `episodes/epN/screenshots/` (descriptive file names = what each shows), plus her brief (beats, which screenshot goes with which beat). Ask for the brief if missing. Style = the series' folder in `styles/`.

Keep a task list. Work in two rounds: **cut first, overlays second.**

## Round 1 — the cut
1. `python3 scripts/transcribe.py episodes/epN` → every take with timestamps in `work/segments.json`.
2. Map takes to her script. For each line pick the best take: complete, fluent, **looking into the camera**. Make frame grabs (ffmpeg, a tile sheet) and actually look at gaze.
3. Write `episodes/epN/takes.json` `[[start, end, "label"], ...]` in story order. For mid-sentence cuts, find word edges with `scripts/probe.py` (`ends`/`starts`/`env`). Drop repeats and filler; aim for "sweet and concise" (Part 2 landed at 1:15).
4. `python3 scripts/tighten.py episodes/epN` → `cuts.json`.
5. `python3 scripts/preview.py episodes/epN cut_v1` → check: transcribe the preview, grab frames at every cut point. Then show her `previews/cut_v1.mp4`.
6. Optionally write the cut into CapCut now: `capcut.py --write --cut-only` (needs plan.json with style + project_name + part_label).
7. Apply her timestamp notes (map preview time → piece via cumulative durations in cuts.json), re-render, repeat until she approves.

## Round 2 — layout
1. Frame every phone screenshot: `python3 scripts/frame_phone.py in.png episodes/epN/framed/<name>_iphone.png`. Recolor bot accents if asked (`scripts/recolor.py`, use `--region` to touch only one avatar in a list).
2. Write `script.json` (`{"0": "exact words of piece 0", ...}` – fix names like Grok Bot, Notion) → `python3 scripts/captions.py episodes/epN`.
3. Write `plan.json` (see `episodes/ep2/plan.json` for the full shape): panel image per beat with start/end on the edited timeline (use captions.json to find when each beat starts), top icons, sfx, payoff blank, CTA overlay + big_text. Follow `style.json` rules.
4. `python3 scripts/capcut.py episodes/epN` → `python3 scripts/mockup.py episodes/epN <times>` and look: nothing spilling out of the white panel (x ≥ 1449 px), nothing overlapping.
5. Confirm CapCut is quit, then `capcut.py episodes/epN --write`. Tell her to open the project, link media if asked, and check caption timing.
6. Then offer the platform captions (platform-captions skill).

## After she's happy
Add anything new you learned to CLAUDE.md, update the style if the series look changed, commit.
