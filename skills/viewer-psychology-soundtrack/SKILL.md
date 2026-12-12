---
name: viewer-psychology-soundtrack
description: "Apply human visual-attention psychology, pattern interrupts, cognitive load management, and psychoacoustic soundtrack engineering (tension drones, strategic silence drops, frame-accurate Foley, and sidechain ducking) to short-form animated videos."
---

# Viewer Psychology & Soundtrack Engineering

## 1. Visual Attention & Retention Rules
- **0–2s Pattern-Interrupt Hook**: Never open on a slow fade-in or static establishing shot. Start immediately with motion, a bright focal contrast, or an open curiosity loop in frame 1.
- **2–4s Micro-Interrupts**: To defeat neural habituation ("dopamine dip"), introduce a purposeful visual or auditory shift every 2–4 seconds: camera push/whip, character expression swap, prop reveal, speed-lines, or lighting flash.
- **Dual-Coding Subtitles**: Keep subtitles concise (1–2 short lines, high contrast, safe bottom margin). Animate entry with a subtle scale/fade pop without overwhelming foveal vision.
- **Seamless Loop Ending**: When possible, tie the closing visual/line back to the opening hook or leave a strong emotional echo.

## 2. Audio & Soundtrack Psychology
- **Invisible Emotional Arc**:
  - *Hook (0–2s)*: Immediate percussive hit or whoosh to trigger the orienting response.
  - *Rising Tension*: Low sub-bass drone + accelerating rhythmic pulse (tabla/dholak/drums) as stakes climb.
  - *Strategic Silence Drop*: Cut music/percussion for `0.30s–0.45s` immediately before the climax or punchline so the brain leans into the vacuum.
  - *Payoff / Resolution*: Full warm harmonic chord + temple bell / chime on impact.
- **Tactile Foley**: Sync whooshes, footsteps, wind rush, thunder cracks, and prop impacts to the exact visual action timestamp.
- **Sidechain Audio Ducking**: Compute the voiceover RMS envelope and duck music/ambience to `35–45%` during speech so dialogue stays effortless to parse (`mean_volume` ~ `-16` to `-20 dB`, `max_volume` <= `-1.0 dB`).
