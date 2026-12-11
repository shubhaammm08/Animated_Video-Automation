# Production workflow reference

Use this as a practical stage gate for animated video projects.

## Stage A — Brief
Create `brief/production-brief.md` with audience, objective, format, duration, platform, language, style, references, budget, deadline, and deliverables.

## Stage B — Script and timing
Create `script/script.md`. Estimate spoken-word timing realistically; as a rough planning aid, narration often falls around 120–160 words per minute, but delivery style and language vary. Leave room for visual comprehension and pauses.

## Stage C — Storyboard
Create `script/shot-list.csv` with columns:
`scene,shot,duration_seconds,narration,on_screen_text,visual_action,camera,audio,transition,assets,continuity_notes`.

## Stage D — Animatic
Use simple shapes, stills, and scratch audio to validate pacing before detailed animation. Get approval on major creative direction before costly production.

## Stage E — Production
Build reusable characters, environments, props, and motion systems. Keep a visual bible and asset log. Render previews at low quality first.

## Stage F — Post-production
Edit, mix sound, add captions, titles, and color finishing. Check the complete sequence at normal playback speed.

## Stage G — Delivery
Provide the final export, editable project, source assets where permitted, subtitles/transcript if requested, and a short QA report. Include licenses/attributions for third-party material.

## Tool selection notes
- Remotion: strong for React-driven, template-based, data-driven videos.
- Blender: strong for 3D and capable of 2D/motion-graphics workflows.
- Manim: strong for mathematical and technical explainers.
- DaVinci Resolve / Kdenlive: editing and finishing.
- FFmpeg: conversion, probing, and repeatable media processing.
- AI generation tools: useful for ideation and selected assets; inspect all outputs for continuity and licensing.

Tool availability and pricing change. Verify current official documentation and installed versions before choosing.
