---
name: articulated-2d-animator
description: "Render true frame-by-frame 30fps articulated 2D cartoon and stickman animations in Python (Pillow/NumPy/Cairo + FFmpeg) with joint kinematics, RMS-driven lip-sync, natural blinking, cloth/tail secondary motion, multi-layer parallax, and camera physics — zero static slideshows."
---

# Articulated 2D Animator

## Core Principle: Every Frame Moves
Never rely on static image Ken Burns pans. Draw and rig characters so limbs, heads, eyes, mouths, tails, and backgrounds animate continuously at `30 fps`.

## Rigging & Animation Primitives
1. **Two-Bone Limb Kinematics**:
   - Compute shoulder -> elbow -> wrist and hip -> knee -> ankle positions via trigonometric joint angles so arms/legs bend naturally during running, flying, pointing, and bracing.
2. **RMS-Driven Lip-Sync**:
   - Extract per-frame (`1/30s`) normalized audio amplitude from the voiceover WAV. Drive mouth openness (`0.0` closed line to `1.0` open oval) in sync with actual speech syllables.
3. **Natural Blinking & Micro-Expressions**:
   - Trigger `0.14s` eye blinks every `2.6–3.8s` (avoiding robotic regularity) and interpolate eyebrow tilt/eye scale for curiosity, shock, determination, and joy.
4. **Secondary Motion**:
   - Apply sinusoidal phase-lagged waves to tails, capes, dhoti hems, and hair tufts based on character velocity.
5. **3-Layer Parallax & Camera Physics**:
   - Scroll distant sky/mountains (`0.15x`), midground clouds/trees (`0.55x`), and foreground ground/effects (`1.0x`) independently.
   - Add speed-lines during fast flight, ease-in-out camera tracking on the hero, and damped spring camera shake on impacts.
