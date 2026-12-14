---
name: character-rig-optimizer
description: "Design and animate @MythologyRetold-x8r style SVG/Bezier character rigs with smooth linear/radial gradients, vertical split-tone lighting, multi-jointed skeletal limbs, blinking, RMS lip-sync, folded namaste hands, and expressive tears."
---

# Character Rig Optimizer

## 1. Visual Fidelity Rules (Matching `@MythologyRetold-x8r`)
- **SVG Bezier & Gradients**: Use true SVG `<path>`, `<linearGradient>`, `<radialGradient>`, and `feDropShadow` filters instead of raw integer-pixel polygons.
- **Vertical Split-Tone Lighting**: Split every face, neck, and torso along `x = 0` with a lit warm side on the left (`opacity 1.0`) and a deep atmospheric shadow side on the right (`#090612` overlay at `35%–45%` opacity).
- **Ornate Detail Checklist**:
  - Faceted crown (*Mukuta*) with central gem
  - Pectoral/clavicle shading polygons
  - *Bajuband* armbands with diamond gems + *Kundal* earrings
  - Sacred *Janeu* thread, 3 horizontal *Vibhuti* ash lines, and Rudraksha mala beads
- **Continuous Motion**:
  - Multi-jointed arms (shoulder -> elbow -> wrist) for mace swings, *namaste* folds, and gestures
  - Natural `0.14s` blinks every `3.0s` + RMS-driven lip-sync mouth + animated tear drops
