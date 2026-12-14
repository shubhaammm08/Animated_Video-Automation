"""
Upgraded 30.92s Multi-Angle Tholu Bommalata Leather Shadow Puppetry:
"Lord Ganesha Writing the Mahabharata (Breaking His Tusk)"
- 2x supersampled master stage (2160x3840) -> razor-sharp 2.5x extreme close-ups!
- 4-Angle Virtual Camera Cuts:
  1. Wide Establishing + Slow Push-In (Vyasa + Ganesha under swaying canopy)
  2. Tight 2.25x Close-Up on Hand & Taalpatra Scroll (live ink strokes + stylus snap)
  3. Extreme 2.45x Close-Up on Ganesha's Face & Tusk Break (flash + spring recoil)
  4. Pull-Back Two-Shot Finale (Vyasa bowing in awe as Ganesha writes with broken tusk)
- Ornate perforated leather filigree, Rudraksha garlands, hanging brass oil lamps,
  and Word-by-Word Gold/White Pop captions (NO dark bar)
"""
import json
import math
import os
import random
import subprocess
import numpy as np
from PIL import Image, ImageDraw

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(BASE_DIR, "..", ".."))
TIMING_PATH = os.path.join(BASE_DIR, "assets", "audio", "timing.json")
FONTS_DIR = os.path.join(REPO_ROOT, "skills", "puppet-skill", "engine", "fonts")
ASS_PATH = os.path.join(BASE_DIR, "assets", "audio", "subtitles.ass")
OUT_DIR = os.path.join(BASE_DIR, "renders", "final")
OUT_MP4 = os.path.join(OUT_DIR, "ganesha-mahabharata-tholu-9x16.mp4")
LOG_PATH = os.path.join(OUT_DIR, "ffmpeg_render.log")

W, H = 1080, 1920
SW, SH = 2160, 3840  # 2x master stage for crisp 2.5x close-ups
FPS = 30

OUTLINE = (24, 14, 10)
CRIMSON = (185, 28, 28)
TURMERIC = (234, 179, 8)
LEAF_GREEN = (21, 128, 61)
OCHRE = (214, 152, 82)
BRASS = (245, 178, 42)
LAMP_GLOW = (255, 206, 98)


def ease_in_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60.0
    return f"{h}:{m:02d}:{s:05.2f}"


def write_word_pop_ass(timing: dict) -> None:
    header = """[Script Info]
Title: Ganesha Mahabharata Tholu Bommalata - Word-Pop Captions
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: HookHi,Tiro Devanagari Hindi,60,&H0038D4FF,&H000000FF,&H00120804,&H00000000,0,0,0,0,100,100,0,0,1,5,3,8,60,60,115,1
Style: PopCap,Poppins,50,&H00FFFFFF,&H00FFFFFF,&H00100804,&H00000000,-1,0,0,0,100,100,1,0,1,6,3,2,65,65,195,1
Style: FinaleHi,Tiro Devanagari Hindi,74,&H0038D4FF,&H000000FF,&H00120804,&H00000000,0,0,0,0,100,100,0,0,1,6,3,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = [
        f"Dialogue: 2,{ass_time(0.00)},{ass_time(2.60)},HookHi,,0,0,0,,{{\\fad(120,280)}}॥ श्री गणेशाय नमः ॥",
    ]
    for sc in timing["scenes"]:
        words = sc["en_words"]
        chunks = [words[i : i + 3] for i in range(0, len(words), 3)]
        for ch in chunks:
            c_end = ch[-1]["end"] + 0.12
            for idx, active in enumerate(ch):
                w_start = active["start"]
                w_end = active["end"] if idx < len(ch) - 1 else c_end
                parts = []
                for j, item in enumerate(ch):
                    if j == idx:
                        parts.append(
                            f"{{\\c&H0038C8FF&\\fscx116\\fscy116\\t(0,80,\\fscx104\\fscy104)}}{item['word']}{{\\r}}"
                        )
                    else:
                        parts.append(item["word"])
                events.append(
                    f"Dialogue: 1,{ass_time(w_start)},{ass_time(w_end)},PopCap,,0,0,0,,{' '.join(parts)}"
                )

    total = timing["total_duration"]
    events.append(
        f"Dialogue: 3,{ass_time(total - 2.3)},{ass_time(total)},FinaleHi,,0,0,0,,{{\\pos(540,420)\\fad(250,200)}}॥ गणपति बप्पा मोरया ॥"
    )

    with open(ASS_PATH, "w", encoding="utf-8") as f:
        f.write(header + "\n".join(events) + "\n")


def make_backlit_screen_2x() -> Image.Image:
    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
    dx = (xx - SW * 0.5) / (SW * 0.65)
    dy = (yy - SH * 0.52) / (SH * 0.55)
    dist = np.sqrt(dx * dx + dy * dy)
    glow = np.clip(1.0 - dist * 0.65, 0.24, 1.0)
    rng = np.random.default_rng(108)
    grain = rng.normal(0.0, 4.0, (SH, SW)).astype(np.float32)

    arr = np.zeros((SH, SW, 3), dtype=np.float32)
    arr[:, :, 0] = np.clip(255 * glow + grain, 0, 255)
    arr[:, :, 1] = np.clip(198 * glow + 14 + grain, 0, 255)
    arr[:, :, 2] = np.clip(92 * glow + 6 + grain, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), mode="RGB")


def punch_dots(draw: ImageDraw.ImageDraw, pts, r: int = 6):
    for x, y in pts:
        draw.ellipse([x - r, y - r, x + r, y + r], fill=LAMP_GLOW, outline=OUTLINE, width=2)


def draw_rivet(draw: ImageDraw.ImageDraw, x: float, y: float, r: float = 11):
    draw.ellipse([x - r, y - r, x + r, y + r], fill=BRASS, outline=OUTLINE, width=4)


def draw_hanging_lamp(draw: ImageDraw.ImageDraw, cx: float, y_top: float, length: float, t: float):
    sway = 16 * math.sin(t * 2.1 + cx * 0.01)
    bx, by = cx + sway, y_top + length
    draw.line([(cx, y_top), (bx, by)], fill=OUTLINE, width=6)
    draw.ellipse([bx - 55, by - 55, bx + 55, by + 55], fill=(255, 195, 70, 90))
    draw.polygon([(bx - 28, by), (bx + 28, by), (bx + 18, by + 26), (bx - 18, by + 26)], fill=BRASS, outline=OUTLINE, width=4)
    draw.polygon([(bx - 10, by), (bx, by - 36), (bx + 10, by)], fill=(255, 240, 145))


def draw_perforated_canopy(draw: ImageDraw.ImageDraw, t: float):
    sway = 14 * math.sin(t * 1.4)
    draw.polygon([(0, 0), (SW, 0), (SW, 260), (1760, 370), (1080, 240), (400, 370), (0, 260)], fill=CRIMSON, outline=OUTLINE, width=10)
    punch_dots(draw, [(x, 210) for x in range(80, SW - 40, 68)], r=7)
    for cx, cy, rad in [(180 + sway, 480, 230), (420 + sway, 390, 190), (1980 - sway, 480, 230), (1740 - sway, 390, 190)]:
        draw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=LEAF_GREEN, outline=OUTLINE, width=9)
        dots = [(cx + math.cos(a) * (rad * 0.65), cy + math.sin(a) * (rad * 0.65)) for a in np.linspace(0, math.tau, 12, endpoint=False)]
        punch_dots(draw, dots, r=7)
    draw_hanging_lamp(draw, 320, 220, 290, t)
    draw_hanging_lamp(draw, 1840, 220, 290, t)


def draw_vyasa_puppet(draw: ImageDraw.ImageDraw, cx: float, cy: float, t: float, gesture: float, bow: float, mouth_open: float, blink: bool, expr: str):
    """Ornate Sage Ved Vyasa puppet with articulated hands, lip-sync mouth, blinking & brow expressions."""
    lean = 40 * bow
    # Dhoti + perforated hem
    draw.polygon([(cx - 170, cy + 80), (cx + 170, cy + 80), (cx + 220, cy + 330), (cx - 220, cy + 330)], fill=CRIMSON, outline=OUTLINE, width=9)
    punch_dots(draw, [(x, cy + 290) for x in range(int(cx - 180), int(cx + 190), 46)], r=6)
    # Torso + shawl
    draw.polygon([(cx - 116 + lean * 0.4, cy - 170), (cx + 116 + lean * 0.4, cy - 170), (cx + 150, cy + 90), (cx - 150, cy + 90)], fill=OCHRE, outline=OUTLINE, width=9)
    draw.polygon([(cx - 120 + lean * 0.4, cy - 170), (cx + 40 + lean * 0.4, cy - 170), (cx + 136, cy + 90), (cx - 84, cy + 90)], fill=TURMERIC, outline=OUTLINE, width=7)

    # Articulated Left Arm (holding scroll / raising in awe)
    l_sh = (cx - 104 + lean * 0.4, cy - 136)
    l_ang = 2.25 - 0.30 * math.cos(t * 3.5) * gesture - 0.65 * bow
    l_elb = (l_sh[0] + math.cos(l_ang) * 140, l_sh[1] + math.sin(l_ang) * 140)
    l_hand = (l_elb[0] + math.cos(l_ang - 0.7) * 130, l_elb[1] + math.sin(l_ang - 0.7) * 130)
    draw.line([l_sh, l_elb, l_hand], fill=OCHRE, width=44, joint="curve")
    draw.line([l_sh, l_elb, l_hand], fill=OUTLINE, width=8, joint="curve")
    draw_rivet(draw, *l_sh); draw_rivet(draw, *l_elb); draw_rivet(draw, *l_hand)

    # Articulated Right Arm (dictating / namaste bow)
    sh = (cx + 104 + lean * 0.4, cy - 136)
    ang = -0.35 + 0.32 * math.sin(t * 4.5) * gesture + 0.55 * bow
    elb = (sh[0] + math.cos(ang) * 150, sh[1] + math.sin(ang) * 150)
    hand = (elb[0] + math.cos(ang - 0.6) * 144, elb[1] + math.sin(ang - 0.6) * 144)
    draw.line([sh, elb, hand], fill=OCHRE, width=46, joint="curve")
    draw.line([sh, elb, hand], fill=OUTLINE, width=8, joint="curve")
    draw_rivet(draw, *sh); draw_rivet(draw, *elb); draw_rivet(draw, *hand)

    # Head, topknot, beard
    hx, hy = cx + lean, cy - 290 + 35 * bow
    draw.ellipse([hx - 96, hy - 96, hx + 96, hy + 96], fill=OCHRE, outline=OUTLINE, width=9)
    draw.ellipse([hx - 48, hy - 156, hx + 36, hy - 84], fill=OUTLINE)
    draw.polygon([(hx - 68, hy + 30), (hx + 84, hy + 30), (hx + 36, hy + 190), (hx - 36, hy + 190)], fill=(248, 244, 234), outline=OUTLINE, width=7)

    # Eye (blinking + shock/joy expressions) & Eyebrow
    ex, ey = hx + 36, hy - 18
    if blink:
        draw.line([(ex - 16, ey), (ex + 16, ey)], fill=OUTLINE, width=6)
    else:
        er = 20 if expr == "shock" else 14
        draw.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(255, 250, 238), outline=OUTLINE, width=4)
        draw.ellipse([ex - 6, ey - 6, ex + 8, ey + 8], fill=OUTLINE)
    brow_y = ey - (32 if expr == "shock" else 22)
    draw.line([(ex - 20, brow_y + (6 if expr == "shock" else 0)), (ex + 20, brow_y - 6)], fill=OUTLINE, width=7)

    # RMS Lip-Sync Mouth inside beard!
    my = hy + 52
    if mouth_open > 0.12:
        mh = 8 + 22 * mouth_open
        draw.ellipse([hx + 4, my - mh * 0.5, hx + 46, my + mh], fill=(125, 28, 22), outline=OUTLINE, width=4)
    else:
        draw.line([(hx + 8, my), (hx + 40, my)], fill=OUTLINE, width=5)


def draw_ganesha_puppet(draw: ImageDraw.ImageDraw, cx: float, cy: float, t: float, sid: int, p: float, tusk_broken: bool, blink: bool, expr: str):
    """Ornate Lord Ganesha puppet with blinking eyes, brow/ear/trunk expressions, & articulated hands."""
    # Back perforated mandala halo
    hr = 430
    draw.ellipse([cx - hr, cy - 140 - hr, cx + hr, cy - 140 + hr], outline=TURMERIC, width=14)
    punch_dots(draw, [(cx + math.cos(a) * (hr - 34), cy - 140 + math.sin(a) * (hr - 34)) for a in np.linspace(0, math.tau, 28, endpoint=False)], r=7)

    # Crimson & Turmeric Dhoti with filigree dots
    draw.polygon([(cx - 230, cy + 90), (cx + 230, cy + 90), (cx + 290, cy + 350), (cx - 290, cy + 350)], fill=CRIMSON, outline=OUTLINE, width=10)
    punch_dots(draw, [(x, cy + 310) for x in range(int(cx - 240), int(cx + 250), 48)], r=7)

    # Terracotta torso + sacred sash + beaded garland
    draw.polygon([(cx - 164, cy - 170), (cx + 164, cy - 170), (cx + 204, cy + 100), (cx - 204, cy + 100)], fill=OCHRE, outline=OUTLINE, width=10)
    draw.line([(cx - 144, cy - 150), (cx + 172, cy + 84)], fill=TURMERIC, width=40)
    draw.line([(cx - 144, cy - 150), (cx + 172, cy + 84)], fill=OUTLINE, width=7)
    draw.arc([cx - 110, cy - 190, cx + 110, cy - 20], 15, 165, fill=TURMERIC, width=18)

    # Left Arm (dynamic blessing / surprise raise)
    l_sh = (cx - 156, cy - 136)
    l_raise = -95 if expr == "shock" else 28 * math.sin(t * 2.8)
    l_elb = (l_sh[0] - 130, l_sh[1] + 110 + l_raise * 0.4)
    l_hand = (l_elb[0] - 70, l_elb[1] - 84 + l_raise)
    draw.line([l_sh, l_elb, l_hand], fill=OCHRE, width=54, joint="curve")
    draw.line([l_sh, l_elb, l_hand], fill=OUTLINE, width=8, joint="curve")
    draw_rivet(draw, *l_sh); draw_rivet(draw, *l_elb); draw_rivet(draw, *l_hand)

    # Right Writing Arm
    r_sh = (cx + 156, cy - 136)
    write_x = 90 * math.sin(t * 7.5)
    if sid == 3 and p < 0.35:
        r_elb = (r_sh[0] + 130, r_sh[1] - 20)
        r_hand = (cx + 70, cy - 220)
    else:
        r_elb = (r_sh[0] + 110, r_sh[1] + 110)
        r_hand = (cx - 80 + write_x, cy + 190 + 16 * math.cos(t * 9.5))
    draw.line([r_sh, r_elb, r_hand], fill=OCHRE, width=54, joint="curve")
    draw.line([r_sh, r_elb, r_hand], fill=OUTLINE, width=8, joint="curve")
    draw_rivet(draw, *r_sh); draw_rivet(draw, *r_elb); draw_rivet(draw, *r_hand)

    # Stylus or Broken Tusk Pen
    pen_col = (255, 248, 228) if tusk_broken else (180, 120, 50)
    draw.line([r_hand, (r_hand[0] - 56, r_hand[1] + 76)], fill=pen_col, width=14)
    draw.line([r_hand, (r_hand[0] - 56, r_hand[1] + 76)], fill=OUTLINE, width=4)

    # Elephant Head, Flapping Ears, Ornate Crown
    hy = cy - 310
    ear_flap = 12 * math.sin(t * 3.2)
    for side in (-1, 1):
        draw.ellipse([cx + side * (136 + ear_flap) - 88, hy - 96, cx + side * (136 + ear_flap) + 88, hy + 104], fill=OCHRE, outline=OUTLINE, width=9)
        punch_dots(draw, [(cx + side * (155 + ear_flap), hy - 20), (cx + side * (155 + ear_flap), hy + 24)], r=5)
    draw.ellipse([cx - 128, hy - 124, cx + 128, hy + 116], fill=OCHRE, outline=OUTLINE, width=10)

    crown = [(cx - 104, hy - 104), (cx - 64, hy - 290), (cx, hy - 350), (cx + 64, hy - 290), (cx + 104, hy - 104)]
    draw.polygon(crown, fill=TURMERIC, outline=OUTLINE, width=9)
    punch_dots(draw, [(cx - 48, hy - 160), (cx, hy - 210), (cx + 48, hy - 160), (cx, hy - 130)], r=7)

    # Expressive Blinking Eyes & Eyebrows (focus / shock / determined / joyful!)
    for side in (-1, 1):
        ex, ey = cx + side * 52, hy - 20
        if blink:
            draw.line([(ex - 18, ey), (ex + 18, ey)], fill=OUTLINE, width=7)
        elif expr == "joy":
            draw.arc([ex - 18, ey - 10, ex + 18, ey + 18], 190, 350, fill=OUTLINE, width=8)
        else:
            er = 22 if expr == "shock" else 16
            draw.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(255, 250, 238), outline=OUTLINE, width=4)
            draw.ellipse([ex - 8, ey - 8, ex + 8, ey + 8], fill=OUTLINE)
        # Dynamic eyebrows
        if expr == "determined":
            draw.line([(ex - 20, ey - 28 - side * 8), (ex + 20, ey - 28 + side * 8)], fill=OUTLINE, width=8)
        elif expr == "shock":
            draw.arc([ex - 20, ey - 46, ex + 20, ey - 22], 190, 350, fill=OUTLINE, width=7)
        else:
            draw.arc([ex - 18, ey - 36, ex + 18, ey - 18], 190, 350, fill=OUTLINE, width=6)
    draw.line([(cx, hy - 88), (cx, hy - 48)], fill=CRIMSON, width=10)

    # Tusks
    draw.arc([cx - 112, hy + 36, cx - 32, hy + 136], 70, 220, fill=(255, 248, 232), width=18)
    if not tusk_broken:
        draw.arc([cx + 32, hy + 36, cx + 112, hy + 136], 320, 110, fill=(255, 248, 232), width=18)
    else:
        draw.line([(cx + 48, hy + 52), (cx + 68, hy + 80)], fill=(255, 248, 232), width=14)

    # Expressive Swaying Trunk
    sway_tr = (48 if expr == "joy" else 34) * math.sin(t * 3.0)
    trunk_pts = [(cx, hy + 24), (cx - 24 + sway_tr * 0.4, hy + 110), (cx - 56 + sway_tr, hy + 190), (cx - 20 + sway_tr, hy + 230)]
    draw.line(trunk_pts, fill=OCHRE, width=54, joint="curve")
    draw.line(trunk_pts, fill=OUTLINE, width=8, joint="curve")


# 4-Angle Virtual Camera: (z0, z1, cx0, cy0, cx1, cy1)
CAM_ANGLES = {
    1: (1.00, 1.18, 0.50, 0.52, 0.52, 0.55),   # Shot 1: Wide Establishing + Slow Push-In
    2: (2.10, 2.30, 0.62, 0.67, 0.60, 0.68),   # Shot 2: Tight Close-Up on Hand & Taalpatra Scroll!
    3: (2.30, 2.48, 0.65, 0.54, 0.65, 0.52),   # Shot 3: Extreme Close-Up on Ganesha Face & Tusk Break!
    4: (1.75, 1.02, 0.56, 0.58, 0.50, 0.52),   # Shot 4: Smooth Pull-Back Two-Shot Finale!
}


def apply_camera(stage: Image.Image, sid: int, p: float, shake_xy=(0.0, 0.0)) -> Image.Image:
    z0, z1, cx0, cy0, cx1, cy1 = CAM_ANGLES[sid]
    ep = ease_in_out(p)
    z = z0 + (z1 - z0) * ep
    cx = cx0 + (cx1 - cx0) * ep
    cy = cy0 + (cy1 - cy0) * ep

    cw = SW / z
    ch = SH / z
    x0 = max(0.0, min(SW - cw, cx * SW - cw * 0.5 + shake_xy[0]))
    y0 = max(0.0, min(SH - ch, cy * SH - ch * 0.5 + shake_xy[1]))
    return stage.transform((W, H), Image.Transform.EXTENT, (x0, y0, x0 + cw, y0 + ch), resample=Image.Resampling.BILINEAR)


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(TIMING_PATH, "r", encoding="utf-8") as f:
        timing = json.load(f)

    write_word_pop_ass(timing)
    screen_base = make_backlit_screen_2x()
    scenes = timing["scenes"]
    total_dur = timing["total_duration"]
    total_frames = int(round(total_dur * FPS))
    snap_t = timing["snap_t"]
    rms_arr = timing["lip_sync_rms"]

    rng = random.Random(108)
    sparks = [{"x": rng.uniform(0, SW), "y": rng.uniform(400, 3100), "vy": rng.uniform(50, 140), "r": rng.uniform(4, 8)} for _ in range(34)]

    ass_esc = ASS_PATH.replace("\\", "/").replace(":", "\\:")
    fonts_esc = FONTS_DIR.replace("\\", "/").replace(":", "\\:")
    vf = f"subtitles='{ass_esc}':fontsdir='{fonts_esc}'"

    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
        "-i", "-",
        "-i", timing["master_wav"],
        "-vf", vf,
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        "-t", f"{total_dur:.3f}",
        OUT_MP4,
    ]

    print(f"Rendering {total_frames} frames ({total_dur:.2f}s @ {FPS}fps) -> {OUT_MP4}")
    with open(LOG_PATH, "w", encoding="utf-8") as log_f:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=log_f)
        try:
            for fidx in range(total_frames):
                t = fidx / FPS
                cur_idx = 0
                for idx, sc in enumerate(scenes):
                    if t >= sc["scene_start"]:
                        cur_idx = idx
                sc = scenes[cur_idx]
                sid = sc["id"]
                p = (t - sc["scene_start"]) / max(0.01, sc["scene_dur"])

                flicker = 0.96 + 0.04 * math.sin(t * 11.0) + 0.02 * math.cos(t * 19.0)
                arr = np.clip(np.asarray(screen_base, dtype=np.float32) * flicker, 0, 255).astype(np.uint8)
                stage = Image.fromarray(arr, mode="RGB")
                draw = ImageDraw.Draw(stage, "RGBA")

                draw_perforated_canopy(draw, t)

                # Ground shadow stage + Palm-leaf Taalpatra scroll with live writing lines!
                draw.rectangle([0, 2820, SW, 3080], fill=(128, 72, 32), outline=OUTLINE, width=10)
                draw.rounded_rectangle([980, 2590, 1720, 2810], radius=28, fill=(245, 224, 165), outline=OUTLINE, width=10)
                n_lines = min(4, 1 + int(t / 7.0))
                for li in range(n_lines):
                    draw.line([(1040, 2645 + li * 42), (1650, 2645 + li * 42)], fill=(95, 52, 24), width=8)

                tusk_broken = (t >= snap_t + 0.15)
                bow = 1.0 if sid == 4 else 0.0
                mouth_open = rms_arr[fidx] if fidx < len(rms_arr) else 0.0
                blink_v = (t % 3.2) < 0.14
                blink_g = (t % 2.9) < 0.14
                v_expr = "shock" if (sid == 2 and p > 0.55) else "calm"
                g_expr = "shock" if (sid == 2 and p > 0.55) else ("determined" if sid == 3 else ("joy" if sid == 4 else "calm"))
                draw_vyasa_puppet(draw, 450, 2470, t, 1.0 if sid in (1, 2) else 0.3, bow, mouth_open, blink_v, v_expr)
                draw_ganesha_puppet(draw, 1410, 2450, t, sid, p, tusk_broken, blink_g, g_expr)

                dt_snap = t - snap_t
                if 0.0 <= dt_snap <= 0.18:
                    fa = int(175 * (1.0 - dt_snap / 0.18))
                    draw.rectangle([0, 0, SW, SH], fill=(255, 242, 185, fa))

                for sp in sparks:
                    sy = (sp["y"] - sp["vy"] * t) % 2900 + 280
                    sx = (sp["x"] + 32 * math.sin(t * 2.0 + sp["y"])) % SW
                    r = sp["r"]
                    draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 235, 145, 175))

                # Camera shake on tusk break
                shk = (0.0, 0.0)
                if 0.0 <= dt_snap <= 0.45:
                    amp = 34.0 * math.exp(-dt_snap * 8.0)
                    shk = (amp * math.sin(t * 72.0), amp * math.cos(t * 64.0))

                out_frame = apply_camera(stage, sid, p, shk)
                proc.stdin.write(out_frame.tobytes())
                if fidx % 150 == 0:
                    print(f"  Frame {fidx}/{total_frames} ({100.0 * fidx / total_frames:.0f}%)", flush=True)
        finally:
            proc.stdin.close()
        ret = proc.wait()

    if ret != 0:
        raise RuntimeError(f"ffmpeg failed with exit code {ret}; see {LOG_PATH}")
    print("Render complete:", OUT_MP4)


if __name__ == "__main__":
    main()
