---
name: reference-image-scraper
description: "Automatically search and download real visual reference images from free public sources (Wikimedia Commons / Openverse) for characters, anatomy, poses, costumes, and architectural backgrounds, then inspect them before generating artwork."
---

# Reference Image Scraper

Before generating any serious character or background, fetch 2–4 real visual references so proportions, silhouettes, costumes, and lighting are grounded in authentic imagery.

## Usage
Run the bundled scraper script:
```bash
python skills/reference-image-scraper/scrape_refs.py "<query>" "<output_dir>" --limit 3
```
Then inspect the downloaded images (or their contact sheet) with `read_file` to extract exact pose, costume, architectural, and lighting cues for your generation prompts.
