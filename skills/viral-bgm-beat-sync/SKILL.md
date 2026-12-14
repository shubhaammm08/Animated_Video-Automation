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

## 2. Using a Custom Trending Song (`bgm_viral.mp3`)
To use a specific trending Instagram audio or royalty-free track without clashing with voiceover:
1. Place the track at `assets/audio/bgm_viral.mp3` (or `.wav`).
2. **Sidechain Ducking**: Duck BGM to `-20 dB` (`gain ~0.22–0.28`) whenever `vo_rms > 0.02`, and swell back up to `0.65` during hook/reveal pauses.
3. **Climax Alignment**: Trim/offset the BGM so its beat drop lands on `twist_t` / `impact_t`.
4. **Copyright Note**: For public GitHub repos and monetized Shorts, either add trending music natively inside Instagram Reels (with your exported dialogue+SFX stem) or use royalty-free/CC0 stems and built-in genre beats.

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
