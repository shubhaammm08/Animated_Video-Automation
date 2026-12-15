# Video Production Playbook — Mistakes Avoided, Rules & User Preferences

> **Mandatory Pre-Flight Reference:** Read this file and run `skills/master-production-guardrails/preflight_guardrails.py` before planning, scripting, rendering, or delivering any new video in this repository.

---

## 1. User Preferences & Creative Standards
- **Cost & Tooling**: 100% free and open-source tools only (`Python`, `Pillow`, `NumPy`, `edge-tts`, `FFmpeg`, `Blender`). Never use paid APIs without explicit user approval.
- **Format**: Default to **9:16 vertical** (`1080×1920`, `30 fps`, H.264 + AAC) for Reels/Shorts unless 16:9 is requested.
- **Language & Subtitles**: Energetic **Hindi narration** (`edge-tts` `hi-IN-MadhurNeural` / `hi-IN-SwaraNeural`) with **English** (or dual Hindi + English) subtitles, unless the story specifically calls for English narration.
- **True Animation Over Static Slideshows**: Avoid static-image Ken Burns pans AND avoid mixing real photographic backgrounds with hand-drawn/stickman characters. Every background (ocean, mountains, clouds, temples) and every cast member must share **one unified art style**.
- **Mandatory Character Life (Hands, Mouth & Expressions)**: Every character on screen MUST have:
  1. **Hand & Arm Movements** (active gesturing, pointing, or prop interaction — never frozen arms).
  2. **Mouth Movement (Lip-Sync)** (driven by audio RMS envelope during speech or dynamic reactions).
  3. **Facial Expression Movements** (natural eye blinking + animated eyebrows/eyes for shock, joy, focus, anger, or determination).
- **Full Story Cast & Fresh Characters Per Reel**: Always research the story's key characters first so the full cast appears on screen with distinct silhouettes and active motion (e.g., Devas, Asuras, Vasuki, Kurma, and Shiva in *Samudra Manthan*). **NEVER reuse the same character pair across consecutive Reels** unless the user explicitly asks for a sequel/series episode — always rotate to a fresh character pair/cast from `skills/educational-character-bible/SKILL.md` (e.g., *Cortex & Spark*, *Grog & Arthur*, *Leo & Maya*, *Byte & Glitch*, etc.) or design a new topic-matched cast.
- **Reference-Guided Generation**: Always run `skills/reference-image-scraper/scrape_refs.py` to fetch real visual references (anatomy, poses, costumes, temple/environment lighting) and inspect them before generating characters or backgrounds.
- **Modern Viral Captions (No Ugly Dark Bar)**: Never put a flat dark rectangle bar behind subtitles. Use **Word-by-Word Gold/White Pop Highlight** captions (bold font, crisp dark outline + subtle glow, active spoken word highlighted in gold/saffron with subtle scale pop).
- **`@MythologyRetold-x8r` Editing & Visual Style Rule (Default for Mythology)**: All mythology Shorts/Reels default to the visual & narrative style of `https://www.youtube.com/@MythologyRetold-x8r/shorts`:
  - **Art Style**: Stylized 2D geometric / faceted vector illustration with **signature vertical split-tone light/shadow** down the center of faces & bodies, layered moody backgrounds (starry indigo, sunset orange, teal, purple/magenta temple archways), expanding concentric halo rings, and floating glowing particles.
  - **Character Motion**: Smooth 2D rigged puppetry (blinking, RMS lip-sync mouth movement, folded *namaste* hands, animated tears/gestures) with steady **2–4s narrative cuts** between close/medium portraits and wider archway shots, subtle camera push-ins, and opacity fades.
  - **Captions**: **No burned-in captions** (clean full-frame video for YouTube Shorts; export an `.srt` sidecar file for native CC).
  - **Storytelling & Hook**: Open with a paradoxical/curiosity-gap statement in solemn, reverent Hindi narration grounded in authentic scripture/Granth sources.
- **Editable Deliverables**: Always save reproducible Python scripts, `.ass` subtitles, `timing.json`, audio stems, and `.blend` files alongside the final MP4, and push cleanly to `origin/main`.

---

## 2. Mistakes We Made & Hard-Won Fixes

### A. Devanagari & Subtitle Rendering
1. **Mistake**: Drawing Hindi/Devanagari text with Pillow's default font renderer breaks vowel matras (like `ि`) and conjuncts.
   - **Rule**: Never draw Devanagari with Pillow. Always write an `.ass` subtitle file and burn it in via FFmpeg `-vf "subtitles='...':fontsdir='...'"` using bundled fonts in `skills/puppet-skill/engine/fonts/` (`libass` + HarfBuzz).
2. **Mistake**: Setting `Spacing=1` or `Bold=-1` on `Tiro Devanagari Hindi` in `.ass` styles caused `libass` to break Indic cluster shaping and render dotted circles (`◌`).
   - **Rule**: Always set **`Spacing=0`** (and `Bold=0` for Regular-only fonts) on all Devanagari ASS styles.
3. **Mistake**: Stacking `SpeakerTag`, `SubHi`, and `SubEn` with tight `MarginV` values caused `libass` to collide and push lines on top of each other.
   - **Rule**: Keep generous vertical separation (`SubEn` `MarginV=95`, `SubHi` `MarginV=205`, `SpeakerTag` `MarginV=335`), and use explicit `\pos(x,y)` for multi-line centered title/finale cards.

### B. 3D & Hardware Performance
4. **Mistake**: Attempting full 1,150-frame Blender 5.3 EEVEE rendering on **Intel UHD Graphics** (no CUDA GPU) took `67.8s/frame` (~21 hours total) and primitive meshes looked blocky.
   - **Rule**: Benchmark 1 frame first. On CPU/Intel UHD, never commit to a multi-hour photoreal 3D render — use fast toon/workbench shading, articulated 2D animation (`~50s` total for 1,118 frames), or 2.5D/AI plates while keeping the `.blend` file for editability.

### C. Audio, Psychology & Math Bugs
5. **Mistake**: Slow fade-ins, flat music, and dead air at the start of a reel cause immediate viewer drop-off.
   - **Rule**: Follow `skills/viewer-psychology-soundtrack/SKILL.md`:
     - **0–2s**: Instant visual + auditory pattern-interrupt hook (no slow black fade-in).
     - **Every 2–4s**: Micro-interrupt (camera push/shake, expression swap, speed lines, or Foley hit).
     - **Climax**: Add a **0.35s–0.45s strategic silence drop** right before the peak impact/punchline.
     - **Mixing**: Apply RMS sidechain ducking (`~38–45%` music under speech) and frame-accurate Foley.
6. **Mistake**: `np.sin(np.pi * lt) ** 1.6` produced `NaN` at `lt=1.0` due to `-1e-8` float rounding, corrupting the WAV output.
   - **Rule**: Always clamp bases before fractional powers: `np.maximum(0.0, ...) ** 1.6`, and check for zero `RuntimeWarning`s.

### D. FFmpeg & Visual QA
7. **Mistake**: Using `stderr=subprocess.PIPE` on `ffmpeg` without draining can deadlock when FFmpeg logs fill the OS pipe buffer.
   - **Rule**: Always redirect `stderr` to a log file (`renders/final/ffmpeg_render.log`).
8. **Mistake**: Assuming a render succeeded based on `exit code 0` without checking frames.
   - **Rule**: Always run `ffprobe`, `blackdetect`, `volumedetect`, and extract a 6-frame contact sheet to inspect visually via `read_file` before committing or delivering.
