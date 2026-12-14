---
name: action-vfx-particles
description: "Add procedural 2D/SVG/Canvas VFX and impact physics including 2-frame hit flashes, flying stone/wood debris, jagged lightning arcs, rising fire embers, divine aura motes, anime speed-lines, and motion-blur trails."
---

# Action VFX & Particles

## 1. Impact Anatomy (The 3-Stage Hit Rule)
Never animate a punch, weapon strike, or pillar smash without all three stages:
1. **Anticipation (`0.18s–0.25s`)**: Limb pulls back, subtle glow charges at fist/weapon tip.
2. **Hit-Flash (`2 frames @ 30fps` = `0.067s`)**: Brief `#FFFFFF` / `#FFE885` radial flash (`opacity 0.65`) + expanding shockwave ring (`r: 20 -> 380px`).
3. **Follow-Through (`0.4s–0.8s`)**: Flying debris shards with gravity (`vy += g * dt`), rotational spin, and fading dust puffs.

---

## 2. Procedural Particle Systems
- **Divine Aura Motes**: 25–45 soft glowing circles (`r = 2–7px`, `#FFD86B` / `#FFF4C2`) drifting upward with sinusoidal horizontal sway (`sin(t * freq + phase)`).
- **Fire Embers & Sparks**: Fast upward velocity, slight curl, shrinking radius, color shift `#FFF3B0 -> #FF7B00 -> #8B1E00`.
- **Stone / Pillar Debris**: 12–20 irregular triangular/polygonal shards spawned at `impact_xy`, ejected with randomized outward velocity + angular spin + gravity.
- **Lightning / Energy Cracks**: Multi-segment jagged SVG `<path>` with `feGaussianBlur` glow + bright white core stroke (`2px`) inside a wider colored outer stroke (`6px`).

---

## 3. Speed-Lines & Motion Trails
- **Radial Anime Speed-Lines**: Thin tapered triangles around the outer `25%` perimeter during high-speed lunges or roars, flickering opacity every `2 frames`.
- **Weapon / Fist Ghost Trail**: 3 trailing afterimages at `t - 0.03s`, `t - 0.06s`, `t - 0.09s` with `opacity 0.35, 0.20, 0.08`.

---

## 4. Pre-Flight VFX QA
- [ ] Do physical impacts trigger a `2-frame` hit-flash + shockwave + debris?
- [ ] Are background particles subtle enough (`opacity <= 0.6`) not to clutter faces?
- [ ] Are particles deterministic (seeded RNG) so re-renders are reproducible?
