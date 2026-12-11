---
name: tholu-bommalata-gods
description: Design and generate authentic Andhra Pradesh Tholu Bommalata (translucent perforated leather shadow-puppetry) characters for Hindu deities (Shiva, Vishnu, Ram, Hanuman, Krishna, Durga, Ganesha), sages, and forest/temple props with consistent iconography, brass-pin joints, and clean transparent cutouts.
---

# Tholu Bommalata Hindu Gods Character Creator

## 1. Authentic Visual Grammar
- **Medium**: Translucent, hand-painted goat/deer leather shadow puppets lit from behind by warm oil lamps (`#FFCE62`).
- **Traditional Pigments**:
  - Crimson Red: `#B91C1C` (dhotis, borders, damaru, tilak)
  - Turmeric Yellow: `#EAB308` (crowns, dhotis, ornaments, halo)
  - Leaf Green: `#15803D` (forest canopies, garlands, sage garments)
  - Indigo / Celestial Blue: `#1D4ED8` / `#386CB2` (Shiva, Vishnu, Ram, Krishna skin)
  - Warm Ochre / Terracotta: `#D69852` (Sages, Hanuman, Devi, Ganesha)
  - Deep Leather Outline: `#180E0A` (`3–5px` bold outer contour)
  - Brass Pin Rivets: `#F5B22A` (visible at shoulders, elbows, wrists, hips, knees)
- **Perforations**: Punch regular dot-patterns (`3–4px` holes) along crown rims, dhoti hems, necklaces, mandalas, and tree canopies so warm backlighting passes through.
- **Respect & Granth Consistency**: Deities, sages, and vahanas never wear mocking expressions, trip, or appear in gory scenes. Lock each character's crown, skin pigment, garment, and attributes across every shot.

## 2. Deity Iconography Reference

| Deity | Skin Pigment | Crown / Hair | Garment | Signature Attributes |
| --- | --- | --- | --- | --- |
| **Shiva (Bhikshatana)** | Indigo-blue (`#386CB2`) | *Jata* bun + **Crescent Moon** + **Third Eye** | Tiger-skin + crimson wrap | Trishul, Damaru, Begging Bowl (*bhiksha-patra*), Rudraksha |
| **Vishnu** | Celestial blue | Tall golden *Kirita Mukuta* | Yellow *Pitambara* | Shankha (conch), Sudarshana Chakra, Gada, Padma |
| **Ram** | Indigo-blue | Golden *Mukuta* (or *Jata* in exile) | Yellow/saffron dhoti | Kodanda Bow & Quiver |
| **Hanuman** | Warm ochre-tan | Golden *Mukuta* with emerald gem | Saffron dhoti | Gada (mace), curly tail |
| **Krishna** | Peacock-blue | *Mor-pankh* (peacock feather) crown | Yellow *Pitambara* | Bansuri (flute) |
| **Durga / Devi** | Radiant golden-ochre | Ornate golden *Mukuta* | Crimson sari + gold border | Trishul, Chakra, Lotus, Lion (*Simha*) |
| **Ganesha** | Terracotta-ochre | Golden crown | Crimson/yellow dhoti | Elephant head, *Modaka*, *Ankusha*, *Pasha* |

## 3. Workflow A: AI Character Sheet + Clean Cutout
1. Generate a multi-pose character sheet on a plain warm cream parchment background (`#EDE0C8`) with **no overlapping limbs**:
   > *"Traditional Andhra Pradesh Tholu Bommalata leather shadow puppet character sheet of [DEITY], intricately perforated translucent leather cutout with punched pinhole patterns, rich crimson red, turmeric yellow, leaf green and indigo pigments, bold dark-brown contours, visible brass-pin joints at shoulders/elbows/knees, plain flat warm cream parchment background, full body head-to-feet, no text, no 3D CGI."*
2. Slice and alpha-mat cleanly using flood-fill parchment removal (`slice_sprites.py` pattern: measure top-left parchment RGB, flood-fill exterior + interior closed pockets below the head/beard line).

## 4. Workflow B: Pure-Code Perforated Leather Rig
When image generation is unavailable or zero-cost determinism is required, draw layered RGBA sprites in Python/Pillow (`tholu_engine.py` pattern) with punched perforation rings, brass-pin rivets, and articulated limb pivots.
