---
name: video-retention-camera-rig
description: Eliminates static-tripod syndrome and stiff-mannequin animation in 9:16 2D Reels using a virtual camera rig (WIDE, PUNCH_LEFT/RIGHT 1.22x-1.26x, EXTREME_SHOCK 1.42x), 4-layer procedural character animation (breathing bob, RMS head tilt, auto-blink, prop motion), spring PiP receipt stickers, cold-open infinite loop structure, and lore.json episode branding.
---

# Video Retention & Camera Rig (`100%` Open-Source)

Upgrades static 9:16 character Reels into dynamic, high-retention short-form video using deterministic `Pillow` / `OpenCV` / `SVG+Playwright` / `FFmpeg` rules.

## 1. Virtual Camera Rig (Anti-Static Tripod)
- **`WIDE` (`scale = 1.00`)**: Neutral transitions only.
- **`PUNCH_LEFT` / `PUNCH_RIGHT` (`scale = 1.22 -> 1.26` slow Ken Burns drift)**: Triggered automatically whenever a speaker turn exceeds `2.2s` (panning toward the active speaker).
- **`EXTREME_SHOCK` (`scale = 1.42 - 1.45`)**: Triggered for `0.8s - 1.2s` on `[DEADPAN]`, `[CUTOFF]`, or `MEME_ZOOM` beats.

## 2. 4-Layer Procedural Character Rig
Split or group each character into 4 independent animated layers:
1. **`body_base`**: Sine-wave breathing bob `Δy(t) = 3 * sin(2π * 1.4 * t)` px.
2. **`head_group`**: Audio-reactive micro-tilt (`±2.5°` to `±3.5°`) on stressed syllables (`rms_norm > 0.35`).
3. **`eyes_layer`**: Automatic `100ms` blink every `~3.4s` plus emotion swaps (`eyes_wide`, `eyes_unimpressed`).
4. **`prop_hand`**: Secondary prop motion (coffee cup tilts `5°` on pauses; scanner/clipboard rises `12px` when reading data).

## 3. Visual "Receipt" PiP Sticker Cards
- When the script tags `"visual_prop": "tiny_engineers"` / `"token_matrix"` / `"next_word_prob"`, pop a tilted polaroid/sticker card (`280x280px`, `rotate(-7°)`, white border + drop shadow) into the upper opposite quadrant with `ease_out_back` spring bounce (`0.0 -> 1.1 -> 1.0` over `6` frames).

## 4. Cold-Open Hook & Infinite Loop Bridge
- **Drop third-person narrator intros.** Start at `0:00` mid-dialogue with the most absurd claim (`<= 2.0s`).
- **Loop Bridge (`0ms` trailing dead air):** End the final line with `0ms` trailing silence so its ending connects seamlessly back into the `0:00` hook on Instagram/YouTube loop.

## 5. Fixed 2–3 Word Captions & Running Lore (`lore.json`)
- Lock single-line Hinglish captions at `Y = 1520px` in **2–3 word chunks** so text never wraps onto two lines.
- Track series state in `lore.json` (`episode_number`, `series_title`, `earth_iq_score`, `score_delta`) and render an animated top-right counter badge (`EARTH IQ: 42 🔻-5`) that flashes red with a drop SFX when a character makes an absurdly wrong claim.
