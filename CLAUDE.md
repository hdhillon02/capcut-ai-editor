# grokbot-video-editor

Harneet's (@dhillon.diary) video editing workflow: raw talking-head footage + screenshots → finished CapCut project + platform captions.
She reviews and exports in CapCut herself. Claude does the cutting, layout, captions and post copy.

## Layers
- **Layer 1 – process** (same for every video): `.claude/skills/edit-capcut-episode/SKILL.md`
- **Layer 2 – style** (one per series): `styles/<style>/style.json` + `template_draft_info.json` (a finished episode every new one is cloned from)
- **Post copy**: `.claude/skills/platform-captions/SKILL.md`, voice examples in `voice/`

Series and styles:
- **Grok Bot** — "How I'm using Grok Bot as a Marketer & Creator", 16:9 split panel → style `grokbot-split-panel` (reference `episodes/ep2`, `episodes/ep3`). Footage: Desktop/raw video folder, screenshots: Desktop/screenshots/<epi N>, framed copies in Desktop/screenshots/framed.
- **ClaudeMas** — daily Claude tips for setting up 2027, 9:16 vertical, ~30 s → style `claudemas` (reference `episodes/claudemas-day1`, edited by Harneet). Footage: `Desktop/claudemas/epi N /raw file.MP4`, screenshots: `Desktop/claudemas/epi N /screenshots epi N /` (folder names may end in a space). CapCut project name: `claudemas day N`. Title template text "ClaudeMas Day N" + a lowercase hook line (e.g. "how i clear storage quickly!"). CTA: comment "Claude", follow for part N+1. Build with plan.json `images` (role image / image_top, clip or width_frac + y) and `texts` (series_title, hook_text, label).
New series → make a new style folder from that series' first finished CapCut project; never change an existing style for a one-off.

## House rules (learned the hard way)
- **Never modify her originals.** Raw video and screenshots are read-only; framed/recolored copies go in `episodes/epN/framed/`.
- **CapCut must be quit before writing a project** (`scripts/capcut.py --write` refuses if it's running). If it's open, it overwrites our changes on save. After she edits in CapCut, always rebuild on top of / check the latest saved project rather than overwriting her edits — look at `draft_info.json` mtime before writing.
- **CapCut is sandboxed**: the first time a project opens it asks to "Link media". Tell her to link the `raw/` and `framed/` folders of the episode. Expected, one-time per folder.
- **Takes**: she reads from a script, so she looks down a lot. Keep only takes where she looks into the camera; usually the last complete take of each line. Check gaze at every cut point (frame grabs).
- **Cut tight**: no dead air before/after lines; remove false starts ("So now when—") and moments she glances down after a line. Never clip the end of a word – verify with `scripts/probe.py`.
- **Look-downs (her standing rule):** delete EVERY moment she looks down or away from the camera, and every gap. They cluster at the end of lines (eyes drop to the script as she finishes) and the first frames of a take. Check every kept frame at 4 fps (tile sheets of a face crop), cap each piece's end at the first look-down frame, then verify the last word still survives with `probe.py`. Single-frame blinks are fine.
- **Screenshots (her standing rule, every video, every series):** never cover her face. Place each one between her chin and the top of the captions, smaller rather than bigger, and only for a few seconds (~2-3 s) on the beat it illustrates — not for the whole line. Check with `mockup.py` that the top edge sits at/below the chin.
- **Repeated words:** remove doubled words ("a personal... personal branding", "So... so venue hunting"); keep the second, cleaner one. Whisper hides repeats, so find them with `probe.py env` (two loudness bursts) + `starts`.
- **Joining two takes mid-sentence can sound "weird"**; prefer one continuous take of the sentence even if it drops a minor detail.
- **Previews** always have a running clock (top-left) so she can give timestamp notes, and render at the source fps (not 30) to keep lip sync.
- **Feedback loop**: first deliver the cut only (video, no overlays) → she approves → then layout, captions, title, sfx.
- Don't add blur unless she asks. Don't touch her Notion Content Calendar.
- Copyrighted characters (e.g. Dory) only from images she supplies.

## Tools
`bash scripts/setup.sh` once (needs `brew install ffmpeg`). Python scripts in `scripts/` — each has usage at the top.
Footage and big files never go to GitHub (`.gitignore`).
