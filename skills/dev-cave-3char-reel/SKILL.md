---
name: dev-cave-3char-reel
description: Reusable 60-90s (default 75s) 9:16 3-character comedy Reel template in dim "dev cave" lighting with 2-4s jump cuts, tight close-ups, screen-flash B-roll cards, red siren finale, 3 edge-tts voices, lo-fi BGM dead-cuts, and faststart H.264 verification.
---

# Dev-Cave 3-Character Comedy Reel Template (`100%` Open-Source)

Reusable template extracted from **Project 29 (`29-ai-code-review-bottleneck`)**, stored in `templates/dev-cave-3char-reel/`.

## 1. Template Files (`templates/dev-cave-3char-reel/`)
- `script.json` — 8-beat `0:00–1:15` timeline with `hook_overlay`, 3-word `caption_chunks`, `bgm_cues`, and timed `sfx_cues`.
- `characters.js` — 3 distinct 4-layer procedural 2D characters in dim dev-cave lighting (`vibe_coder` facing right, `senior_dev` facing left with eye-twitch close-up, `ai_agent` dead-center with forehead sticky note).
- `generate_audio.py` — 3-voice `edge-tts` synthesis, subtle lo-fi/suspense BGM (`12–15%` volume with dead-cut & swell), and 5 timed SFX (`-14 LUFS` normalized).
- `render_reel.py` — 6-worker parallel Playwright SVG -> FFmpeg `1080x1920 @ 30fps` (`libx264` High@L4.1 `yuv420p`, stereo AAC, `-movflags +faststart`) with atomic `ffmpeg -v error` decode verification and 12-frame QA sheet.

## 2. How to Reuse for a New Topic
1. Copy `templates/dev-cave-3char-reel/` into `projects/<NN>-<topic-slug>/`.
2. Swap character skins/props in `characters.js` (per `VIDEO_PRODUCTION_PLAYBOOK.md` fresh-character rule) and update dialogue/B-roll cards in `script.json`.
3. Run `python generate_audio.py`, then `python render_reel.py --qa-only`, inspect `qa_12frame.png`, and run `python render_reel.py`.
