---
name: "mytho-animator"
description: "Make a 2D animated Hindu mythology video in code, start to finish: story idea, GRANTH CHECK, voice-over sync, consistent characters, rendered MP4. 2D flat-painted deities and ancient Indian backgrounds, drawn and animated with Python code — no video model, no AI video credits. Works with Claude (skill) or free on your phone with Gemini Task Mode. Use for Shiv Puran, Ramayan, Mahabharat, Krishna leela or any mythology story video."
---

# mytho-animator — 2D Mythology Animation Skill

> **Published 3 Dec 2026 by Raj (@i.raj1801).** The original free pack is DEAD
> (see Sources below), so this skill is a reconstruction + enhancement, not the
> original file.

## Sources and honesty note

- Original tutorial: "Make Viral Mythology Ai Videos using Claude + Gemini for Free!"
  — AI Babaji, https://www.youtube.com/watch?v=F6WH6JK93UM (9:42, uploaded 20 Nov 2026).
- Original free pack: https://files.catbox.moe/2tv714.zip — **DEAD, verified 1 Dec 2026
  (curl HTTP 000, 0 bytes, 2 attempts) and re-checked 2 Dec 2026.** The pack's SKILL.md,
  Claude Master Prompt, Story Prompt and Thumbnail Prompt could NOT be retrieved.
- What IS verbatim here: the **Gemini 4 Argon Master Prompt**, copied word-for-word from
  the tutorial's public YouTube description (read 2 Dec 2026, 07:15 IST). It is quoted
  in full in "The Gemini master prompt" below, credited to AI Babaji.
- What is RECONSTRUCTED (not verbatim): the 4-step workflow, the style rules, the
  GRANTH CHECK idea and the 10 topic starters. These follow the tutorial's description
  and the video itself; they are labelled as reconstructed wherever they appear.
- What is ADDED by us (enhancement, per Raj's skill-to-GitHub rule): the approval gates,
  the 9:16 reel-first option, the character sheet, the save-worthy HOW card, and the
  free-path note (Gemini Task Mode on the phone, ₹0).
- Credit: original concept and master prompt by AI Babaji. Enhanced and maintained by
  Raj (@i.raj1801). If the original pack comes back online, link to it as the source.

## The free path (read this first)

- **₹0 path: Gemini Task Mode on your phone.** Paste the Gemini master prompt below +
  the 2 reference videos, then send your voice-over + script, one part at a time.
  No Claude subscription needed, no video-model credits.
- **Claude path:** the same workflow as a Claude Skill (mytho-animator). Claude may
  need a paid plan — that is the only cost in the whole workflow, and the Gemini
  path avoids it entirely.
- A film is built in parts (usually 10 parts) and joined at the end. Long videos
  take agent time + patience; that is normal, not a failure.

## The workflow: 4 steps, with gates

Stop at every gate and wait for the user's answer. A wrong story wastes a script,
a wrong character sheet wastes a whole render.

| Step | Name | You deliver | Then wait for |
|---|---|---|---|
| 1 | KAHANI (story) | 10 topic ideas + script + GRANTH CHECK table | the user's pick + script approval |
| 2 | AAWAZ (voice) | voice-over plan (one audio file + exact script text per part) | the audio + script files |
| 3 | CODE SE VIDEO | character sheet, then the rendered MP4 per part | character-sheet approval, then the MP4 |
| 4 | JODNA (join) | the joined full video, transitions included | the final watch-through |

If the user arrives mid-way (already has a story, a script or a voice-over), start at
the matching step and keep the remaining gates.

## Step 1 — KAHANI: story + GRANTH CHECK (reconstructed)

Offer 10 topic ideas first. These starters are OURS (the original pack's 10 topics
were inside the dead pack and could not be retrieved) — swap in the user's own story
any time:

1. Shiv Puran — Samudra Manthan: the churning of the ocean, halahala and Neelkanth
2. Shiv Puran — Shiva and the crescent moon: why the moon lives on Shiva's head
3. Ramayan — Ram and the bridge to Lanka: the stones that floated
4. Ramayan — Hanuman brings the Sanjeevani herb
5. Mahabharat — Krishna's Geeta to Arjun on the battlefield
6. Krishna leela — Kaliya and the Yamuna: the serpent under Krishna's feet
7. Krishna leela — the butter thief: Makhan Chor
8. Shiv Puran — Shiva drinks the poison to save the worlds
9. Ramayan — Sita's agnipariksha: what the granth actually says
10. Mahabharat — Karna's promise: loyalty that cost him everything

For the picked story, write the script FIRST, then run GRANTH CHECK before any
scene is drawn:

| Story claim in the script | Granth + chapter/verse (or "not found") | Verdict: keep / fix / drop |
|---|---|---|
| (one row per claim) | | |

Rules: a claim with no granth source is FIXED or DROPPED, never animated as fact.
Never add story events, dialogue or text that are not in the approved script.
Deities are always shown respectfully.

## Step 2 — AAWAZ: voice

- The user records the voice-over, one part at a time (a 10-minute katha is ~10 parts).
- Per part, collect TWO files together: `PARTn.MP3` + `PARTn.TXT` (the exact script of
  that audio, word for word). Never render a part from audio alone — the script is
  what the scenes are timed to.
- Aspect ratio is chosen per video, stated at the end of the script:
  **9:16 (1080x1920) for reels/shorts** (recommended) or 16:9 (1920x1080) for YouTube.

## Step 3 — CODE SE VIDEO: character sheet, then render

Before rendering, make a character sheet and get it approved: every deity/character
with face, skin colour, costume and ornaments fixed. **Characters stay the SAME in
every scene** — same face, same colours, same costume. If a character drifts between
scenes, stop and fix the sheet, not the render.

Then, per part, follow the Gemini master prompt below (or the Claude skill equivalent):

### The Gemini master prompt (VERBATIM, from the tutorial's public description)

> (Task mode. Poora paste karo + pack ki 2 reference videos)
>
> You are an expert Python animation engineer. Your job is to create a finished MP4
> video by WRITING AND RUNNING PYTHON CODE. Do not answer with only text or only a
> plan - the final output of this task MUST be an .mp4 file.
>
> STYLE
>
> Study the 2 attached reference videos: copy their visual style (2D flat painted
> mythology characters, clean outlines, warm divine light, glow, particles, ancient
> Indian backgrounds, smooth slow camera moves, soft transitions). Do not copy their
> story.
>
> Characters stay the SAME in every scene (face, skin colour, costume, ornaments).
> Deities are always shown respectfully.
>
> WHAT I WILL SEND NEXT
>
> One audio file (my voice-over for one part of the story)
> The EXACT script of that audio
> The aspect ratio at the end of the script: 16:9 (1920x1080) or 9:16 (1080x1920)
>
> When you have read this prompt and the reference videos, reply only: "Ready -
> please send the audio, its exact script and the aspect ratio."
>
> HOW TO BUILD (after I send them)
>
> 1. Read the audio length. Detect the pauses (silence) in the audio and match every
> sentence of the script to its time range, so every scene starts and ends with its
> sentence.
> 2. Make a scene list: one scene per sentence or per 2 short sentences, each 3-8
> seconds, with the character(s), action, background and camera move.
> 3. Draw every character and background in code (shapes, gradients, layers) and
> animate them with parallax, slow push-ins, blinking, cloth / hair sway, light rays,
> particles.
> 4. Render all frames at 30 fps in the chosen aspect ratio, add my audio as the
> soundtrack (do not change the audio), and export H.264 MP4.
> 5. Check the MP4: length equals the audio length, every scene matches its sentence,
> no black frames. Fix and re-render if needed.
> 6. Give me the MP4 file.
>
> RULES
>
> Never add story events, dialogue or text that are not in my script.
> No subtitles or on-screen text unless my script says so.
> If something fails, fix the code and try again; never stop with only text.

### Style rules (reconstructed from the tutorial + master prompt)

- 2D flat painted characters, clean outlines, warm divine light, glow, particles,
  ancient Indian backgrounds, smooth slow camera moves, soft transitions.
- One scene per sentence or per 2 short sentences, each 3–8 s.
- Draw every character and background in code (shapes, gradients, layers); animate
  with parallax, slow push-ins, blinking, cloth/hair sway, light rays, particles.
- Render 30 fps; add the audio as soundtrack (do not change the audio); export
  H.264 MP4.
- Check: length = audio length, every scene matches its sentence, no black frames.

## Step 4 — JODNA: join the parts

Join the 10 parts in order with soft transitions. Watch the full video once: every
scene must match its sentence, characters must not change mid-story, and there must
be no black frames. Fix and re-render a part if needed — never ship a part you have
not watched.

## Thumbnail prompt (reconstructed — the original was inside the dead pack)

- One divine moment from the story, the main deity large and centred, warm glow,
  2–3 words of Hindi text at most, high contrast at phone size. Make 3 options;
  the user picks one.

## Limits (say these in the guide, never hide them)

- The original pack link is dead; this skill is a reconstruction from the public
  tutorial description, not the author's own files.
- Claude's path may need a paid plan; the Gemini phone path is free.
- A film takes agent time + tokens, and long videos are built in parts and joined.
- Gemini Task Mode needs the reference videos + the master prompt pasted each time.
