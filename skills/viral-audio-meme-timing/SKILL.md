---
name: viral-audio-meme-timing
description: "Deterministic open-source audio timing using librosa and pydub: onset beat-drop alignment (T_offset = max(0, T_drop - T_punchline)), 3-stage loudness envelope (-4dB intro / -20dB dialogue / -3dB punchline), pre-rolled micro-SFX (-60ms pop, -80ms thud), and ripple-shifted 0.8s-1.6s meme zoom insertions."
---

# Viral Music, SFX & Meme Timing Spec

## 1. Beat-Grid & Drop Alignment
- **Beat Duration**: `60 / BPM` | **1 Bar**: `240 / BPM`.
- **Start Offset**: Detect the song's peak onset drop `T_drop` via `librosa.onset.onset_strength()` and slice at `T_offset = max(0, T_drop - T_punchline)` so the drop lands exactly on the final punchline card.

---

## 2. Automated Pre-Rolled Micro-SFX
Place SFX earlier by `t_peak` (`T_insert = max(0, T_event - t_peak)`) so transients peak on the visual cut:
- **Chalkboard Card Change**: `ui_pop_wood.wav` at `-60ms`
- **Speaker Turn Flip** (`gap >= 0.15s`): `click.wav` at `-40ms`
- **Shock / Interruption (`?!`)**: `record_scratch_short.wav` at `-50ms`
- **Final Stamp / Punchline**: `stamp_thud.wav` at `-80ms`

---

## 3. Ripple Meme Splitter (`0.8s–1.6s`)
Never layer meme clips over talking characters. On `[MEME]` / `?!` shock beats:
1. Pause TTS at `T_split`.
2. Insert the `0.8s–1.6s` meme clip (`meme_shock.wav`).
3. Drive a `1.06x -> 1.18x` camera zoom-in on the reacting character during `[T_split, T_split + D_meme]`.
4. Ripple-shift all subsequent TTS lines, subtitle timestamps, and chalkboard cards by `+D_meme`.

---

## 4. 3-Stage Loudness Envelope
- **Intro Hook (`0.0s–1.5s`)**: `-4 dB` relative to voice
- **Active Dialogue (`1.5s .. T_punchline`)**: `-20 dB` ducked
- **Punchline & Outro (`>= T_punchline`)**: `-3 dB` boost
