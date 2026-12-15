---
name: master-production-guardrails
description: Permanent pre-flight rulebook and automated Python validation gate (preflight_guardrails.py) enforcing 2.5s micro-backstory hooks, 32-42s runtime caps, Piper TTS phonetic Hinglish normalization, 1-to-1 Romanized Hinglish captions at Y=1510px, immutable UI bounding boxes, and 7s visual cadence.
---

# Master Production Guardrails & Backstory Hook System (`100%` Open-Source)

Every future `9:16` Reel—regardless of which character duo or daily topic is loaded—must pass `skills/master-production-guardrails/preflight_guardrails.py` before rendering.

## 1. The 2.5-Second Micro-Backstory Hook Formula (`0.0s – 2.8s` Max)
- **No slow third-person narrator intros.** Start at `0:00` in-character with:
  1. **Character Premise (`1.0s`)**: Who they are & why they are here in 4–5 words (pulled from `backstory_hook` in `cast.json` / `script.json`).
  2. **Inciting Incident (`1.5s`)**: Drop the headline/topic immediately (`<= 20` words / `<= 3.2s`), ending with `record_scratch_short.wav` or `pop.wav`.

## 2. The 7 Zero-Mistake Guardrails
1. **Strict Runtime & Pacing Cap (`32s – 42s`)**: Piper TTS `length_scale = 0.82` (`~1.20x` speed), `150ms–180ms` inter-speaker gaps (`380ms` max for `[DEADPAN]`), `0ms` trailing silence on final clip for seamless infinite loop.
2. **Mandatory Phonetic Hinglish Normalization**: Run `sanitize_tts_script()` with `GLOBAL_PHONETIC_MAP` before Piper TTS so English loanwords (`fraud`, `law and order`, `exempt`, `safety`, `privacy`, `registrar`, `maintenance`, `walkout`, etc.) are pronounced cleanly, and replace trailing `हैं` to prevent nasal vowel glitches.
3. **1-to-1 Romanized Hinglish Caption Sync**: Captions must match the exact spoken Hinglish words (not English-only summaries), aligned via `faster-whisper` (`word_timestamps=True`) or proportional trim, max **3 words per chunk** at fixed `Y = 1510px` with `#FFE600` active highlight.
4. **Immutable UI Bounding Boxes (`1080x1920`)**:
   - Top-Right Badge (`SERIES #EP | TOPIC` or `VERDICT`): `X = 640..1020`, `Y = 85..145`
   - Chalkboard Header Card: `X = 60..1020`, `Y = 180..510` (min `35px` gap below badge)
   - PiP Sticker Receipts: `Y = 540..820`
   - Character Stage: `Y = 640..1360`
   - Bottom Hinglish Captions: `Y = 1510` (above `Y = 1660` UI safe zone)
5. **Pure Instrumental Audio + Auto-Ducking**: Zero-vocal CC0 BGM stems, `-20 dB` ducking under speech, `-3 dB` boost during `0.0s–2.5s` hook and final punchline.
6. **Mandatory Comedy & Transition SFX**: `pop.wav` (`-60ms` pre-roll) on card transitions; `record_scratch_short.wav` or `vine_boom_soft.wav` (`-50ms` pre-roll) on `[DRY_ROAST]` / `[DEADPAN]`.
7. **7-Second Visual Cadence**: Auto-inject `1.22x` `PUNCH_LEFT` / `PUNCH_RIGHT` whenever `7.0s` pass without a card change, PiP sticker, or camera punch-in.
