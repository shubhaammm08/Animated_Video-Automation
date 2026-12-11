# Antigravity Animated Video Production Skills

A reusable Google Antigravity Agent Skill for planning and producing animated videos.

## Install in a repository

Copy the `.agents/` directory into the root of your project:

```text
your-project/
└── .agents/
    └── skills/
        └── animated-video-production/
            ├── SKILL.md
            └── references/
                └── production-workflow.md
```

Commit the directory to GitHub. Antigravity discovers workspace skills from `.agents/skills/`.

## Use it

Start or refresh your Antigravity session and ask it to create an animated video. You can also invoke the skill explicitly:

```text
/animated-video-production
```

Example prompt:

> Use the animated-video-production skill. Create a 45-second vertical animated explainer about how QR codes work. First prepare the brief, timed script, and storyboard. Use free/local tools where possible, ask before paid services or external uploads, then build, render, inspect, and deliver the video plus editable project.

## Important

This skill provides production instructions and workflows. It does not automatically install Blender, Remotion, video-generation models, fonts, codecs, APIs, or paid services. The agent must inspect what is available and explain any dependencies. Review licenses before commercial use.
