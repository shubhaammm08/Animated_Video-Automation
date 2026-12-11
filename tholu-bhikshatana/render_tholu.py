"""Master renderer for 'Bhikshatana - The Unknown Form of Lord Shiva' (Tholu Bommalata 9:16)."""
from __future__ import annotations

import argparse
import json
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

from tholu_engine import (
    CREAM,
    FPS,
    HEIGHT,
    LAMP_GOLD,
    LEATHER_OUTLINE,
    WIDTH,
    clamp,
    create_parchment_grain,
    draw_backlit_screen,
    draw_english_subtitle,
    draw_forest_backdrop,
    draw_sage_puppet,
    draw_shiva_puppet,
    lerp,
    load_font,
)

ROOT = Path(__file__).resolve().parent
TIMING_JSON = ROOT / "assets" / "audio" / "timing.json"
PREVIEW_SHEET = ROOT / "renders" / "previews" / "tholu_storyboard.png"
FINAL_MP4 = ROOT / "renders" / "final" / "bhikshatana-tholu-bommalata-9x16.mp4"


def render_frame(t: float, timing: dict, grain: Image.Image, font_sub, font_title, font_deva) -> Image.Image:
    scenes = timing["scenes"]
    active = scenes[-1]
    for sc in scenes:
        if sc["scene_start"] <= t < sc["scene_end"]:
            active = sc
            break

    sid = active["id"]
    tl = max(0.0, t - active["scene_start"])
    sd = active["scene_dur"]
    frac = clamp(tl / max(0.1, sd))

    # Gradual golden illumination curve across the 7 scenes
    illum_map = {
        1: 0.18,
        2: 0.25,
        3: 0.34,
        4: lerp(0.35, 0.88, clamp(frac * 1.3)),
        5: 0.90,
        6: 0.94,
        7: 1.00,
    }
    illum = illum_map[sid]
    cam_x = math.sin(t * 0.25) * 18.0

    canvas = Image.new("RGBA", (WIDTH, HEIGHT), LEATHER_OUTLINE + (255,))
    draw_backlit_screen(canvas, t, illumination=illum)
    draw_forest_backdrop(canvas, t, cam_x=cam_x, show_hermitage=(sid in (1, 2, 3, 6)), illumination=illum)

    if sid == 1:
        # Arrogant Darukavana sages in forest hermitage
        draw_sage_puppet(canvas, 340 + cam_x * 0.3, 1110, t, facing=1, pose="proud", scale=0.92)
        draw_sage_puppet(canvas, 680 + cam_x * 0.3, 1120, t, facing=-1, pose="proud", scale=0.88)
    elif sid == 2:
        # Mysterious ascetic enters silently with begging bowl
        sx = lerp(180, 390, clamp(frac * 1.1))
        draw_shiva_puppet(canvas, sx, 1085, t, revealed=0.0, walk_phase=t * 4.5, scale=0.92)
        draw_sage_puppet(canvas, 730, 1115, t, facing=-1, pose="proud", scale=0.88)
    elif sid == 3:
        # Sages disturbed & puzzled
        draw_shiva_puppet(canvas, 410, 1085, t, revealed=0.0, walk_phase=0.0, scale=0.94)
        draw_sage_puppet(canvas, 745, 1115, t, facing=-1, pose="shocked", scale=0.90)
    elif sid == 4:
        # Sudden divine revelation: crescent moon, third eye, trishul
        rev = clamp((frac - 0.15) * 1.6)
        draw_shiva_puppet(canvas, 460, 1075, t, revealed=rev, walk_phase=0.0, scale=lerp(0.94, 1.05, rev))
        draw_sage_puppet(canvas, 780, 1125, t, facing=-1, pose="shocked", scale=0.84)
    elif sid == 5:
        # Bhikshatana hero reveal + title
        draw_shiva_puppet(canvas, 540, 1065, t, revealed=1.0, walk_phase=0.0, scale=1.08)
        ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.text((WIDTH // 2, 290), "BHIKSHATANA", font=font_title, fill=CREAM + (255,), anchor="mm")
        canvas.alpha_composite(ov)
    elif sid == 6:
        # Moral lesson: Shiva teaching humbled sage
        draw_shiva_puppet(canvas, 400, 1075, t, revealed=1.0, walk_phase=0.0, scale=0.98)
        draw_sage_puppet(canvas, 740, 1135, t, facing=-1, pose="bow", scale=0.84)
    elif sid == 7:
        # Majestic finale + "हर हर महादेव 🔱 | HAR HAR MAHADEV"
        draw_shiva_puppet(canvas, 540, 1055, t, revealed=1.0, walk_phase=0.0, scale=1.12)
        ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        a = int(255 * clamp(frac * 2.0))
        d.text((WIDTH // 2, 265), "हर हर महादेव", font=font_deva, fill=LAMP_GOLD + (a,), anchor="mm")
        d.text((WIDTH // 2, 345), "HAR HAR MAHADEV", font=font_title, fill=CREAM + (a,), anchor="mm")
        canvas.alpha_composite(ov)

    # Organic leather grain overlay
    canvas.alpha_composite(grain)

    # English subtitles
    for sub in active["subs"]:
        if sub["start"] <= t <= sub["end"]:
            draw_english_subtitle(canvas, sub["text"], font_sub)
            break

    return canvas


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()

    timing = json.loads(TIMING_JSON.read_text(encoding="utf-8"))
    grain = create_parchment_grain()
    font_sub = load_font("sub", 44)
    font_title = load_font("title", 54)
    font_deva = load_font("deva", 64)

    if args.preview:
        PREVIEW_SHEET.parent.mkdir(parents=True, exist_ok=True)
        thumbs = []
        for sc in timing["scenes"]:
            mid_t = sc["scene_start"] + sc["scene_dur"] * 0.62
            im = render_frame(mid_t, timing, grain, font_sub, font_title, font_deva).convert("RGB")
            thumbs.append(im.resize((270, 480), Image.Resampling.LANCZOS))
        sheet = Image.new("RGB", (270 * 4 + 24 * 5, 480 * 2 + 24 * 3), (20, 14, 10))
        for i, th in enumerate(thumbs):
            r, c = i // 4, i % 4
            sheet.paste(th, (24 + c * 294, 24 + r * 504))
        sheet.save(PREVIEW_SHEET)
        print(f"Saved Tholu storyboard: {PREVIEW_SHEET}")
        return

    FINAL_MP4.parent.mkdir(parents=True, exist_ok=True)
    total_frames = int(round(float(timing["total_duration"]) * FPS))
    cmd = [
        "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}", "-pix_fmt", "rgb24", "-r", str(FPS), "-i", "-",
        "-i", timing["master_wav"],
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest",
        str(FINAL_MP4),
    ]
    log_path = FINAL_MP4.parent / "ffmpeg_tholu.log"
    with open(log_path, "w", encoding="utf-8") as lf:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=lf)
        assert proc.stdin is not None
        for fi in range(total_frames):
            frame = render_frame(fi / FPS, timing, grain, font_sub, font_title, font_deva).convert("RGB")
            proc.stdin.write(frame.tobytes())
            if (fi + 1) % 300 == 0 or fi + 1 == total_frames:
                print(f"Rendered {fi + 1}/{total_frames} frames", flush=True)
        proc.stdin.close()
        ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg failed ({ret})")
    print(f"Exported Tholu Bommalata MP4: {FINAL_MP4}")


if __name__ == "__main__":
    main()
