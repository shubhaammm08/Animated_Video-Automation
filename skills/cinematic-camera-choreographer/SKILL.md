---
name: cinematic-camera-choreographer
description: "Direct dynamic 9:16 camera motion including dolly push-ins, whip pans, Dutch angles, multi-plane parallax tracking, damped spring screen-shake on impacts, and rule-of-thirds framing so shots never look static."
---

# Cinematic Camera Choreographer (9:16)

## 1. Shot Framing & Rule of Thirds
- Never center every shot identically at `scale=1.0, x=0, y=0`.
- Alternate between:
  - **Extreme Close-Up (ECU)**: Eyes/brow/mouth (`scale 1.4–1.7`), `y` centered on `680–780`.
  - **Medium Hero Shot**: Chest-up (`scale 1.05–1.2`), `x` offset `±90px` for rule-of-thirds tension.
  - **Wide Establishing / Archway**: Full figure + environment (`scale 0.85–0.95`), showcasing depth layers.
- **Dutch Angle (`±3° to ±7°`)**: Use during villain arrogance, dread, or sudden shock; snap back to `0°` on divine resolution.

---

## 2. Continuous Camera Motion Curves
Every shot > `1.5s` must have continuous subtle motion (use smooth ease-in-out or cubic curves, never linear robotic jerks):
- **Slow Push-In (Tension)**: `scale 1.0 -> 1.14` over `3–5s`.
- **Pull-Back Reveal**: `scale 1.25 -> 0.95` to reveal scale (e.g., deity emerging from pillar).
- **Whip Pan Transition (`0.22s`)**: Fast horizontal translate (`+1080px` -> `0px`) with directional blur between opposing characters.
- **Parallax Multipliers**:
  - Far sky/mountains: `0.15x` camera delta
  - Midground archways/trees: `0.45x` camera delta
  - Hero character: `1.0x` camera delta
  - Foreground embers/silhouettes: `1.35x` camera delta

---

## 3. Impact Screen-Shake Physics
On any physical strike, thunderclap, or transformation:
```python
# Damped harmonic shake for t_since_impact >= 0
amp = max_px * math.exp(-7.5 * t_since_impact)
dx = amp * math.sin(42.0 * t_since_impact)
dy = amp * math.cos(53.0 * t_since_impact) * 0.7
```
- Light hit: `max_px = 14`, Medium smash: `max_px = 28`, Cataclysmic reveal: `max_px = 42`.

---

## 4. Pre-Flight Camera QA
- [ ] Do consecutive shots vary framing (`ECU` / `Medium` / `Wide`) instead of repeating the same zoom?
- [ ] Does every shot have continuous camera drift or parallax?
- [ ] Are impact beats paired with damped spring shake rather than instant jumps?
