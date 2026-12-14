---
name: expressive-character-voices
description: "Cast and synthesize expressive open-source character voices using GitHub TTS models (resemble-ai/chatterbox, harrrshall/hinglish-tts, SWivid/F5-TTS, hexgrad/kokoro, fishaudio/fish-speech) with stereo panning, emotion tags, and organic plucked/ambient BGM instead of raw sine-wave pulses."
---

# Expressive Character Voices & Organic Audio

## 1. Open-Source GitHub Voice Engines (Free & Local/Self-Hostable)

| Engine / Repo | Best For | Key Strength |
| --- | --- | --- |
| **`resemble-ai/chatterbox`** | Expressive English & Multilingual acting | Emotion exaggeration slider, paralinguistic cues, zero-shot cloning |
| **`harrrshall/hinglish-tts`** | Hindi-English code-mixed (*Hinglish*) | Built on `IndicF5` + `IndicXlit`; `3–10s` zero-shot Indian voice cloning |
| **`SWivid/F5-TTS`** | Multi-character dramatic acting | Flow-matching DiT zero-shot cloning with speed & prosody control |
| **`hexgrad/kokoro`** (`Kokoro-82M`) | Fast local English multi-voice casts | `82M`-param lightweight model, crisp multi-accent character voices |
| **`fishaudio/fish-speech`** | Multilingual expressive storytelling | VQGAN vocoder + emotion markers & cross-lingual cloning |
| **`edge-tts`** (Fast Fallback) | Zero-GPU instant Hindi/English synthesis | Pair with `cinematic-audio-mastering` EQ/compressor/reverb |

---

## 2. Character Casting & Stereo Spatialization
- **Distinct Timbres Per Role**: Never use one flat voice for Teacher + Student or Hero + Villain. Cast contrasting pitch/age/gender timbres.
- **Stereo Dialogue Separation**: Mix final output in **2-channel stereo (`44.1 kHz`)** and pan speakers subtly (`Teacher: -15% L`, `Student: +15% R`, `Narrator: Center 0%`) so dialogue feels spatial and alive.

---

## 3. Organic Music Rules (No Raw Sine-Pulse Thumps)
- **Avoid Repetitive Raw Sine Sweeps**: Never trigger a raw `110Hz -> 50Hz` sine thump every `0.45s` over an entire video — it fatigues the ear.
- **Use Harmonic / Plucked Synthesis or CC0 Stems**:
  - Use **Karplus-Strong plucked strings** (delay-line filtered noise bursts) for gentle rhythmic arpeggios.
  - Use **low-pass filtered warm pads** (`cutoff <= 450 Hz`, subtle `0.2 Hz` swell) at `-24 dB` under voiceover.
  - Reserve heavy sub-bass booms strictly for `1–3` climax/impact moments (`twist_t`, `impact_t`, `reveal_t`).

---

## 4. Pre-Flight Voice & Mix QA
- [ ] Are speakers clearly distinguishable by timbre and subtle stereo panning?
- [ ] Is the BGM free of repetitive raw sine-wave thumps?
- [ ] Does `volumedetect` show `mean_volume` between `-16 dB` and `-21 dB` with `max_volume <= -1.0 dB`?
