---
name: dynamic-caption-designer
description: "Design high-retention kinetic captions for 9:16 shorts with spring-bounce word pops, multi-color keyword highlights, countdown/progress bars, and strict non-clashing Lower-Third safe zones."
---

# Dynamic Caption Designer (9:16)

## 1. Strict Safe-Zone Placement
- **Lower-Third Safe Zone (`y = 1560–1640` on `1080×1920`)**: Place captions below the character's torso/hands and above the bottom UI/like-button bar (`y > 1720`).
- **Never Overlap Faces or Props**: Characters occupy `y = 260–1480`; captions stay strictly at `y >= 1560`.

---

## 2. Typography & Chunking Rules
- **Chunk Size**: `2–4` words max per pop (`40–65%` screen width max, never wrapping to 3+ lines).
- **Font**: Bold geometric sans (`Poppins ExtraBold`, `Montserrat Black`, or `Noto Sans Devanagari Bold` for Hindi), `Fontsize = 64–74px`.
- **Contrast**: Thick dark outline (`Outline=4` to `5px`, `#080610`) + soft drop shadow (`Shadow=3`) so text pops over bright gold or dark indigo alike.

---

## 3. Kinetic Animation & Color Hierarchy
- **Spring-Bounce Pop**: Scale `85% -> 108% -> 100%` over the first `0.12s` of each chunk.
- **2-Color Emphasis**:
  - Default spoken words: Crisp Warm White (`#F8F8FA`)
  - Active/power word (`GOD`, `PILLAR`, `SMASHED`, `TRUTH`): Molten Gold (`#FFD23F`) or Electric Cyan (`#38F2FF`).
- **Optional Quiz / Explainer UI**: For interactive challenges, render a clean top progress/countdown bar (`y = 110–150`) with smooth width interpolation.

---

## 4. Pre-Flight Caption QA
- [ ] Are all caption chunks `2–4` words and readable in `< 0.5s`?
- [ ] Does the QA contact sheet confirm zero overlap with faces, crowns, or hands?
- [ ] Are key action/emotion nouns highlighted in Gold/Cyan?
