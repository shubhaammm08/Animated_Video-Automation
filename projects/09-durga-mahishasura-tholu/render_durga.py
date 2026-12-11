"""Render 30s interactive Maa Durga vs Mahishasura Tholu Bommalata 9:16 MP4."""
from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from durga_engine import (
    CRIMSON,
    FPS,
    GOLD,
    HEIGHT,
    LEATHER,
    WIDTH,
    clamp,
    draw_durga_puppet,
    draw_mahishasura_puppet,
    draw_top_arch_and_lamps,
    lerp,
)

ROOT = Path(__file__).resolve().parent
TIMING_JSON = ROOT / "assets" / "audio" / "timing.json"
FONTS_DIR = Path(r"c:\Users\admin\Desktop\Video\skills\puppet-skill\engine\fonts")
FINAL_MP4 = ROOT / "renders" / "final" / "durga-mahishasura-tholu-9x16.mp4"
QA_SHEET = ROOT / "renders" / "final" / "durga_qa_sheet.png"


def build_glow(rad: int = 470) -> Image.Image:
    im = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse([WIDTH // 2 - rad, 840 - rad, WIDTH // 2 + rad, 840 + rad], fill=GOLD + (200,))
    return im.filter(ImageFilter.GaussianBlur(radius=85))


def build_grain() -> Image.Image:
    rng = np.random.default_rng(99)
    n = rng.integers(-14, 15, size=(HEIGHT // 2, WIDTH // 2), dtype=np.int16)
    arr = np.zeros((HEIGHT // 2, WIDTH // 2, 4), dtype=np.uint8)
    arr[..., 0] = np.clip(140 + n, 0, 255).astype(np.uint8)
    arr[..., 1] = np.clip(105 + n, 0, 255).astype(np.uint8)
    arr[..., 2] = np.clip(68 + n, 0, 255).astype(np.uint8)
    arr[..., 3] = 28
    return Image.fromarray(arr, mode="RGBA").resize((WIDTH, HEIGHT), Image.Resampling.NEAREST)


def fmt_ass(sec: float) -> str:
    cs = int(round((sec % 1.0) * 100))
    ts = int(sec)
    if cs >= 100:
        cs -= 100
        ts += 1
    return f"{ts // 3600}:{(ts // 60) % 60:02d}:{ts % 60:02d}.{cs:02d}"


def write_ass(timing: dict) -> Path:
    ass_path = ROOT / "assets" / "audio" / "subtitles.ass"
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: SpeakerTag,Poppins,38,&H0062CEFF,&H000000FF,&H0004060A,&H80000000,1,0,0,0,100,100,0,0,1,3,2,2,70,70,400,1
Style: HindiSub,Tiro Devanagari Hindi,54,&H00E1F8FF,&H000000FF,&H0004060A,&H80000000,0,0,0,0,100,100,0,0,1,3,2,2,70,70,285,1
Style: JayMataDi,Poppins,72,&H0062CEFF,&H000000FF,&H0004060A,&H80000000,1,0,0,0,100,100,0,0,1,4,2,8,60,60,260,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for sc in timing["scenes"]:
        if sc["speaker"] in ("MAHISHASURA", "MAA DURGA"):
            lbl = "महिषासुर" if sc["speaker"] == "MAHISHASURA" else "माँ दुर्गा"
            ev.append(f"Dialogue: 1,{fmt_ass(sc['vo_start'])},{fmt_ass(sc['vo_start']+sc['vo_dur'])},SpeakerTag,,0,0,0,,[ {lbl} ]")
        ev.append(f"Dialogue: 0,{fmt_ass(sc['vo_start'])},{fmt_ass(sc['vo_start']+sc['vo_dur']+0.2)},HindiSub,,0,0,0,,{sc['text']}")
    s4 = timing["scenes"][-1]
    ev.append(f"Dialogue: 2,{fmt_ass(s4['scene_start']+1.5)},{fmt_ass(s4['scene_end'])},JayMataDi,,0,0,0,,{{\\fad(350,0)}}॥ जय माता दी ॥")
    ass_path.write_text(header + "\n".join(ev) + "\n", encoding="utf-8")
    return ass_path


def main() -> None:
    timing = json.loads(TIMING_JSON.read_text(encoding="utf-8"))
    glow = build_glow()
    grain = build_grain()

    bg_dark = Image.new("RGB", (WIDTH, HEIGHT), (24, 14, 12))
    dd = ImageDraw.Draw(bg_dark)
    for y in range(0, HEIGHT, 8):
        fy = math.sin(y / HEIGHT * math.pi)
        dd.rectangle([0, y, WIDTH, y + 8], fill=(int(lerp(24, 92, fy)), int(lerp(12, 34, fy)), int(lerp(10, 22, fy))))

    bg_gold = Image.new("RGB", (WIDTH, HEIGHT), (38, 18, 8))
    dg = ImageDraw.Draw(bg_gold)
    for y in range(0, HEIGHT, 8):
        fy = math.sin(y / HEIGHT * math.pi)
        dg.rectangle([0, y, WIDTH, y + 8], fill=(int(lerp(38, 205, fy)), int(lerp(18, 122, fy)), int(lerp(8, 34, fy))))

    ass_path = write_ass(timing)
    ass_esc = str(ass_path).replace("\\", "/").replace(":", "\\:")
    fonts_esc = str(FONTS_DIR).replace("\\", "/").replace(":", "\\:")

    FINAL_MP4.parent.mkdir(parents=True, exist_ok=True)
    total_frames = int(round(float(timing["total_duration"]) * FPS))
    scenes = timing["scenes"]

    cmd = [
        "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}", "-pix_fmt", "rgb24", "-r", str(FPS), "-i", "-",
        "-i", timing["master_wav"],
        "-vf", f"subtitles='{ass_esc}':fontsdir='{fonts_esc}'",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest",
        str(FINAL_MP4),
    ]
    log_path = FINAL_MP4.parent / "ffmpeg_durga.log"
    with open(log_path, "w", encoding="utf-8") as lf:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=lf)
        assert proc.stdin is not None
        for fi in range(total_frames):
            t = fi / FPS
            active = scenes[-1]
            for sc in scenes:
                if sc["scene_start"] <= t < sc["scene_end"]:
                    active = sc
                    break
            sid = active["id"]
            frac = clamp((t - active["scene_start"]) / max(0.1, active["scene_dur"]))
            gold_mix = 0.30 if sid == 2 else (lerp(0.35, 1.0, frac) if sid in (1, 3) else 1.0)

            canvas = Image.blend(bg_dark, bg_gold, gold_mix).convert("RGBA")
            canvas.alpha_composite(glow)
            d = ImageDraw.Draw(canvas)
            d.rectangle([0, 1340, WIDTH, HEIGHT], fill=LEATHER + (245,))
            d.line([(0, 1340), (WIDTH, 1340)], fill=GOLD + (175,), width=4)

            if sid == 1:
                draw_durga_puppet(canvas, 360, 1070, t, speaking=False, scale=0.92)
                draw_mahishasura_puppet(canvas, 770, 1085, t, speaking=False, scale=0.92)
            elif sid == 2:
                draw_durga_puppet(canvas, 330, 1075, t, speaking=False, scale=0.88)
                draw_mahishasura_puppet(canvas, 735, 1065, t, speaking=True, scale=1.02)
            elif sid == 3:
                draw_durga_puppet(canvas, 390, 1060, t, speaking=True, scale=1.04)
                draw_mahishasura_puppet(canvas, 795, 1090, t, speaking=False, defeated=frac * 0.4, scale=0.88)
            else:
                draw_durga_puppet(canvas, 540, 1050, t, speaking=True, scale=1.08)
                if frac < 0.7:
                    draw_mahishasura_puppet(canvas, lerp(800, 1180, frac / 0.7), 1120, t, defeated=1.0, scale=0.82)

            draw_top_arch_and_lamps(canvas, t)
            canvas.alpha_composite(grain)
            proc.stdin.write(canvas.convert("RGB").tobytes())
            if (fi + 1) % 200 == 0 or fi + 1 == total_frames:
                print(f"Rendered {fi + 1}/{total_frames} frames", flush=True)
        proc.stdin.close()
        ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg failed ({ret})")
    print(f"Exported Durga MP4: {FINAL_MP4}")


if __name__ == "__main__":
    main()
