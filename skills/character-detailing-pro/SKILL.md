---
name: character-detailing-pro
description: "Elevate 2D/SVG/vector and stylized 3D character art with anatomy proportions, facial micro-detailing (iris catchlights, eyelid creases, cheekbone planes), layered drapery/ornaments, 3-pass material shading (matte skin, burnished gold, silk folds), and locked character model sheets."
---

# Character Detailing Pro

## 1. Silhouette & Proportion Hierarchy
- **Readability First**: Every character must be recognizable from silhouette alone before adding internal details.
- **Proportion Presets**:
  - **Heroic / Divine**: `1:6.5` head-to-body, broad shoulders, tapered waist, commanding posture.
  - **Sage / Elder**: `1:5.5` head-to-body, slightly bowed/calm stance, flowing beard & staff silhouette.
  - **Child / Stylized**: `1:4.0` head-to-body, larger expressive eyes, rounded cheeks.
- **3-Tier Detail Rule**:
  - *Primary* (60%): Torso, head, hair/crown, main drape.
  - *Secondary* (30%): Sash folds, armbands, beard/hair locks, weapon/prop.
  - *Tertiary* (10%): Gems, Rudraksha beads, Zari border trim, eye catchlights.

---

## 2. Facial Micro-Detailing (Zero Flat Faces)
- **Eyes**:
  - Upper eyelid thickness (`2.5–3.5px` dark stroke) + subtle upper-lid crease arc.
  - Sclera with soft top-edge shadow (never pure `#FFFFFF` flat).
  - Radial iris gradient + dark pupil + `2px` crisp white catchlight at `10 o'clock`.
  - Dynamic eyebrows: separate inner/mid/outer control points for calm, sorrow, shock, or rage.
- **Planes & Markings**:
  - Nose-bridge highlight + shadow-side nostril/cheekbone plane.
  - Ear contour with inner concha shadow + `Kundal` earring anchor.
  - Cultural markings: 3-line `Vibhuti`, `Tilak` / `Urdhva Pundra`, or `Third Eye` with outer glow halo.
- **Expression States**:
  - Define explicit mouth shapes for `calm`, `speaking_open`, `roar` (upper teeth/fangs + dark mouth cavity), `smirk`, and `humble`.

---

## 3. Costume, Drapery & Ornament Layering
- **Garment Depth**:
  - Layer order: `Base Skin` -> `Dhoti / Lower Garment` -> `Sacred Thread (Janeu)` -> `Diagonal Sash (Uttariya)` -> `Gold Zari Border` -> `Necklaces / Mala`.
  - Add 2–3 curved fold lines on sashes and sleeves so fabric wraps around the torso rather than looking pasted on.
- **Ornament Craftsmanship**:
  - **Mukuta (Crown)**: Multi-tiered faceted silhouette with central gem + specular glint.
  - **Rudraksha / Pearl Mala**: Individual shaded beads (`radialGradient`) with subtle drop shadow onto the chest.
  - **Bajuband & Kankana**: Wrap-around armbands and wristlets with diamond/lotus centerplates.

---

## 4. 3-Pass Material & Lighting Rules
1. **Base Gradient**: Warm-to-cool directional fill (never flat single hex).
2. **Core Shadow**: Vertical split-tone or side shadow (`#090612` at `35–45%` opacity) defining volume.
3. **Rim Light**: `1.5–2.5px` bright edge stroke (`#FFD86B` or `#7DF9FF`) on the backlit side.

| Material | Gradient / Finish Rule |
| --- | --- |
| **Skin** | Soft radial subsurface warmth on cheeks, knuckles, and collarbone |
| **Burnished Gold** | High-contrast 4-stop gradient (`#FFF6C4` -> `#E5A93B` -> `#9A6312` -> `#5C3606`) |
| **Silk / Cotton** | Matte base with soft diagonal highlight bands along folds |
| **Stone / Wood** | Low-saturation base + crisp edge bevels and subtle crack/grain lines |

---

## 5. Locked Model-Sheet Consistency
- Before rendering scenes, lock a `character_spec` dictionary containing exact **hex palette**, **crown/hair geometry**, **ornament count**, and **stroke weights**.
- Never change eye style, nose shape, jewelry count, or color temperature between close-ups and wide shots.

---

## 6. Pre-Flight Detail QA Checklist
- [ ] Do eyes have upper-lid strokes, iris gradients, and catchlights?
- [ ] Are skin, gold, and fabric visibly differentiated by shading/specular stops?
- [ ] Do sashes/garments have fold lines and border trim?
- [ ] Does the character have a clear rim-light edge separating them from the background?
- [ ] Are all facial markings, earrings, and necklaces consistent across every shot?
