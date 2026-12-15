---
name: sarcasm-humor-timing
description: "Automate comedic and sarcastic timing in 100% open-source 2D Reels (FFmpeg + pydub) using [DEADPAN] silence beats (T_deadpan = clamp(0.45 + 0.04*N, 0.55, 1.15) with hard BGM mute), [CUTOFF] -160ms negative-gap interruptions, [DRY_ROAST] -2.0 semitone 4:1 compressed vocal flattening, and Rule-of-3 speed escalation."
---

# Sarcasm & Comedic Timing Engine

## 1. The 4 Mathematical Laws
1. **Deadpan Silence Beat (`[DEADPAN]`)**:
   `T_deadpan = clamp(0.45 + 0.04 * N_words, 0.55s, 1.15s)`. Hard-mute BGM (`-60 dB` silence) and hold the listener's face with a slow `1.00 -> 1.06` zoom + `eyes_unimpressed`.
2. **Comedic Interruption Overlap (`[CUTOFF]`)**:
   Overlap the previous speaker's tail by `-160ms` (`-0.12s` to `-0.22s`) and fire `record_scratch.wav` at `-40ms`.
3. **Rule of 3 Pacing Escalation**:
   Beat 1 `1.05x` (`length_scale=0.95`, `0.18s` pause) -> Beat 2 `1.15x` (`length_scale=0.87`, `0.14s` pause) -> Beat 3 `0.96x` (`length_scale=1.04`, `0.75s` deadpan beat).
4. **Sarcastic Prosody (`[DRY_ROAST]`)**:
   Drop pitch `-2.0` semitones (`asetrate=sr*0.8909,aresample=sr,atempo=1.1225`) + `acompressor=threshold=-18dB:ratio=4:attack=10:release=120` to flatten cheerful TTS spikes.

---

## 2. Script Tag Matrix
- `[DEADPAN]`: `0.75s` BGM hard-mute before line + `1.00 -> 1.06` zoom + `eyes_unimpressed`
- `[CUTOFF]`: `-160ms` negative-gap overlap + `record_scratch.wav` + `scale=1.08`
- `[DRY_ROAST]`: `-2.0 st` + `4:1` compressor + `eyes_unimpressed` + `2°` tilt + `vine_boom_soft.wav` + `450ms` landing pause
- `[FAKE_PRAISE]`: `+1.5 st` -> `-3.0 st` drop on final word
