---
name: trending-song-scout
description: "Scout top-viewed YouTube Shorts / Reels for a project's exact topic via yt-dlp, identify the viral background song or trending BGM track they use, download it to assets/audio/bgm_viral.mp3, and duck it to ~12% under dialogue."
---

# Trending Song Scout (Topic-Matched Viral Audio)

## 1. Workflow: Match Song to What Top Reels Actually Use
1. **Inspect Project Topic**: Read `script.json` (`title`, `genre`, `emotion`) to form a topic Shorts query (e.g. `"how chatgpt works ai #shorts"`, `"krishna shishupala #shorts"`).
2. **Scout Top-Viewed Shorts**: Run `scout_viral_song.py` (`yt-dlp` metadata scan across top 8–10 Shorts on the topic, ranked by `view_count`):
   ```bash
   python skills/trending-song-scout/scout_viral_song.py "<topic query>" projects/<project>/assets/audio/bgm_viral.mp3
   ```
3. **Extract / Fetch Pure Instrumental Track (Zero Lyrics/Talking)**:
   - If the top-viewed Short carries `track` + `artist` metadata, `scout_viral_song.py` searches `<track> <artist> instrumental` so there are **zero competing lyrics or talking**.
   - Otherwise, it selects a genre-matched pure instrumental (`"hard rap hip hop instrumental beat no vocals"` for Tech/AI/Educational reels, or `"epic indian devotional flute dhol instrumental"` for Mythology), skipping tutorials/compilations (`duration` `35s–300s`).
4. **Clean Single-Song Mix (`~12%` Under Dialogue)**:
   - Keep it simple: **Dialogue + One Single Song (`bgm_viral.mp3`) only** — do NOT stack extra whooshes, chimes, bells, or synthetic pads on top of the song.
   - Duck `bgm_viral.mp3` to `0.12` (`~12%`) whenever `vo_rms > 0.015`, rising gently in pauses.
   - Note: Using exact commercial viral songs is ideal for Instagram Reels; for monetized YouTube Shorts, swap in a copyright-free/instrumental cover if Content-ID flags it.
