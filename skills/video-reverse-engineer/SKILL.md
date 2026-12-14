---
name: video-reverse-engineer
description: "Reverse-engineer any YouTube Short, TikTok, or Reel (powered by Pranav-Conova/video-reverse-engineer + yt-dlp + FFmpeg scene/color/audio analysis) to extract exact cut pacing, shot durations, dominant hex color palettes, audio dynamics, and keyframe contact sheets."
---

# Video Reverse Engineer

Powered by `skills/video-reverse-engineer/repo` (`Pranav-Conova/video-reverse-engineer`) and our fast local `analyze_reference.py` wrapper (`yt-dlp` + `ffmpeg` + `NumPy`/`Pillow`).

## Usage
```bash
python skills/video-reverse-engineer/analyze_reference.py "<youtube_url>" "<output_dir>"
```
Outputs:
- `reference.mp4` — Downloaded reference video
- `style_blueprint.json` — Duration, resolution, detected scene cuts, average shot duration, per-shot dominant hex color palettes, and audio loudness stats
- `keyframes_sheet.png` — Visual contact sheet of keyframes across the video to inspect with `read_file`
