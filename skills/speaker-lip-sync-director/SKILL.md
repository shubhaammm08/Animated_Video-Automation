---
name: speaker-lip-sync-director
description: "Enforce strict active-speaker lip-sync so characters keep their mouths closed while an off-screen narrator speaks, and only the currently speaking character animates mouth RMS in multi-character scenes."
---

# Active-Speaker Lip-Sync Director

## 1. The Golden Rule: Narrator vs. Character Mouth Ownership
- **When `activeSpeaker === "narrator"`**: **ALL** on-screen characters MUST keep their mouths closed (`mouthOpen = 0.0`, resting/determined/sorrowful expression). Never drive character mouth movement from narrator RMS!
- **When a Character Speaks**: **ONLY** the active speaking character receives `state.rms`; all other characters in the frame stay `mouthOpen = 0.0` (listening/reacting).

| `activeSpeaker` | Hero / Character A `mouthOpen` | Character B `mouthOpen` | Non-Speaker Behavior |
| --- | --- | --- | --- |
| `"narrator"` | `0.0` | `0.0` | Natural blinks, subtle breathing, pose/gesture |
| `"hero"` / `"hanuman"` | `state.rms` | `0.0` | Character B listens, blinks, reacts with brows |
| `"elder"` / `"jambavan"` | `0.0` | `state.rms` | Hero listens, blinks, reacts with subtle nod |

---

## 2. Implementation Pattern (Python -> `renderFrame`)
1. Pass `activeSpeaker: sc["speaker"]` (or `"narrator"`) into `window.renderFrame(state)` for every frame.
2. Gate `mouthOpen` explicitly per character:
   ```javascript
   const heroMouth = (state.activeSpeaker === "hanuman") ? state.rms : 0.0;
   const elderMouth = (state.activeSpeaker === "jambavan") ? state.rms : 0.0;
   ```
3. **Roar / Shouting Exception**: Only use an open roaring mouth during a narrator line if the character is visually roaring on a dedicated SFX beat (e.g., lion roar), not continuously synced to narrator syllables.

---

## 3. Keep Silent Characters Alive
A silent character (`mouthOpen = 0.0`) should never look frozen:
- Keep `0.14s` blinks every `3.0s` active.
- Add subtle `1.5–2.5px` sinusoidal chest/shoulder breathing or tail/cloth sway.
- Shift eyebrow tilt (`browTilt`) to show listening, shock, or determination.

---

## 4. Pre-Flight Lip-Sync QA
- [ ] Are all character mouths closed (`mouthOpen = 0.0`) on every narrator-only beat in `pre_render_12frame_qa.png`?
- [ ] In two-character scenes, is ONLY the active speaker's mouth open?
- [ ] Do non-speaking characters still blink and breathe naturally?
