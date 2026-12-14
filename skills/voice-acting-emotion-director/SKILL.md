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

## 2. Micro-Chunked Real-Speech Synthesis & Character Vocal EQ
Never synthesize an entire emotional speech as one flat TTS call. Instead:
1. **Split into Micro-Phrases**: Break lines into `2–6` word emotional beats (e.g., `"रुको पवनपुत्र!"` `[0.10s]` `"भूल गए?"` `[0.12s]` `"जागो!"`) with per-phrase `rate`, `pitch`, and `+1.5 to +2.5 dB` climax emphasis.
2. **Distinct Character EQ Profiles** (even when sharing a base neural voice):
   - **Narrator**: Warm chest (`180Hz +3.2dB`) + subtle hall reverb (`aecho=0.8:0.88:35:0.15`).
   - **Young Hero / Devotee**: Tighter `highpass=95`, brighter presence (`2800Hz +3.0dB`), minimal room echo.
   - **Elder / Commander**: Deep chest (`135Hz +4.5dB`), softened highs (`3800Hz -2.0dB`), commanding rate (`-9%`).
3. **Tight Turn-Taking**: Use `0.10s–0.18s` gaps between opposing speakers so dialogue feels reactive and alive.

---

## 3. Pre-Flight Voice QA
- [ ] Does every speaker/character have a distinct voice or pitch/rate profile?
- [ ] Are emotion shifts audible between calm, threat, and climax?
- [ ] Are silence gaps trimmed so there is zero unintended dead air?
