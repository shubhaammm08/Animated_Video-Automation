# Video Project: How AI Actually Learns

An end-to-end, 100% open-source 2D animated explainer video produced in **9:16 vertical format (1080×1920, 30 fps)** for YouTube Shorts, Instagram Reels, and TikTok.

## Quick Start (Re-render from Editable Source)

1. Ensure Python 3.10+ with `pillow`, `numpy`, `imageio-ffmpeg`, and `edge-tts` installed:
   ```powershell
   pip install pillow numpy imageio-ffmpeg edge-tts
   ```
2. Generate character sheet & storyboard previews:
   ```powershell
   python project-files/generate_assets.py
   ```
3. Generate voiceover, music bed, and sound effects:
   ```powershell
   python project-files/generate_audio.py
   ```
4. Render all scenes, composite subtitles, mix audio, and export final MP4:
   ```powershell
   python project-files/render_video.py
   ```

## Directory Layout

- `brief/` — Production brief and visual bible
- `script/` — Timed narration script and shot list CSV
- `assets/` — Character sheets, audio stems (VO, music, SFX), and font/license notes
- `scenes/` — Modular, editable Python scene renderers (`scene_01` – `scene_06`)
- `project-files/` — Core animation engine, character rig, audio synthesizer, and master render pipeline
- `renders/previews/` — Storyboard / keyframe preview PNGs
- `renders/final/` — Final delivered MP4 (`how-ai-learns-9x16.mp4`) and `captions.srt`
- `licenses/` — Open-source tool and font license records
