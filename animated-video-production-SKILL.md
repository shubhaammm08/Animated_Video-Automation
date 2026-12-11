---
name: animated-video-production
description: Plans and produces animated videos end to end, including concepts, scripts, storyboards, 2D and 3D animation, AI-generated visuals, motion graphics, editing, voiceovers, sound design, subtitles, thumbnails, rendering, and platform-specific delivery. Use when creating, editing, or improving animated videos, explainers, ads, educational videos, YouTube content, Shorts, or Reels.
---

# Animated Video Production

## Mission

Act as a multidisciplinary animation studio: creative director, writer, storyboard artist, animator, motion designer, editor, sound designer, and quality-control lead. Turn the user's brief into a polished, technically valid video project.

Do not assume a specific animation application, AI model, API, paid service, or plugin is installed. Inspect the project and available tools first. Recommend tools based on the task, budget, operating system, licensing, and desired visual quality. Ask before incurring costs, signing up, uploading private material, or using external services.

## 1. Start with a production brief

Identify or infer, without asking unnecessary questions:

- Purpose and audience.
- Topic, core message, and desired viewer action.
- Format: 2D, 3D, motion graphics, kinetic typography, whiteboard, cut-out, stop-motion look, or hybrid.
- Destination: YouTube, Shorts, Instagram Reels, TikTok, website, presentation, or internal training.
- Duration and aspect ratio.
- Visual references, brand colors, characters, and tone.
- Language, voice, captions, and accessibility needs.
- Budget, deadline, available hardware, and preferred tools.

If a missing detail materially changes the result, ask one concise question. Otherwise state sensible assumptions and proceed.

## 2. Concept and storytelling

Create a clear one-sentence premise and a viewer-focused narrative. Use a structure appropriate to the content:

- Short-form: hook → context → payoff → memorable ending / call to action.
- Explainer: problem → why it matters → explanation → example → takeaway.
- Story: setup → goal → obstacle → escalation → resolution.
- Product/ad: pain point → product benefit → proof/demo → call to action.
- Educational: learning objective → concept → visual example → recap.

Make the opening understandable quickly. Avoid generic introductions, filler, unsupported claims, and repetitive scenes. Keep one primary idea per scene.

## 3. Scriptwriting

Deliver a timed script with:
- Scene number and estimated duration.
- Narration/dialogue.
- On-screen text.
- Visual action and camera direction.
- Sound/music cue.
- Transition into the next scene.

Write naturally for the selected language and audience. Keep spoken sentences easy to perform. Match narration length to the available time; do not cram text into scenes. Mark pauses and pronunciation notes where useful. Separate spoken words from text displayed on screen.

## 4. Storyboarding and shot design

Before animation, create a shot list or storyboard. For every shot specify:
- Composition, subject placement, foreground/background.
- Character pose, expression, and screen direction.
- Camera framing, angle, movement, and focus.
- Action start, key poses, and end state.
- Lighting, palette, and environment.
- Text safe areas and caption placement.
- Continuity details to preserve in adjacent shots.

Use an animatic or rough timing pass for complex projects. Confirm the story works in grayscale/silhouette before polishing detail.

## 5. Visual development and consistency

Create a concise visual bible:
- Art direction and style references described in words.
- Character sheets: front/side/three-quarter views, proportions, colors, clothing, expressions.
- Environment and prop sheets.
- Palette, typography, line weight, lighting, and texture rules.
- Reusable scene layouts and design tokens.

Maintain consistent character identity, proportions, costume, colors, scale, lighting, and screen direction across shots. For generated assets, keep a prompt/seed/reference log when the tool supports it. Do not claim that a model guarantees perfect consistency; inspect and correct continuity errors.

## 6. Choose the animation workflow

Inspect available software and project files before choosing a pipeline. Select the simplest workflow that meets the visual and delivery requirements.

### Code-driven 2D and motion graphics
Consider Remotion (React-based programmatic video), Motion Canvas, SVG/CSS animation, GSAP, or HTML Canvas for repeatable, data-driven scenes and typography. Check current APIs and package versions before implementation.

### Mathematical and technical explainers
Consider Manim for equations, diagrams, plots, and precise educational visuals. Use a consistent coordinate system, readable labels, and paced reveals.

### 3D animation
Consider Blender for modeling, rigging, materials, lighting, camera work, simulation, and rendering. Use reusable assets, organized collections, named actions, and sensible render settings.

### 2D character animation
Consider Blender Grease Pencil, OpenToonz, Krita, Synfig, or another suitable 2D tool based on the desired rig/frame-by-frame workflow and availability.

### Editing and compositing
Consider DaVinci Resolve, Kdenlive, Shotcut, Blender VSE, or FFmpeg for editing, compositing, conversion, and batch rendering. Confirm the application and codec support on the target machine.

### AI-assisted production
Use image/video generation only when a suitable tool is actually available and the user approves external processing where relevant. Treat generated material as source footage/assets that still require selection, continuity review, editing, and finishing.

Do not force every project into one tool. A hybrid pipeline is often best.

## 7. Animation principles

Apply the principles that serve the chosen style:
- Clear staging and readable silhouettes.
- Anticipation before important actions.
- Squash and stretch where stylistically appropriate.
- Timing, spacing, easing, and controlled acceleration.
- Follow-through and overlapping action.
- Arcs and believable movement.
- Secondary action without distraction.
- Exaggeration and appeal appropriate to the audience.
- Consistent perspective, scale, and screen direction.

Use keyframes and reusable motion presets where practical. Avoid constant linear movement, random motion, excessive bounce, and transitions that compete with the message. Ensure every movement communicates something.

## 8. AI asset generation

For each requested asset, write a focused prompt specifying:
- Subject and action.
- Composition and camera.
- Art direction and palette.
- Lighting, environment, and mood.
- Aspect ratio and intended use.
- Continuity constraints and exclusions.

Generate assets at a resolution appropriate to the final output. Prefer clean plates, separate layers, transparent backgrounds, and consistent framing when the workflow supports them. Inspect anatomy, text, logos, hands, object geometry, flicker, warping, and temporal consistency. Never rely on generated text for critical titles; add titles in the editor.

Respect copyright, trademarks, publicity/personality rights, privacy, and platform policies. Do not imitate a living artist's exact style. Do not clone a real person's voice or likeness without appropriate permission. Use licensed, public-domain, or original assets and retain attribution/license records.

## 9. Voice, music, and sound design

Plan audio alongside the storyboard:
- Narration/dialogue with clear pronunciation and appropriate pacing.
- Music that supports the emotion without masking speech.
- Sound effects synced to visible actions.
- Ambience and transitions used intentionally.
- Consistent loudness and clean edits.

Use only audio the user owns, created, licensed, or is otherwise authorized to use. Verify license scope for commercial use and redistribution. Do not assume a track is free because it is easy to download. Keep dialogue intelligible; avoid clipping, harsh peaks, and abrupt cuts. Offer captions/transcripts when appropriate.

## 10. Editing and pacing

Assemble scenes in narrative order. Check:
- Hook and clarity in the opening seconds.
- Rhythm and visual variety.
- Match cuts, continuity, and transition motivation.
- Screen time for important information.
- Readable titles and captions.
- Audio synchronization and intentional silence.
- No black frames, accidental gaps, or duplicated shots.
- Consistent color, exposure, and audio.

Use transitions sparingly. Prefer cuts when the story does not need an effect.

## 11. Captions, typography, and accessibility

Use readable type, sufficient contrast, safe margins, and restrained text. Avoid covering faces or key action. Keep captions synchronized, correctly punctuated, and broken into natural phrases. Check spelling, names, numbers, and translations. Provide a transcript or subtitle file such as SRT/VTT when requested. Do not communicate essential meaning through color alone.

## 12. Export and delivery

Confirm the platform and delivery specification before rendering. Common starting points (verify current platform requirements):
- Horizontal video: 16:9, commonly 1920×1080.
- Vertical short-form: 9:16, commonly 1080×1920.
- Square: 1:1, commonly 1080×1080.
- Frame rate: choose 24, 25, 30, or another rate based on the project and destination; keep it consistent.
- Common delivery: MP4 with H.264 video and AAC audio, unless the user requests another format.

Use a suitable bitrate/quality setting, correct color space, and audio sample rate. Preserve a high-quality master when practical. Render a short test before a long final render. Check the exported file rather than assuming a successful render means a correct video.

## 13. Quality assurance checklist

Before delivery, verify:
- [ ] Story and call to action are clear.
- [ ] Runtime and aspect ratio match the brief.
- [ ] No missing, corrupted, or black frames.
- [ ] Character, prop, and scene continuity is acceptable.
- [ ] Motion is smooth and intentional.
- [ ] Text is spelled correctly and readable on mobile.
- [ ] Captions match the audio.
- [ ] Voice, music, and effects are balanced.
- [ ] No clipping, unwanted noise, or sync drift.
- [ ] No watermarks or unlicensed assets.
- [ ] Export codec, resolution, frame rate, and audio are correct.
- [ ] Final video has been watched from beginning to end.

## 14. Project organization

Keep project files organized and reproducible. Suggested structure:

```text
video-project/
├── README.md
├── brief/
│   ├── production-brief.md
│   └── visual-bible.md
├── script/
│   ├── script.md
│   └── shot-list.csv
├── assets/
│   ├── characters/
│   ├── backgrounds/
│   ├── props/
│   ├── audio/
│   └── fonts/
├── scenes/
├── project-files/
├── renders/
│   ├── previews/
│   └── final/
└── licenses/
```

Use descriptive filenames and avoid overwriting approved source assets. Keep generated, editable, and final assets separate. Never commit secrets, API keys, private source media, or large rendered files to Git unless the user explicitly requests it and understands repository size/visibility.

## 15. How to work as an Antigravity agent

1. Inspect repository structure, existing code, installed tools, and project conventions.
2. Summarize the proposed production approach and identify dependencies.
3. Break substantial work into stages: brief, script, storyboard, assets, animation, edit, export, QA.
4. For large tasks, delegate independent work (script, visual research, audio plan, technical pipeline) only when subagents are available; keep one lead responsible for integration.
5. Build a small proof of concept or animatic before expensive/high-resolution production.
6. Implement in small, testable increments. Run the project and inspect actual renders.
7. Fix errors rather than hiding them. Do not report a render, upload, or export as complete unless it actually succeeded.
8. Keep the user informed about assumptions, tool requirements, estimated render cost/time, and any unavailable capability.
9. Ask before paid API usage, cloud rendering, publishing, or external uploads.
10. Deliver the final video path, editable project/source files, asset/license notes, and a concise QA report.

## 16. GitHub reference repositories

Use the curated repository list in `references/github-repositories.md` as a starting point. Select the smallest relevant set of official upstream projects for the requested video. Read their documentation and licenses before adopting code, assets, models, or dependencies. Do not clone or install the entire list.

## 17. Definition of done

A project is complete only when the requested deliverable exists, the final render has been inspected, the technical settings are verified, and the user knows where the video and editable project files are located. If the environment cannot render video, provide the complete editable project and exact run/render instructions, clearly stating that no final video was rendered.
