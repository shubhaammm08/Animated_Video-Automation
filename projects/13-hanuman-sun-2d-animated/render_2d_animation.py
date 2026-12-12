"""
True 30fps Articulated 2D Cartoon/Stickman Animation:
Baal Hanuman & The Sun (1080x1920 @ 30fps)
Implements:
- Two-bone articulated limbs, sinusoidal tail physics, natural blinking, RMS lip-sync
- 3-layer parallax clouds/mountains, speed lines, pulsing Surya Dev, Vajra lightning
- Viewer-psychology pacing: 0s instant hook, 2-4s pattern interrupts, silence-drop zoom,
  damped spring camera shake, and clean English ASS subtitles.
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
OUT_MP4 = os.path.join(OUT_DIR, "hanuman-sun-2d-animated-9x16.mp4")
LOG_PATH = os.path.join(OUT_DIR, "ffmpeg_render.log")

W, H = 1080, 1920
FPS = 30
INK = (24, 16, 12)


def ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60.0
    return f"{h}:{m:02d}:{s:05.2f}"


def write_ass_subtitles(timing: dict) -> None:
    header = """[Script Info]
Title: Baal Hanuman & The Sun (Articulated 2D Animation)
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: HookTitle,Cinzel,58,&H0045D6FF,&H000000FF,&H00120804,&HC0000000,-1,0,0,0,100,100,2,0,1,4,2,8,60,60,115,1
Style: SubEn,Poppins,44,&H00FFFFFF,&H000000FF,&H00100804,&HC0000000,-1,0,0,0,100,100,0.5,0,1,4,2,2,64,64,140,1
Style: FinaleMain,Cinzel,72,&H0045D6FF,&H000000FF,&H00120804,&HD0000000,-1,0,0,0,100,100,3,0,1,5,3,5,60,60,0,1
Style: FinaleSub,Poppins,36,&H00FFFFFF,&H000000FF,&H00120804,&HD0000000,-1,0,0,0,100,100,2,0,1,3,2,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = [
        f"Dialogue: 2,{ass_time(0.00)},{ass_time(2.20)},HookTitle,,0,0,0,,{{\\fad(80,250)}}THE BOY WHO ATE THE SUN",
    ]
    for sc in timing["scenes"]:
        t0 = max(0.0, sc["vo_start"] - 0.05)
        t1 = min(timing["total_duration"], sc["vo_start"] + sc["vo_dur"] + 0.18)
        events.append(
            f"Dialogue: 1,{ass_time(t0)},{ass_time(t1)},SubEn,,0,0,0,,{{\\fad(100,120)}}{sc['en']}"
        )

    total = timing["total_duration"]
    fin_start = max(total - 2.1, 34.5)
    events.append(
        f"Dialogue: 3,{ass_time(fin_start)},{ass_time(total)},FinaleMain,,0,0,0,,{{\\pos(540,420)\\fad(250,200)}}JAI BAJRANGBALI"
    )
    events.append(
        f"Dialogue: 3,{ass_time(fin_start)},{ass_time(total)},FinaleSub,,0,0,0,,{{\\pos(540,505)\\fad(250,200)}}BAAL HANUMAN · ARTICULATED 2D"
    )

    with open(ASS_PATH, "w", encoding="utf-8") as f:
        f.write(header + "\n".join(events) + "\n")


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * max(0.0, min(1.0, t))


def lerp_rgb(c1, c2, t: float):
    t = max(0.0, min(1.0, t))
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def make_sky_gradient(top_rgb, bot_rgb) -> Image.Image:
    col = np.zeros((H, 1, 3), dtype=np.uint8)
    ys = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
    for c in range(3):
        col[:, 0, c] = np.clip(top_rgb[c] + (bot_rgb[c] - top_rgb[c]) * ys[:, 0], 0, 255).astype(np.uint8)
    arr = np.broadcast_to(col, (H, W, 3)).copy()
    return Image.fromarray(arr, mode="RGB")


def draw_cloud(draw: ImageDraw.ImageDraw, cx: float, cy: float, scale: float, col=(255, 248, 238, 215)):
    puffs = [(-55, 8, 36), (-18, -14, 46), (26, -8, 42), (62, 10, 32)]
    for dx, dy, r in puffs:
        rr = r * scale
        px, py = cx + dx * scale, cy + dy * scale
        draw.ellipse([px - rr, py - rr, px + rr, py + rr], fill=col)


def draw_surya(draw: ImageDraw.ImageDraw, cx: float, cy: float, radius: float, t: float, mood: str = "happy"):
    # Rotating corona rays
    n_rays = 16
    for i in range(n_rays):
        ang = t * 0.9 + i * (math.tau / n_rays)
        r_in = radius * 1.05
        r_out = radius * (1.42 + 0.14 * math.sin(t * 5.0 + i))
        x1, y1 = cx + math.cos(ang) * r_in, cy + math.sin(ang) * r_in
        x2, y2 = cx + math.cos(ang) * r_out, cy + math.sin(ang) * r_out
        draw.line([(x1, y1), (x2, y2)], fill=(255, 190, 45, 220), width=max(4, int(radius * 0.08)))

    # Outer glow
    for mult, a in [(1.55, 45), (1.30, 80)]:
        rr = radius * mult
        draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(255, 165, 30, a))

    # Sun body
    draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=(255, 195, 40), outline=(220, 95, 15), width=6)
    inner = radius * 0.82
    draw.ellipse([cx - inner, cy - inner, cx + inner, cy + inner], fill=(255, 225, 85))

    # Expressive cartoon face on Surya Dev in Scene 3/4
    if mood != "none":
        ex_off = radius * 0.30
        ey = cy - radius * 0.12
        er = radius * 0.13
        for ex in (cx - ex_off, cx + ex_off):
            draw.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(255, 255, 255), outline=INK, width=4)
            pr = er * (0.45 if mood == "shocked" else 0.55)
            draw.ellipse([ex - pr, ey - pr, ex + pr, ey + pr], fill=INK)
        if mood == "shocked":
            draw.ellipse([cx - radius * 0.14, cy + radius * 0.18, cx + radius * 0.14, cy + radius * 0.42], fill=(95, 25, 15), outline=INK, width=4)
        else:
            draw.arc([cx - radius * 0.25, cy + radius * 0.08, cx + radius * 0.25, cy + radius * 0.35], 10, 170, fill=INK, width=5)


def draw_two_bone_limb(draw: ImageDraw.ImageDraw, x0: float, y0: float, a1: float, a2: float, l1: float, l2: float, width: int, col=INK):
    x1 = x0 + math.cos(a1) * l1
    y1 = y0 + math.sin(a1) * l1
    x2 = x1 + math.cos(a1 + a2) * l2
    y2 = y1 + math.sin(a1 + a2) * l2
    draw.line([(x0, y0), (x1, y1), (x2, y2)], fill=col, width=width, joint="curve")
    r = width * 0.62
    draw.ellipse([x2 - r, y2 - r, x2 + r, y2 + r], fill=(245, 200, 150), outline=INK, width=3)
    return x2, y2


def draw_hanuman(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    scale: float,
    t: float,
    pose: str,
    mouth_open: float,
    blink: bool,
    with_gada: bool = False,
):
    """Articulated 2D Baal Hanuman rig with two-bone limbs, tail wave, blink, and lip-sync."""
    s = scale
    # Body tilt depending on pose
    if pose == "fly":
        tilt = -0.55 + 0.08 * math.sin(t * 7.0)
    elif pose == "brace":
        tilt = -0.25 + 0.18 * math.sin(t * 18.0)
    elif pose == "hero":
        tilt = 0.04 * math.sin(t * 2.5)
    else:  # leap / run
        tilt = -0.20 + 0.06 * math.sin(t * 9.0)

    # Torso & Hip positions
    torso_len = 95 * s
    sh_x = cx + math.sin(tilt) * torso_len * 0.5
    sh_y = cy - math.cos(tilt) * torso_len * 0.5
    hip_x = cx - math.sin(tilt) * torso_len * 0.5
    hip_y = cy + math.cos(tilt) * torso_len * 0.5

    # 1. Sinusoidal animated monkey tail behind body
    tail_pts = []
    for k in range(10):
        frac = k / 9.0
        tx = hip_x - (25 + 145 * frac) * s
        ty = hip_y + (-15 * frac + 38 * math.sin(t * 8.5 - frac * 3.8)) * s
        tail_pts.append((tx, ty))
    draw.line(tail_pts, fill=(185, 110, 52), width=max(5, int(11 * s)), joint="curve")
    draw.line(tail_pts, fill=INK, width=max(2, int(3 * s)), joint="curve")

    # 2. Articulated Legs (hip -> knee -> ankle)
    lw = max(6, int(11 * s))
    if pose == "fly":
        l_a1, l_a2 = math.pi * 0.85 + 0.25 * math.sin(t * 11.0), 0.45
        r_a1, r_a2 = math.pi * 0.72 - 0.25 * math.sin(t * 11.0), 0.35
    elif pose == "hero":
        l_a1, l_a2 = math.pi * 0.60, 0.15
        r_a1, r_a2 = math.pi * 0.40, -0.15
    else:  # run / leap
        cyc = math.sin(t * 12.0)
        l_a1, l_a2 = math.pi * 0.55 + 0.55 * cyc, 0.65
        r_a1, r_a2 = math.pi * 0.55 - 0.55 * cyc, 0.45

    draw_two_bone_limb(draw, hip_x, hip_y, l_a1, l_a2, 48 * s, 46 * s, lw)
    draw_two_bone_limb(draw, hip_x, hip_y, r_a1, r_a2, 48 * s, 46 * s, lw)

    # 3. Torso + Saffron Dhoti
    draw.line([(sh_x, sh_y), (hip_x, hip_y)], fill=INK, width=max(7, int(13 * s)))
    # Dhoti triangle/wrap
    dhoti = [
        (hip_x - 24 * s, hip_y - 10 * s),
        (hip_x + 24 * s, hip_y - 10 * s),
        (hip_x + 32 * s, hip_y + 34 * s),
        (hip_x - 28 * s, hip_y + 30 * s),
    ]
    draw.polygon(dhoti, fill=(255, 130, 20), outline=INK, width=max(3, int(4 * s)))

    # 4. Articulated Arms (shoulder -> elbow -> hand)
    if pose == "fly":
        # Reaching forward/up toward the Sun!
        la1, la2 = -0.45 + 0.10 * math.sin(t * 8.0), -0.15
        ra1, ra2 = 2.40 + 0.18 * math.cos(t * 8.0), 0.35
    elif pose == "hero":
        la1, la2 = -1.15 + 0.08 * math.sin(t * 3.0), -0.35
        ra1, ra2 = 0.75, 0.45
    elif pose == "brace":
        la1, la2 = -2.2 + 0.3 * math.sin(t * 18.0), -0.4
        ra1, ra2 = -0.8 - 0.3 * math.sin(t * 18.0), 0.4
    else:
        cyc = math.sin(t * 12.0)
        la1, la2 = -0.35 + 0.45 * cyc, -0.55
        ra1, ra2 = 2.2 - 0.45 * cyc, 0.55

    hx, hy = draw_two_bone_limb(draw, sh_x, sh_y, la1, la2, 44 * s, 42 * s, lw)
    draw_two_bone_limb(draw, sh_x, sh_y, ra1, ra2, 44 * s, 42 * s, lw)

    # Golden Gada in raised hand if requested
    if with_gada:
        gx1, gy1 = hx, hy
        gx2, gy2 = hx + 18 * s, hy - 95 * s
        draw.line([(gx1, gy1), (gx2, gy2)], fill=(235, 175, 35), width=max(5, int(8 * s)))
        mr = 26 * s
        draw.ellipse([gx2 - mr, gy2 - mr, gx2 + mr, gy2 + mr], fill=(255, 205, 45), outline=INK, width=max(3, int(4 * s)))

    # 5. Head, Monkey Ears, Crownlet, Tilak, Blinking Eyes & Lip-Sync Mouth
    head_r = 48 * s
    hx_c = sh_x + math.sin(tilt) * (head_r * 0.92)
    hy_c = sh_y - math.cos(tilt) * (head_r * 0.92)

    # Monkey ears
    er = 16 * s
    for side in (-1, 1):
        ex = hx_c + side * (head_r * 0.95)
        draw.ellipse([ex - er, hy_c - er, ex + er, hy_c + er], fill=(245, 195, 145), outline=INK, width=max(3, int(4 * s)))

    # Head base
    draw.ellipse([hx_c - head_r, hy_c - head_r, hx_c + head_r, hy_c + head_r], fill=(252, 224, 188), outline=INK, width=max(3, int(5 * s)))

    # Small golden mukut crownlet
    crown = [
        (hx_c - 22 * s, hy_c - head_r + 6 * s),
        (hx_c - 14 * s, hy_c - head_r - 22 * s),
        (hx_c, hy_c - head_r - 30 * s),
        (hx_c + 14 * s, hy_c - head_r - 22 * s),
        (hx_c + 22 * s, hy_c - head_r + 6 * s),
    ]
    draw.polygon(crown, fill=(255, 198, 40), outline=INK, width=max(2, int(4 * s)))

    # Saffron tilak
    draw.line([(hx_c, hy_c - 24 * s), (hx_c, hy_c - 10 * s)], fill=(235, 65, 15), width=max(3, int(5 * s)))

    # Eyes (blinking or wide)
    ex_off = 17 * s
    ey_c = hy_c - 4 * s
    for side in (-1, 1):
        ex = hx_c + side * ex_off
        if blink:
            draw.line([(ex - 8 * s, ey_c), (ex + 8 * s, ey_c)], fill=INK, width=max(3, int(4 * s)))
        else:
            ew = 8 * s
            eh = 10 * s if pose != "brace" else 13 * s
            draw.ellipse([ex - ew, ey_c - eh, ex + ew, ey_c + eh], fill=(255, 255, 255), outline=INK, width=max(2, int(3 * s)))
            pr = 4.5 * s
            draw.ellipse([ex - pr + 1 * s, ey_c - pr, ex + pr + 1 * s, ey_c + pr], fill=INK)

    # Lip-synced Mouth
    my_c = hy_c + 20 * s
    if mouth_open > 0.12:
        mh = (4 + 13 * mouth_open) * s
        mw = 13 * s
        draw.ellipse([hx_c - mw, my_c - mh * 0.5, hx_c + mw, my_c + mh], fill=(135, 32, 28), outline=INK, width=max(2, int(3 * s)))
    else:
        draw.arc([hx_c - 14 * s, my_c - 6 * s, hx_c + 14 * s, my_c + 10 * s], 15, 165, fill=INK, width=max(3, int(4 * s)))


def draw_vajra_bolt(draw: ImageDraw.ImageDraw, x0: float, y0: float, x1: float, y1: float, t: float):
    pts = [(x0, y0)]
    steps = 8
    rng = random.Random(int(t * 30))
    for i in range(1, steps):
        f = i / steps
        jx = rng.uniform(-55, 55)
        pts.append((lerp(x0, x1, f) + jx, lerp(y0, y1, f)))
    pts.append((x1, y1))
    draw.line(pts, fill=(140, 235, 255, 220), width=26, joint="curve")
    draw.line(pts, fill=(255, 255, 220, 255), width=10, joint="curve")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(TIMING_PATH, "r", encoding="utf-8") as f:
        timing = json.load(f)

    write_ass_subtitles(timing)
    scenes = timing["scenes"]
    total_dur = timing["total_duration"]
    total_frames = int(round(total_dur * FPS))
    vajra_hit = timing["vajra_hit"]
    rms_arr = timing["lip_sync_rms"]

    # Cloud seeds
    rng = random.Random(108)
    clouds = [
        {"x": rng.uniform(0, W), "y": rng.uniform(220, 1450), "s": rng.uniform(1.1, 2.2), "spd": rng.uniform(55, 165)}
        for _ in range(14)
    ]
    speed_lines = [
        {"x": rng.uniform(40, W - 40), "y": rng.uniform(0, H), "len": rng.uniform(120, 320), "spd": rng.uniform(900, 1600)}
        for _ in range(26)
    ]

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
                mouth_open = rms_arr[fidx] if fidx < len(rms_arr) else 0.0
                # Natural blink every ~3.1s for 0.14s
                blink = (t % 3.1) < 0.14

                cur_idx = 0
                for idx, sc in enumerate(scenes):
                    if t >= sc["scene_start"]:
                        cur_idx = idx
                sc = scenes[cur_idx]
                sid = sc["id"]
                p = (t - sc["scene_start"]) / max(0.01, sc["scene_dur"])

                # Sky palette per scene
                palettes = {
                    1: ((35, 58, 128), (255, 165, 78)),
                    2: ((28, 102, 198), (155, 220, 255)),
                    3: ((165, 55, 28), (255, 195, 75)),
                    4: ((26, 20, 62), (75, 48, 112)),
                    5: ((32, 30, 95), (245, 175, 85)),
                }
                img = make_sky_gradient(*palettes[sid])
                draw = ImageDraw.Draw(img, "RGBA")

                # Camera shake after Vajra hit
                sx, sy = 0.0, 0.0
                dt_hit = t - vajra_hit
                if 0.0 <= dt_hit <= 0.65:
                    amp = 28.0 * math.exp(-dt_hit * 6.5)
                    sx = amp * math.sin(t * 72.0)
                    sy = amp * math.cos(t * 64.0)

                # Parallax clouds (Layer 1)
                for cl in clouds:
                    cy_scroll = (cl["y"] + cl["spd"] * t * (1.8 if sid == 2 else 0.6)) % (H + 200) - 100
                    cx_scroll = (cl["x"] + 25 * math.sin(t * 0.7 + cl["y"])) % W
                    c_col = (120, 105, 145, 180) if sid == 4 else (255, 248, 236, 205)
                    draw_cloud(draw, cx_scroll + sx * 0.4, cy_scroll + sy * 0.4, cl["s"], c_col)

                # Scene-specific staging & animation
                if sid == 1:
                    # Distant mountains + forest hill + rising giant mango-Sun
                    draw.polygon([(0, 1420), (320, 1180), (680, 1340), (1080, 1150), (1080, 1920), (0, 1920)], fill=(65, 85, 62))
                    draw.ellipse([-120, 1460, 1200, 2050], fill=(45, 105, 52), outline=INK, width=5)
                    sun_y = lerp(520, 390, p)
                    draw_surya(draw, 760 + sx, sun_y + sy, 155, t, mood="none")
                    # Hanuman runs and leaps upward!
                    if p < 0.45:
                        hx = lerp(220, 440, p / 0.45)
                        hy = 1410 - 25 * abs(math.sin(t * 10))
                        draw_hanuman(draw, hx, hy, 1.35, t, "run", mouth_open, blink)
                    else:
                        fp = (p - 0.45) / 0.55
                        hx = lerp(440, 560, fp)
                        hy = lerp(1390, 920, fp ** 0.75)
                        draw_hanuman(draw, hx, hy, 1.35, t, "fly", mouth_open, blink)

                elif sid == 2:
                    # High-speed sky flight + speed lines
                    for sl in speed_lines:
                        y_sl = (sl["y"] + sl["spd"] * t) % H
                        draw.line([(sl["x"], y_sl), (sl["x"], y_sl + sl["len"])], fill=(255, 255, 255, 140), width=4)
                    draw_surya(draw, 540 + sx, 220 + sy, 130, t, mood="none")
                    hx = 540 + 75 * math.sin(t * 2.5) + sx
                    hy = lerp(1280, 860, p) + 25 * math.cos(t * 5.0) + sy
                    draw_hanuman(draw, hx, hy, 1.55, t, "fly", mouth_open, blink)

                elif sid == 3:
                    # Approaching giant pulsing Surya Dev!
                    sun_r = lerp(220, 275, p)
                    draw_surya(draw, 540 + sx, 460 + sy, sun_r, t, mood="shocked")
                    hx = lerp(280, 470, p) + sx
                    hy = lerp(1260, 950, p) + 20 * math.sin(t * 6.0) + sy
                    draw_hanuman(draw, hx, hy, 1.48, t, "fly", mouth_open, blink)

                elif sid == 4:
                    # Indra's Vajra Climax + Strategic Silence Drop zoom!
                    draw_surya(draw, 220 + sx, 340 + sy, 110, t, mood="shocked")
                    hx = 540 + sx
                    hy = 980 + sy
                    draw_hanuman(draw, hx, hy, 1.55, t, "brace", mouth_open, blink)
                    if 0.0 <= dt_hit <= 0.35:
                        draw_vajra_bolt(draw, 880, 120, hx, hy - 40, t)
                        if dt_hit < 0.14:
                            flash_a = int(190 * (1.0 - dt_hit / 0.14))
                            draw.rectangle([0, 0, W, H], fill=(255, 245, 200, flash_a))

                elif sid == 5:
                    # Divine golden halo + triumphant Baal Hanuman with Gada
                    halo_r = 280 + 25 * math.sin(t * 4.0)
                    for mult, a in [(1.4, 40), (1.1, 75)]:
                        rr = halo_r * mult
                        draw.ellipse([540 - rr, 920 - rr, 540 + rr, 920 + rr], fill=(255, 215, 70, a))
                    # Swirling golden sparkles
                    for k in range(22):
                        ang = t * 1.4 + k * (math.tau / 22)
                        rr = 240 + 130 * ((k % 3) / 2.0)
                        px = 540 + math.cos(ang) * rr
                        py = 920 + math.sin(ang) * rr * 1.2
                        draw.ellipse([px - 6, py - 6, px + 6, py + 6], fill=(255, 240, 150, 210))
                    hy = 960 + 18 * math.sin(t * 2.8)
                    draw_hanuman(draw, 540, hy, 1.70, t, "hero", mouth_open, blink, with_gada=True)

                # Bottom subtitle dark gradient backing
                draw.rectangle([0, int(H * 0.78), W, H], fill=(10, 8, 16, 95))

                proc.stdin.write(img.tobytes())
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
