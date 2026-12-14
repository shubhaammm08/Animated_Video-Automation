---
name: visual-storyboard-qa
description: "Run a fast pre-render animatic and continuity check by rendering 8-12 keyframe poses with caption safe-zones before committing to a full 1000-frame render."
---

# Visual Storyboard & Continuity QA

## 1. Why Pre-Render QA Saves Time
Full `1080×1920 @ 30fps` renders take `5–10 minutes`. Always run a **12-keyframe preview pass** (`< 15 seconds`) first to catch layout, scale, or caption bugs before rendering all frames.

---

## 2. The 12-Keyframe Continuity Check
Sample 1 keyframe per story beat (Hook, Setup, Confrontation, Wind-Up, Impact, Split/Reveal, Climax, Finale) and stitch into a `6×2` contact sheet (`*_qa_sheet.png`). Inspect visually with `read_file`:
1. **Caption Safe-Zone**: Zero overlap between captions (`y >= 1560`) and character torsos/hands/props.
2. **Scale & Eye-Line Consistency**: Characters maintain consistent relative heights across cuts (`180-degree rule`: hero stays left, villain stays right unless camera explicitly crosses).
3. **Action Readability**: Wind-up, impact flash, debris, and reveal frames clearly tell the story even with audio muted.
4. **No Clipped Crowns/Heads**: Top of `Mukuta` / hair always has `>= 120px` headroom below `y = 0`.

---

## 3. Post-Render Final Verification
After full MP4 assembly:
- Verify `ffprobe` (`1080×1920`, `30fps`, `h264` + `aac`, audio/video duration delta `< 0.1s`).
- Run `blackdetect` (`0` black segments) and `volumedetect` (`mean_volume` around `-16` to `-21 dB`, `max_volume <= -1.0 dB`).
- Inspect the final `12-frame` QA sheet extracted from the rendered MP4.
