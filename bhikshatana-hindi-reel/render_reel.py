"""Render v2 of 'Bhikshatana - Mahadev ka Andekha Roop' (top arch, oil lamps, 2.5D zoom, glowing third-eye, 56px subs)."""
from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path
from typing import Dict

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
SPRITES_DIR = ROOT / "assets" / "sprites"
TIMING_JSON = ROOT / "assets" / "audio" / "timing.json"
FONTS_DIR = Path(r"c:\Users\admin\Desktop\Video\puppet-skill\engine\fonts")
FINAL_MP4 = ROOT / "renders" / "final" / "bhikshatana-hindi-v2-9x16.mp4"

WIDTH, HEIGHT, FPS = 1080, 1920, 30
GOLD = (255, 206, 98)
BRASS = (245, 178, 42)
LEATHER = (24, 14, 10)
CRIMSON = (185, 28, 28)


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def ease_in_out(t: float) -> float:
    t = clamp(t)
    return -(math.cos(math.pi * t) - 1.0) / 2.0


def load_sprites() -> Dict[str, Image.Image]:
    sprites = {p.stem: Image.open(p).convert("RGBA") for p in SPRITES_DIR.glob("*.png")}
    shiva_asc = sprites["shiva"].copy()
    arr = np.array(shiva_asc)
    arr[:, :52, 3] = 0
    arr[:36, :128, 3] = 0
    sprites["shiva_ascetic"] = Image.fromarray(arr, mode="RGBA")
    return sprites


def build_glow_plate(color: tuple[int, int, int], radius: int = 480) -> Image.Image:
    im = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([WIDTH // 2 - radius, 840 - radius, WIDTH // 2 + radius, 840 + radius], fill=color + (205,))
    return im.filter(ImageFilter.GaussianBlur(radius=90))


def build_parchment_grain() -> Image.Image:
    rng = np.random.default_rng(108)
    noise = rng.integers(-14, 15, size=(HEIGHT // 2, WIDTH // 2), dtype=np.int16)
    arr = np.zeros((HEIGHT // 2, WIDTH // 2, 4), dtype=np.uint8)
    arr[..., 0] = np.clip(145 + noise, 0, 255).astype(np.uint8)
    arr[..., 1] = np.clip(112 + noise, 0, 255).astype(np.uint8)
    arr[..., 2] = np.clip(72 + noise, 0, 255).astype(np.uint8)
    arr[..., 3] = 30
    return Image.fromarray(arr, mode="RGBA").resize((WIDTH, HEIGHT), Image.Resampling.NEAREST)


def draw_top_arch_and_lamps(canvas: Image.Image, t: float) -> None:
    """Decorative perforated Tholu Bommalata top border arch + swaying brass oil lamps."""
    ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # Top scalloped arch border
    d.rectangle([0, 0, WIDTH, 118], fill=LEATHER + (248,))
    for bx in range(36, WIDTH, 72):
        d.pieslice([bx - 36, 82, bx + 36, 154], 0, 180, fill=CRIMSON + (235,), outline=LEATHER + (255,), width=3)
        d.ellipse([bx - 5, 114, bx + 5, 124], fill=GOLD + (235,))

    # Swaying hanging brass oil lamps (deepam)
    for lx, chain_len in [(185, 290), (895, 290)]:
        sway = math.sin(t * 1.9 + lx) * 8.0
        bx, by = lx + sway, chain_len
        d.line([(lx, 118), (bx, by)], fill=LEATHER + (235,), width=4)
        d.pieslice([bx - 28, by - 6, bx + 28, by + 30], 0, 180, fill=BRASS + (255,), outline=LEATHER + (255,), width=3)
        fh = 28 + 6 * math.sin(t * 8.5 + lx)
        d.polygon([(bx, by - 6 - fh), (bx - 10, by - 2), (bx + 10, by - 2)], fill=GOLD + (255,))
        # Warm halo around flame
        d.ellipse([bx - 34, by - 44, bx + 34, by + 18], fill=GOLD + (52,))

    canvas.alpha_composite(ov)


def place_sprite(
    canvas: Image.Image,
    sp: Image.Image,
    cx: float,
    bottom_y: float,
    target_h: int,
    flip_x: bool = False,
    tilt_deg: float = 0.0,
    with_shadow: bool = True,
) -> None:
    w0, h0 = sp.size
    sc = target_h / max(1, h0)
    nw, nh = max(8, int(w0 * sc)), max(8, int(h0 * sc))
    im = sp.resize((nw, nh), Image.Resampling.LANCZOS)
    if flip_x:
        im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if abs(tilt_deg) > 0.1:
        im = im.rotate(tilt_deg, resample=Image.Resampling.BICUBIC, expand=True)
        nw, nh = im.size
    x0 = int(cx - nw // 2)
    y0 = int(bottom_y - nh)

    if with_shadow:
        alpha = im.split()[3]
        sh = Image.new("RGBA", im.size, (16, 8, 4, 0))
        sh.putalpha(alpha.point(lambda p: int(p * 0.42)))
        canvas.alpha_composite(sh, (x0 + 10, y0 + 8))

    canvas.alpha_composite(im, (x0, y0))


def render_scene(
    sid: int,
    tl: float,
    sd: float,
    t: float,
    sprites: Dict[str, Image.Image],
    bg_dark: Image.Image,
    bg_gold: Image.Image,
    glow_gold: Image.Image,
    grain: Image.Image,
) -> Image.Image:
    frac = clamp(tl / max(0.1, sd))
    sway = math.sin(t * 2.2) * 2.0

    if sid <= 3:
        gold_mix = 0.12 + 0.08 * sid
    elif sid == 4:
        gold_mix = lerp(0.35, 0.96, ease_in_out(clamp((frac - 0.12) * 1.4)))
    else:
        gold_mix = 1.0

    canvas = Image.blend(bg_dark, bg_gold, gold_mix).convert("RGBA")
    if gold_mix > 0.25:
        g_layer = glow_gold.copy()
        g_layer.putalpha(g_layer.split()[3].point(lambda p: int(p * (0.45 + 0.55 * gold_mix))))
        canvas.alpha_composite(g_layer)

    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 1340, WIDTH, HEIGHT], fill=(22, 12, 8, 245))
    d.line([(0, 1340), (WIDTH, 1340)], fill=GOLD + (170,), width=4)

    cam_x = math.sin(t * 0.25) * 14.0
    place_sprite(canvas, sprites["mountains"], 540 + cam_x * 0.4, 1340, target_h=470, with_shadow=False)
    place_sprite(canvas, sprites["tree_bush"], 130 + cam_x * 0.3, 1340, target_h=540)
    place_sprite(canvas, sprites["forest_tree_deer"], 930 + cam_x * 0.3, 1340, target_h=740)

    if sid == 1:
        place_sprite(canvas, sprites["ashram"], 340, 1340, target_h=345)
        place_sprite(canvas, sprites["yagya_kund"], 560, 1340, target_h=215)
        # Animated Yagya fire glow
        fy_r = int(55 + 14 * math.sin(t * 9.0))
        ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        ImageDraw.Draw(ov).ellipse([560 - fy_r, 1185 - fy_r, 560 + fy_r, 1185 + fy_r], fill=GOLD + (70,))
        canvas.alpha_composite(ov)
        place_sprite(canvas, sprites["kalash"], 700, 1340, target_h=155)
        place_sprite(canvas, sprites["lead_sage"], 310, 1340, target_h=540, tilt_deg=sway * 0.6)
        place_sprite(canvas, sprites["sage_green"], 520, 1340, target_h=510, flip_x=True, tilt_deg=-sway * 0.5)
        place_sprite(canvas, sprites["sage_orange"], 665, 1340, target_h=505, tilt_deg=sway * 0.5)
        place_sprite(canvas, sprites["sage_red"], 810, 1340, target_h=510, tilt_deg=-sway * 0.6)

    elif sid == 2:
        place_sprite(canvas, sprites["ashram"], 800, 1340, target_h=335)
        place_sprite(canvas, sprites["yagya_kund"], 590, 1340, target_h=190)
        sx = lerp(180, 360, ease_in_out(clamp(frac * 1.15)))
        bob = abs(math.sin(t * 4.5)) * 10.0 if frac < 0.85 else 0.0
        place_sprite(canvas, sprites["shiva_ascetic"], sx, 1340 - bob, target_h=595, tilt_deg=sway * 0.4)
        place_sprite(canvas, sprites["lead_sage"], 660, 1340, target_h=540, tilt_deg=-sway * 0.5)
        place_sprite(canvas, sprites["sage_green"], 830, 1340, target_h=510, tilt_deg=sway * 0.4)

    elif sid == 3:
        place_sprite(canvas, sprites["shiva_ascetic"], 285, 1340, target_h=605, tilt_deg=0.8)
        place_sprite(canvas, sprites["lead_sage"], 540, 1340, target_h=550, tilt_deg=-3.5 + sway * 0.5)
        place_sprite(canvas, sprites["sage_green"], 700, 1340, target_h=515, tilt_deg=sway * 0.4)
        place_sprite(canvas, sprites["sage_orange"], 835, 1340, target_h=510, tilt_deg=-sway * 0.4)

    elif sid == 4:
        rev = ease_in_out(clamp((frac - 0.12) * 1.4))
        shiva_sp = sprites["shiva"] if rev > 0.35 else sprites["shiva_ascetic"]
        place_sprite(canvas, shiva_sp, 405, 1340, target_h=int(lerp(600, 670, rev)), tilt_deg=0.0)
        if rev > 0.25:
            place_sprite(canvas, sprites["damaru"], 215, int(lerp(760, 670, rev)), target_h=145, tilt_deg=math.sin(t * 7) * 6.0)
            # Glowing Third Eye & Crescent Moon radial pulse
            ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
            pr = int(38 + 10 * math.sin(t * 6.0))
            ImageDraw.Draw(ov).ellipse([445 - pr, 745 - pr, 445 + pr, 745 + pr], fill=GOLD + (int(85 * rev),))
            canvas.alpha_composite(ov)
        place_sprite(canvas, sprites["lead_sage"], 725, 1340, target_h=520, tilt_deg=8.0 * rev)
        place_sprite(canvas, sprites["sage_red"], 870, 1340, target_h=495, tilt_deg=6.0 * rev)

    elif sid == 5:
        place_sprite(canvas, sprites["shiva"], 540, 1340, target_h=710, tilt_deg=0.0)
        place_sprite(canvas, sprites["lead_sage"], 215, 1340, target_h=490, flip_x=True, tilt_deg=-15.0)
        place_sprite(canvas, sprites["sage_green"], 865, 1340, target_h=480, tilt_deg=15.0)

    draw_top_arch_and_lamps(canvas, t)

    # Smooth 2.5D Ken Burns camera push-in (1.00 -> 1.09) per scene
    zoom = lerp(1.00, 1.09, ease_in_out(frac))
    if zoom > 1.002:
        cw, ch = WIDTH / zoom, HEIGHT / zoom
        x0 = (WIDTH - cw) / 2.0
        y0 = (HEIGHT - ch) * 0.45
        canvas = canvas.transform((WIDTH, HEIGHT), Image.Transform.EXTENT, (x0, y0, x0 + cw, y0 + ch), resample=Image.Resampling.BILINEAR)

    canvas.alpha_composite(grain)
    return canvas


def fmt_ass_ts(sec: float) -> str:
    cs = int(round((sec % 1.0) * 100))
    ts = int(sec)
    if cs >= 100:
        cs -= 100
        ts += 1
    return f"{ts // 3600}:{(ts // 60) % 60:02d}:{ts % 60:02d}.{cs:02d}"


def write_ass_subtitles(timing: dict) -> Path:
    ass_path = ROOT / "assets" / "audio" / "subtitles_v2.ass"
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: HindiSub,Tiro Devanagari Hindi,56,&H00E1F8FF,&H000000FF,&H0004060A,&H80000000,0,0,0,0,100,100,0,0,1,3,2,2,70,70,295,1
Style: OmTitle,Poppins,56,&H00E1F8FF,&H000000FF,&H0004060A,&H80000000,1,0,0,0,100,100,0,0,1,3,2,8,60,60,245,1
Style: MahadevTitle,Poppins,72,&H0062CEFF,&H000000FF,&H0004060A,&H80000000,1,0,0,0,100,100,0,0,1,4,2,8,60,60,340,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    for sc in timing["scenes"]:
        for sub in sc["subs"]:
            events.append(f"Dialogue: 0,{fmt_ass_ts(sub['start'])},{fmt_ass_ts(sub['end'])},HindiSub,,0,0,0,,{sub['text']}")
    s5 = timing["scenes"][-1]
    t_om = s5["scene_start"] + s5["scene_dur"] * 0.32
    t_end = s5["scene_end"]
    events.append(f"Dialogue: 1,{fmt_ass_ts(t_om)},{fmt_ass_ts(t_end)},OmTitle,,0,0,0,,{{\\fad(450,0)}}॥ ॐ नमः शिवाय ॥")
    events.append(f"Dialogue: 1,{fmt_ass_ts(t_om)},{fmt_ass_ts(t_end)},MahadevTitle,,0,0,0,,{{\\fad(450,0)}}हर हर महादेव 🔱")
    ass_path.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    return ass_path


def main() -> None:
    timing = json.loads(TIMING_JSON.read_text(encoding="utf-8"))
    sprites = load_sprites()
    grain = build_parchment_grain()
    glow_gold = build_glow_plate(GOLD, radius=480)

    bg_dark = Image.new("RGB", (WIDTH, HEIGHT), (12, 18, 32))
    dd = ImageDraw.Draw(bg_dark)
    for y in range(0, HEIGHT, 8):
        fy = math.sin(y / HEIGHT * math.pi)
        dd.rectangle([0, y, WIDTH, y + 8], fill=(int(lerp(12, 34, fy)), int(lerp(18, 52, fy)), int(lerp(32, 46, fy))))

    bg_gold = Image.new("RGB", (WIDTH, HEIGHT), (32, 16, 8))
    dg = ImageDraw.Draw(bg_gold)
    for y in range(0, HEIGHT, 8):
        fy = math.sin(y / HEIGHT * math.pi)
        dg.rectangle([0, y, WIDTH, y + 8], fill=(int(lerp(38, 198, fy)), int(lerp(18, 118, fy)), int(lerp(8, 34, fy))))

    ass_path = write_ass_subtitles(timing)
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
    log_path = FINAL_MP4.parent / "ffmpeg_render_v2.log"
    with open(log_path, "w", encoding="utf-8") as lf:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=lf)
        assert proc.stdin is not None
        for fi in range(total_frames):
            t = fi / FPS
            idx = len(scenes) - 1
            for i, sc in enumerate(scenes):
                if sc["scene_start"] <= t < sc["scene_end"]:
                    idx = i
                    break
            sc = scenes[idx]
            frame = render_scene(sc["id"], max(0.0, t - sc["scene_start"]), sc["scene_dur"], t, sprites, bg_dark, bg_gold, glow_gold, grain)
            rem = sc["scene_end"] - t
            if idx + 1 < len(scenes) and rem < 0.6:
                nxt = scenes[idx + 1]
                nxt_f = render_scene(nxt["id"], max(0.0, t - nxt["scene_start"]), nxt["scene_dur"], t, sprites, bg_dark, bg_gold, glow_gold, grain)
                frame = Image.blend(frame, nxt_f, ease_in_out(1.0 - rem / 0.6))
            proc.stdin.write(frame.convert("RGB").tobytes())
            if (fi + 1) % 300 == 0 or fi + 1 == total_frames:
                print(f"Rendered {fi + 1}/{total_frames} frames", flush=True)
        proc.stdin.close()
        ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg failed ({ret})")
    print(f"Exported Bhikshatana v2 MP4: {FINAL_MP4}")


if __name__ == "__main__":
    main()
