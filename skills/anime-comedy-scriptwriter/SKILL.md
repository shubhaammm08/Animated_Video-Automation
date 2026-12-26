---
name: anime-comedy-scriptwriter
description: Writes non-obvious, character-driven anime/2D comedy Reel scripts with literal-misunderstanding hooks, Rule-of-Three misdirection, subtext banter, zero-exposition dialogue, and rotating scene-specific backgrounds (classroom, cafe, cockpit, rooftop) instead of repeating the same dark dev-cave.
---

# Anime Comedy Scriptwriter & Anti-Cliché Skill

Use this skill for **every** character-driven comedy Reel (especially *Zero Two & Hiro* / 2-3 character skits) so scripts never feel formulaic, obvious, or repetitive.

## 1. Banned Cliché Tropes (Never Repeat These!)
- ❌ *"I skipped Hello World and built a startup in 5 seconds"*
- ❌ *"40 syntax errors / 10,000 lines / 12,490 additions"* as the only joke
- ❌ *"I deleted staging / production is down"* on every single episode
- ❌ *"Tomorrow: [obvious next topic]"* trailer endings
- ❌ Repeating the same 4-beat `Setup -> Big Number -> AI Confesses -> Siren` formula
- ❌ Reusing the same dark `#0B0F19` dev-cave background across episodes

## 2. Comedy Craft Rules (Subtext, Misdirection & Escalation)
1. **Literal Misunderstanding / Absurd Logic Hook (`0:00–0:04`)**:
   - Open inside an unexpected, character-true misconception (e.g., Zero Two thinks `print("Hello World")` is texting the planet and wonders why it hasn't replied).
2. **Deadpan Reality Check + Pout/Deflection (`0:04–0:13`)**:
   - Straight-man (`Hiro`) gives a grounded 1-line reality check; chaos-gremlin (`Zero Two`) doubles down with emotional/absurd logic (*"Then who am I saying hello to? Myself? That's kinda sad, Darling."*).
3. **Rule-of-Three Escalation (`0:13–0:24`)**:
   - Instead of explaining a bug, **show** the consequence in real time (`while True: print("Darling")` -> laptop fan sounds like a jet engine -> `"How do I turn off the fan? It's floating."`).
4. **Understated Punchline (`0:24–0:30`)**:
   - End on a dry, defeated punchline or brief absurd HUD readout (`"CPU temperature: 104°C. Love levels: maximum."` -> Hiro's head hits the desk: `"Day one. We didn't even make it past line two."`).
5. **Inner Monologue / Thought Dialogue (`"inner_thought": true`)**:
   - For sincere or romantic subtext (e.g., Zero Two wanting to spend time with Hiro), use an inner-thought beat: **mouth stays closed (`mouthState = 0`)**, soft dreamy echo/reverb (`aecho=0.8:0.88:55:0.32`), glowing anime thought bubble + dreamy vignette, followed by her hiding it with a playful smirk out loud.
6. **Series Outro End-Card (`templates/zero2agent-outro/`)**:
   - Append a 4-second `outro_follow_cta` scene at the end of every episode showing `@zero.2agent` + `"FOLLOW FOR MORE ▶"` + `"NEXT PART"` badge while Zero Two teases the next episode.

## 3. Mandatory Duration, Action Shots & Background Variety
- **Consistent Reel Length (`60–90 seconds`)**: Target `60s–90s` (`65s–75s` sweet spot) so comedic setups have room to breathe, escalate, and pay off.
- **Action Shots & Camera Angle Changes Every `1.5–2.5s`**: Never leave a character in a static talking-head pose. Cut between:
  - **Live Typing / Over-the-Shoulder Terminal POV**: Show animated hands/keyboard and characters appearing live on the code editor (`print('Hello World')`, `while True:`).
  - **Wide Desk Establishing -> Tight Face Reaction -> Dutch Tilt -> Physical Action** (e.g., hovering/shaking laptop, head slam on desk).
- **Distinct Environments**: Every episode MUST use **distinct, story-matched environments** (never the same dark dev-cave twice in a row):
- **Sunny Anime Classroom / Study Desk**: Warm sky-blue window, drifting sakura petals, wooden desk, notebook & iced coffee.
- **Golden-Hour Rooftop / Cafe**: Warm sunset amber, railing, boba/coffee cups, city skyline silhouette.
- **White & Crimson Franxx Cockpit / Lab**: Clean white/crimson HUD lines, glowing telemetry, thermal warning gauges.
- **Minimal Manga-Panel Split**: Crisp white/cream manga gutters with ink halftones & dynamic speedlines.
