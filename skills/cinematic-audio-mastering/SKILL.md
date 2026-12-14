---
name: cinematic-audio-mastering
description: "Produce studio-mastered narration and soundtracks using Edge-TTS + FFmpeg EQ, compression, subtle hall reverb, multi-layered orchestral pads, Taiko/dholak percussion, Shankh conch swells, and -16 LUFS broadcast mastering."
---

# Cinematic Audio Mastering

## 1. Voice Mastering Chain (FFmpeg)
Avoid raw dry TTS. Process narration through:
- High-pass filter at `80 Hz` (`highpass=f=80`)
- Warmth boost at `180 Hz` (`equalizer=f=180:t=q:w=1.2:g=3`) + presence clarity at `3200 Hz` (`g=2.5`)
- Gentle compression (`acompressor=threshold=-18dB:ratio=3:attack=10:release=120`)
- Subtle room/hall tail (`aecho=0.8:0.88:35:0.18`)

## 2. Layered Score & SFX
- **Orchestral Pad**: Detuned low cello/tanpura harmonics (`D2`, `A2`, `D3`, `F3`) with slow LFO breath.
- **Tactile Impacts**: Deep Taiko war-drums, *Shankh* (conch) harmonic swells, temple bell overtones, and sub-bass + filtered noise shatters.
- **Dynamic Mix**: Duck music to `32–38%` under speech; enforce `mean_volume` between `-16 dB` and `-19 dB`, `max_volume <= -1.0 dB`.
