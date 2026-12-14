---
name: voice-acting-emotion-director
description: "Direct multi-character and emotional TTS voiceovers with per-line pitch, rate, and pause curves for rage, whisper, sorrow, and divine command, plus tight dual-speaker dialogue timing."
---

# Voice Acting & Emotion Director

## 1. Never Use Flat Monotone Narration
Split scripts into **emotional beats** and synthesize each beat separately with tailored `edge-tts` parameters before concatenating with exact pause gaps:

| Emotion / Role | Rate | Pitch | Pause After | Use Case |
| --- | --- | --- | --- | --- |
| **Deep Narrator** | `-5%` | `-5Hz` | `0.25s` | Epic mythology storytelling |
| **Villain Rage / Roar** | `+4%` | `-8Hz` | `0.15s` | Threats, arrogance, pillar challenge |
| **Child / Devotee Sorrow** | `-8%` | `+6Hz` | `0.35s` | Innocent faith, pleading, tears |
| **Divine Command** | `-10%` | `-10Hz` | `0.45s` | Final moral, revelation, blessing |
| **Fast Explainer Hook** | `+6%` | `+0Hz` | `0.15s` | AI/tech hooks & punchlines |

---

## 2. Dual-Speaker & Interactive Pacing
- **Distinct Timbres**: Pair contrasting voices (e.g., deep male `hi-IN-MadhurNeural` or `en-US-AndrewNeural` vs. warm female `hi-IN-SwaraNeural` or bright `en-US-AvaNeural`).
- **Tight Turn-Taking**: Use `0.12s–0.20s` gaps between rapid back-and-forth dialogue (never `0.8s+` dead air).
- **Pre-Climax Breath**: Always insert a `0.35s–0.45s` pause + music silence drop immediately before the climax line.

---

## 3. Pre-Flight Voice QA
- [ ] Does every speaker/character have a distinct voice or pitch/rate profile?
- [ ] Are emotion shifts audible between calm, threat, and climax?
- [ ] Are silence gaps trimmed so there is zero unintended dead air?
