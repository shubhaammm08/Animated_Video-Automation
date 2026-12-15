---
name: viral-script-writer
description: "Write high-retention 9:16 animated video scripts for YouTube Shorts and Instagram Reels with 3-hook selection, open-loop stacking, emotion arc tagging, standalone script.json files, and an automated pre-render script linter."
---

# Viral Script Writer (9:16 Animated Shorts & Reels)

## 1. Core Writing Philosophy: Write for the Ear & the Eye Together
- **Zero Slow Intros**: Never start with *"Once upon a time..."*, *"In this video we will learn..."*, or *"Hello guys..."*. Open inside the tension, paradox, or visual climax.
- **Spoken Rhythm**: Write short, punchy clauses (max **10–14 words** per phrase). Read every line aloud mentally — remove tongue-twisters, passive voice, and filler adjectives.
- **Pacing Targets**:
  - **Dramatic Mythology**: ~2.2–2.5 words/sec (`30s` = 65–75 words, `45s` = 100–115 words, `60s` = 135–150 words).
  - **Fast Tech / AI Explainers**: ~2.5–2.8 words/sec (`30s` = 75–85 words, `45s` = 115–125 words).

---

## 2. Multi-Draft "3-Hook" Selection + Open-Loop Stacking
Before writing Scene 2, draft **3 distinct 3-second hooks** (`<= 12` words each) and pick the strongest one:
1. **Paradox Hook**: *"Not day, not night... yet death came!"*
2. **In-Media-Res Threat**: *"He raised his golden fist at the pillar — and mocked God!"*
3. **Contrarian / Hidden Truth**: *"AI doesn't paint — it only erases static noise!"*

### Open-Loop Stacking & Emotion Arc
- **Stack 2 Open Loops**: Do not resolve Hook #1 too early. Open a **second mystery** around `12–15s` before resolving the first.
- **Explicit Emotion Arc**: Tag every scene with an `emotion` (`Curiosity`, `Dread`, `Doubt`, `Confrontation`, `SilenceDrop`, `Awe`, `Goosebumps`) and avoid repeating the exact same emotion back-to-back.
- **Direct Character Dialogue**: For story/explainer reels with 2+ characters, keep `>= 30%` of scenes as direct character dialogue (not narrator-only summary).

---

## 3. Standalone `script.json` Workflow (Edit Before Rendering!)
Never bury scripts inside `generate_audio.py`. Store every project's script in `script.json` so the user can review and edit lines before TTS or animation:

```json
{
  "title": "Project Title",
  "genre": "mythology",
  "has_dialogue": true,
  "hook_candidates": [
    {"type": "paradox", "text": "...", "score": 9},
    {"type": "in_media_res", "text": "...", "score": 7},
    {"type": "contrarian", "text": "...", "score": 8}
  ],
  "selected_hook": "paradox",
  "open_loops": [
    {"id": 1, "opened_scene": 1, "resolved_scene": 5, "question": "Why did the strongest warrior forget his power?"},
    {"id": 2, "opened_scene": 2, "resolved_scene": 4, "question": "Who can cross 100 yojanas of ocean?"}
  ],
  "climax_silence_drop_scene": 5,
  "scenes": [
    {
      "id": 1,
      "role": "hook",
      "speaker": "narrator",
      "emotion": "Curiosity",
      "phrases": [
        {
          "text": "दुनिया का सबसे ताक़तवर योद्धा...",
          "words": ["DUNIYA", "KA", "SABSE", "TAKATAWAR", "YODDHA..."],
          "power": ["TAKATAWAR", "YODDHA..."],
          "rate": "-2%",
          "pitch": "-4Hz",
          "gain": 1.0,
          "gap": 0.14
        }
      ]
    }
  ]
}
```

---

## 4. Automated Script Linter (`lint_script.py`)
Always run the linter before synthesizing audio:
```bash
python skills/viral-script-writer/lint_script.py projects/<project>/script.json
```
The linter checks:
- `>= 3` `hook_candidates` drafted and Scene 1 hook `<= 12` spoken words.
- Every phrase `<= 14` words.
- Every scene has an `emotion` tag and no two consecutive scenes repeat the same emotion.
- `>= 30%` non-narrator dialogue scenes when `has_dialogue: true`.
- `climax_silence_drop_scene` is defined.
