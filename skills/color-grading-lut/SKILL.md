---
name: color-grading-lut
description: "Apply cohesive color grading, warm-vs-cool contrast palettes, radial bloom/glow compositing, vignette falloff, and FFmpeg curves/eq polish for cinematic 9:16 animated shorts."
---

# Color Grading & Mood LUT

## 1. Scene Palette Discipline (Warm vs. Cool Contrast)
Never mix random uncalibrated RGB colors across characters and backgrounds:
- **Divine / Heroic Climax**: Deep Royal Indigo (`#0B081A`) + Molten Gold (`#FFB830`) + Warm Ivory (`#FFF3D1`).
- **Villain / Threat**: Obsidian Slate (`#0E1118`) + Crimson/Ember (`#B8292F`) + Amber Rim (`#FF7A1A`).
- **Devotion / Calm**: Midnight Teal (`#071E26`) + Cyan Glow (`#4CE0D2`) + Soft Silver.
- **Tech / AI Explainer**: Deep Navy (`#0A0F1E`) + Electric Cyan (`#00E5FF`) + Crisp White (`#F4F7FB`).

---

## 2. Atmospheric Compositing Passes
- **Radial Bloom / Halation**: Duplicate bright light sources (eyes, trident, sun, lightning) onto a blurred additive/screen layer (`blur 18–35px`, `opacity 0.35–0.55`).
- **Edge Vignette**: Soft radial gradient from transparent center (`60%`) to `#05040A` at `55%` corner opacity to pull viewer focus to the center-upper subject.
- **Atmospheric Haze**: Subtle gradient band near the horizon/floor (`opacity 0.18–0.28`) to separate foreground characters from background walls.

---

## 3. FFmpeg Final Polish Chain
When finishing a render, apply subtle contrast & saturation cohesion without crushing blacks:
```bash
-vf "eq=contrast=1.05:saturation=1.08:brightness=0.01,vignette=PI/5"
```
*(Skip `vignette` if already rendered in HTML/SVG so corners don't double-darken.)*

---

## 4. Pre-Flight Color QA
- [ ] Does every scene use a dominant cool/dark backdrop behind a warm-lit focal subject (or vice versa)?
- [ ] Are pure `#000000` and `#FFFFFF` avoided in favor of rich tinted darks (`#090612`) and warm highlights (`#FFF6D6`)?
- [ ] Does the mood color shift clearly between calm, threat, and climax?
