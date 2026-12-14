---
name: viral-bgm-beat-sync
description: "Integrate trending Instagram Reels / YouTube Shorts background music matched to the storyline mood, with automatic voiceover sidechain ducking, climax beat-drop alignment, and genre-matched copyright-free viral beat synthesis."
---

# Viral BGM & Storyline Beat Sync

## 1. Storyline-to-Music Genre Mapping

| Storyline Genre | Viral Insta Mood / Style | Beat-Drop Timing |
| --- | --- | --- |
| **AI / Tech Explainer** | Dark Synthwave / Lo-Fi Trap (`105–120 BPM`) | Drop on the **Twist / Demo Reveal** (`twist_t`) |
| **Hindu Mythology / Epic** | Orchestral Trap / Cinematic Dhol & Hans-Zimmer Brass (`90–100 BPM`) | Silence drop `0.38s` before **Pillar Smash / Avatar Reveal** |
| **Motivation / Life Lesson** | Emotional Piano + Warm 808 Sub (`82–92 BPM`) | Swell into the **Moral / Final Takeaway** |
| **Comedy / Fable** | Quirky Pizzicato / Upbeat Bounce (`118–128 BPM`) | Drop on **Punchline** |

---

## 2. Dual Export Workflow (Full Mix + Instagram-Ready Voice+SFX Stem)
To support **native Instagram Reels trending Indian songs** without audio clashing:
1. **Full Mix (`*-9x16.mp4`)**: Voice + SFX + built-in genre beat (ready for YouTube Shorts or standalone playback).
2. **Insta-Ready Stem (`*-insta-ready-9x16.mp4` + `voice_sfx_stem.wav`)**: Mastered **Voice + Foley/SFX only** (zero BGM), normalized to `-16 LUFS`. Upload this to Instagram Reels, attach the trending Indian song in-app, and set *Original Audio = 100%* / *Music = 15–22%*.

### Emotion-Adaptive Indian Song Picks (Include in `publish_kit.md`)
Match the Instagram song pick to the video's emotional arc:
- **Curiosity / Tech Twist**: *Vikram / KGF Mass Instrumental*, *Desi Lo-Fi Trap*, or *Bansuri Lo-Fi Beats*
- **Mythology / Divine Rage**: *Shiv Tandav Stotram*, *Aarambh Hai Prachand*, *Raghunandana*
- **Devotion / Sorrow**: *Namo Namo*, *Kun Faya Kun (Instrumental)*, *Flute Krishna Theme*
- **Motivation / Triumph**: *Lakshya Title Track*, *Zinda*, *Kar Har Maidaan Fateh*

### Optional Local / Auto-Fetched Royalty-Free Song (`bgm_viral.mp3`)
To bake an **actual Indian song/instrumental** directly into the MP4:
- Place any track at `assets/audio/bgm_viral.mp3` (or `.wav`), **or** fetch a No-Copyright / Creator-Safe Indian track via `yt-dlp`:
  ```bash
  python -m yt_dlp "ytsearch1:no copyright indian lofi background music instrumental" -x --audio-format mp3 -o "assets/audio/bgm_viral.%(ext)s" --no-playlist
  ```
- `generate_audio.py` automatically trims/loops `bgm_viral.mp3`, ducks it under speech (`0.34` gain), and aligns the silence drop to `twist_t` / `impact_t`.

---

## 3. Built-In Viral Beat Fallback (Copyright-Free)
When no `bgm_viral.mp3` is supplied, synthesize a **modern genre-matched beat** (never a raw sine thump):
- **Crisp Hi-Hats**: High-passed noise bursts (`16th`/`8th` swing) for forward momentum.
- **Snappy Clap/Snare**: Layered `200 Hz` body + filtered noise snap on beats `2` and `4`.
- **Warm Chords + 808 Glide**: Plucked/pad chord progression (`Am7 -> Fmaj7 -> Dm7 -> Em7`) with 808 sub hits locked to the beat drop.

---

## 4. Pre-Flight BGM QA
- [ ] Does the music mood match the storyline genre?
- [ ] Is dialogue crystal clear above the beat (`ducked` during speech, `mean_volume` `-16` to `-19 dB`)?
- [ ] Does the beat drop / silence drop align cleanly with the story's twist or climax?
