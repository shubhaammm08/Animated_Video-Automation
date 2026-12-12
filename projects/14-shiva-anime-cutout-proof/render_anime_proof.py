"""
Render 18.63s Proof Clip: Rudra Awakening (Semi-Realistic Anime Cutout Rig)
- 4-layer parallax environment grounded in scraped Wikimedia temple references
- Anatomically proportioned anime Lord Shiva cutout rig with articulated Trishul arm,
  swinging Damaru arm, flowing multi-strand Jata hair, blinking eyes, & third-eye ignition
- Word-by-word Gold/White pop highlight ASS captions (NO ugly dark bar!)
"""
import json
import math
import os
import random
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(BASE_DIR, "..", ".."))
TIMING_PATH = os.path.join(BASE_DIR, "assets", "audio", "timing.json")
REFS_DIR = os.path.join(BASE_DIR, "assets", "refs")
FONTS_DIR = os.path.join(REPO_ROOT, "skills", "puppet-skill", "engine", "fonts")
ASS_PATH = os.path.join(BASE_DIR, "assets", "audio", "subtitles.ass")
OUT_DIR = os.path.join(BASE_DIR, "renders", "final")
OUT_MP4 = os.path.join(OUT_DIR, "shiva-anime-proof-9x16.mp4")
LOG_PATH = os.path.join(OUT_DIR, "ffmpeg_render.log")

W, H = 1080, 1920
FPS = 30
INK = (16, 12, 22)


def ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60.0
    return f"{h}:{m:02d}:{s:05.2f}"


def write_word_pop_ass(timing: dict) -> None:
    """Word-by-word gold/white pop highlight captions with bold outline, NO dark bar."""
    header = """[Script Info]
Title: Rudra Awakening - Word-by-Word Pop Captions
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: HookTop,Cinzel,56,&H0038D4FF,&H000000FF,&H00080610,&H00000000,-1,0,0,0,100,100,3,0,1,5,3,8,60,60,120,1
Style: PopCap,Poppins,52,&H00FFFFFF,&H00FFFFFF,&H00080610,&H00000000,-1,0,0,0,100,100,1,0,1,6,3,2,70,70,220,1
Style: FinaleHi,Tiro Devanagari Hindi,82,&H0038D4FF,&H000000FF,&H00080610,&H00000000,0,0,0,0,100,100,0,0,1,6,3,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = [
        f"Dialogue: 2,{ass_time(0.00)},{ass_time(2.20)},HookTop,,0,0,0,,{{\\fad(60,250)}}RUDRA AWAKENS",
    ]

    for sc in timing["scenes"]:
        words = sc["en_words"]
        # Group into chunks of 3-4 words for punchy readability
        chunks = [words[i : i + 4] for i in range(0, len(words), 4)]
        for ch in chunks:
            c_start = ch[0]["start"]
            c_end = ch[-1]["end"] + 0.15
            # Emit one event per active word inside the chunk so active word glows gold & pops!
            for idx, active in enumerate(ch):
                w_start = active["start"]
                w_end = active["end"] if idx < len(ch) - 1 else c_end
                parts = []
                for j, item in enumerate(ch):
                    if j == idx:
                        parts.append(
                            f"{{\\c&H0038D4FF&\\fscx114\\fscy114\\t(0,90,\\fscx104\\fscy104)}}{item['word']}{{\\r}}"
                        )
                    else:
                        parts.append(item["word"])
                line_txt = " ".join(parts)
                events.append(
                    f"Dialogue: 1,{ass_time(w_start)},{ass_time(w_end)},PopCap,,0,0,0,,{line_txt}"
                )

    total = timing["total_duration"]
    events.append(
        f"Dialogue: 3,{ass_time(total - 1.8)},{ass_time(total)},FinaleHi,,0,0,0,,{{\\pos(540,340)\\fad(250,200)}}॥ हर हर महादेव ॥"
    )

    with open(ASS_PATH, "w", encoding="utf-8") as f:
        f.write(header + "\n".join(events) + "\n")


def prepare_temple_layers():
    """Color-grade scraped Wikimedia temple photos into multi-layer parallax plates."""
    bg_raw = Image.open(os.path.join(REFS_DIR, "shiva", "ref_02.jpg")).convert("RGB")
    bg_raw = bg_raw.resize((1320, 2240), Image.Resampling.LANCZOS)
    # Twilight cosmic indigo-slate tint + moody contrast
    bg_arr = np.asarray(bg_raw, dtype=np.float32)
    bg_arr[:, :, 0] *= 0.42
    bg_arr[:, :, 1] *= 0.46
    bg_arr[:, :, 2] = np.clip(bg_arr[:, :, 2] * 0.72 + 22.0, 0, 255)
    bg_temple = Image.fromarray(np.clip(bg_arr, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.8))

    fg_raw = Image.open(os.path.join(REFS_DIR, "temple", "ref_01.jpg")).convert("RGB")
    fg_pillar = fg_raw.crop((80, 0, 420, 1280)).resize((280, 2100), Image.Resampling.LANCZOS)
    fg_arr = np.asarray(fg_pillar, dtype=np.float32)
    fg_arr[:, :, 0] *= 0.25
    fg_arr[:, :, 1] *= 0.26
    fg_arr[:, :, 2] *= 0.36
    fg_pillar = Image.fromarray(np.clip(fg_arr, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4.5))
    return bg_temple, fg_pillar


def draw_prabhamandala(draw: ImageDraw.ImageDraw, cx: float, cy: float, radius: float, t: float, power: float):
    """Blazing Chola Nataraja-inspired sacred fire ring behind Shiva."""
    # Soft outer aura
    for m, a in [(1.45, int(35 * power)), (1.18, int(65 * power))]:
        rr = radius * m
        draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(255, 165, 40, a))
    # Outer ring
    draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], outline=(255, 195, 60, int(195 * power)), width=8)
    # Rotating sacred flames around circumference
    n_flames = 24
    for i in range(n_flames):
        ang = t * 0.75 + i * (math.tau / n_flames)
        r0 = radius * 0.98
        r1 = radius * (1.16 + 0.08 * math.sin(t * 7.0 + i * 1.3))
        px0, py0 = cx + math.cos(ang - 0.06) * r0, cy + math.sin(ang - 0.06) * r0
        px1, py1 = cx + math.cos(ang) * r1, cy + math.sin(ang) * r1
        px2, py2 = cx + math.cos(ang + 0.06) * r0, cy + math.sin(ang + 0.06) * r0
        draw.polygon([(px0, py0), (px1, py1), (px2, py2)], fill=(255, 175, 45, int(210 * power)))


def draw_anime_shiva(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    scale: float,
    t: float,
    eye_power: float,
    arm_lift: float,
    blink: bool,
):
    """
    Anatomically proportioned semi-realistic anime Lord Shiva cutout rig:
    - Sculpted jawline, sharp anime eyes, glowing third eye, vibhuti, crescent moon
    - Multi-strand flowing Jata hair & swirling sash
    - Articulated right arm wielding ornate golden Trishul + left arm with Damaru
    """
    s = scale
    skin = (158, 196, 232)
    skin_shadow = (112, 150, 194)

    # 1. Flowing multi-strand Jata hair behind head/shoulders
    for strand in range(-4, 5):
        pts = []
        base_x = cx + strand * 16 * s
        base_y = cy - 165 * s
        for k in range(8):
            frac = k / 7.0
            wx = base_x + strand * 26 * s * frac + (22 + 12 * eye_power) * s * math.sin(t * 5.2 - frac * 3.0 + strand * 0.6)
            wy = base_y + 220 * s * frac
            pts.append((wx, wy))
        draw.line(pts, fill=(28, 22, 34), width=max(5, int(14 * s)), joint="curve")

    # 2. Flowing crimson-saffron shoulder sash behind torso
    sash_pts = []
    for k in range(7):
        f = k / 6.0
        sx = cx - 95 * s - 120 * s * f
        sy = cy - 45 * s + 160 * s * f + 24 * s * math.sin(t * 6.0 - f * 3.5)
        sash_pts.append((sx, sy))
    draw.line(sash_pts, fill=(215, 68, 28, 235), width=max(8, int(24 * s)), joint="curve")

    # 3. Torso (broad athletic shoulders tapering to waist) + Tiger-skin dhoti
    torso = [
        (cx - 88 * s, cy - 72 * s),
        (cx + 88 * s, cy - 72 * s),
        (cx + 52 * s, cy + 125 * s),
        (cx - 52 * s, cy + 125 * s),
    ]
    draw.polygon(torso, fill=skin, outline=INK, width=max(3, int(4 * s)))
    # Subtle chest/pectoral shading lines
    draw.arc([cx - 68 * s, cy - 52 * s, cx - 4 * s, cy + 8 * s], 10, 160, fill=skin_shadow, width=max(2, int(4 * s)))
    draw.arc([cx + 4 * s, cy - 52 * s, cx + 68 * s, cy + 8 * s], 20, 170, fill=skin_shadow, width=max(2, int(4 * s)))

    # Rudraksha mala necklaces
    for r_y in (cy - 45 * s, cy - 18 * s):
        draw.arc([cx - 52 * s, r_y - 35 * s, cx + 52 * s, r_y + 35 * s], 15, 165, fill=(115, 58, 24), width=max(4, int(9 * s)))

    # Tiger-skin waist wrap
    dhoti = [
        (cx - 58 * s, cy + 120 * s),
        (cx + 58 * s, cy + 120 * s),
        (cx + 84 * s, cy + 290 * s),
        (cx - 84 * s, cy + 290 * s),
    ]
    draw.polygon(dhoti, fill=(212, 132, 34), outline=INK, width=max(3, int(4 * s)))
    # Tiger stripes
    for sy_off in (155, 195, 235):
        draw.line([(cx - 48 * s, cy + sy_off * s), (cx + 42 * s, cy + (sy_off + 14) * s)], fill=(35, 22, 14), width=max(2, int(5 * s)))

    # 4. Articulated Left Arm (holding swinging Damaru)
    l_sh = (cx - 85 * s, cy - 58 * s)
    l_ang1 = 2.15 + 0.12 * math.sin(t * 3.0)
    l_elb = (l_sh[0] + math.cos(l_ang1) * 95 * s, l_sh[1] + math.sin(l_ang1) * 95 * s)
    l_ang2 = 1.65 - 0.20 * math.sin(t * 4.5)
    l_hand = (l_elb[0] + math.cos(l_ang2) * 88 * s, l_elb[1] + math.sin(l_ang2) * 88 * s)
    draw.line([l_sh, l_elb, l_hand], fill=skin, width=max(8, int(30 * s)), joint="curve")
    draw.line([l_sh, l_elb, l_hand], fill=INK, width=max(2, int(4 * s)), joint="curve")
    # Damaru in left hand
    dx, dy = l_hand[0], l_hand[1] + 10 * s
    draw.polygon([(dx - 22 * s, dy - 18 * s), (dx + 22 * s, dy - 18 * s), (dx, dy), (dx + 22 * s, dy + 18 * s), (dx - 22 * s, dy + 18 * s), (dx, dy)], fill=(215, 162, 55), outline=INK, width=3)

    # 5. Articulated Right Arm + Ornate Golden Trishul (lifts & thrusts dynamically!)
    r_sh = (cx + 85 * s, cy - 58 * s)
    r_ang1 = -0.35 - 0.55 * arm_lift
    r_elb = (r_sh[0] + math.cos(r_ang1) * 98 * s, r_sh[1] + math.sin(r_ang1) * 98 * s)
    r_ang2 = -1.25 - 0.25 * arm_lift
    r_hand = (r_elb[0] + math.cos(r_ang2) * 92 * s, r_elb[1] + math.sin(r_ang2) * 92 * s)
    draw.line([r_sh, r_elb, r_hand], fill=skin, width=max(8, int(30 * s)), joint="curve")
    draw.line([r_sh, r_elb, r_hand], fill=INK, width=max(2, int(4 * s)), joint="curve")

    # Ornate Golden Trishul anchored in right hand
    tr_ang = -math.pi * 0.5 + 0.14 * (1.0 - arm_lift)
    tx_bot = r_hand[0] - math.cos(tr_ang) * 260 * s
    ty_bot = r_hand[1] - math.sin(tr_ang) * 260 * s
    tx_top = r_hand[0] + math.cos(tr_ang) * 290 * s
    ty_top = r_hand[1] + math.sin(tr_ang) * 290 * s
    gold = (255, 206, 64)
    draw.line([(tx_bot, ty_bot), (tx_top, ty_top)], fill=gold, width=max(5, int(11 * s)))
    # Trishul prongs
    prong_base = (r_hand[0] + math.cos(tr_ang) * 215 * s, r_hand[1] + math.sin(tr_ang) * 215 * s)
    draw.arc([prong_base[0] - 46 * s, prong_base[1] - 42 * s, prong_base[0] + 46 * s, prong_base[1] + 42 * s], 10, 170, fill=gold, width=max(4, int(10 * s)))
    draw.polygon([(tx_top - 10 * s, ty_top + 28 * s), (tx_top + 10 * s, ty_top + 28 * s), (tx_top, ty_top - 48 * s)], fill=(255, 232, 130), outline=INK, width=2)

    # 6. Neck & Sculpted Anime Head (pointed chin, high cheekbones, crescent moon, third eye)
    draw.rectangle([cx - 24 * s, cy - 115 * s, cx + 24 * s, cy - 68 * s], fill=skin_shadow)
    hy = cy - 165 * s
    head_poly = [
        (cx - 48 * s, hy - 54 * s),
        (cx + 48 * s, hy - 54 * s),
        (cx + 52 * s, hy + 6 * s),
        (cx + 34 * s, hy + 46 * s),
        (cx, hy + 66 * s),
        (cx - 34 * s, hy + 46 * s),
        (cx - 52 * s, hy + 6 * s),
    ]
    draw.polygon(head_poly, fill=skin, outline=INK, width=max(3, int(4 * s)))

    # Jata topknot + Crescent Moon
    draw.ellipse([cx - 34 * s, hy - 112 * s, cx + 34 * s, hy - 48 * s], fill=(24, 18, 30), outline=INK, width=3)
    draw.arc([cx + 12 * s, hy - 104 * s, cx + 54 * s, hy - 62 * s], 250, 95, fill=(255, 248, 210), width=max(4, int(8 * s)))

    # Vibhuti (three ash lines) on forehead
    for vy in (-34, -26, -18):
        draw.line([(cx - 26 * s, hy + vy * s), (cx + 26 * s, hy + vy * s)], fill=(238, 244, 252), width=max(2, int(3 * s)))

    # Third Eye (ignites with golden-amber glow!)
    if eye_power > 0.15:
        er = (12 + 18 * eye_power) * s
        draw.ellipse([cx - er, hy - 26 * s - er, cx + er, hy - 26 * s + er], fill=(255, 195, 55, int(180 * eye_power)))
        draw.ellipse([cx - 5 * s, hy - 34 * s, cx + 5 * s, hy - 18 * s], fill=(255, 250, 210), outline=(220, 75, 20), width=2)

    # Sharp Anime Eyes
    ey = hy - 2 * s
    for side in (-1, 1):
        ex = cx + side * 24 * s
        if blink:
            draw.line([(ex - 12 * s, ey), (ex + 12 * s, ey)], fill=INK, width=max(2, int(4 * s)))
        else:
            draw.polygon([(ex - 13 * s, ey + 2 * s), (ex, ey - 7 * s), (ex + 13 * s, ey + 1 * s), (ex, ey + 7 * s)], fill=(250, 252, 255), outline=INK, width=2)
            iris_col = (255, 195, 55) if eye_power > 0.5 else (32, 48, 82)
            draw.ellipse([ex - 5 * s, ey - 5 * s, ex + 5 * s, ey + 5 * s], fill=iris_col)

    # Calm resolute mouth
    draw.line([(cx - 12 * s, hy + 34 * s), (cx + 12 * s, hy + 34 * s)], fill=INK, width=max(2, int(3 * s)))


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(TIMING_PATH, "r", encoding="utf-8") as f:
        timing = json.load(f)

    write_word_pop_ass(timing)
    bg_temple, fg_pillar = prepare_temple_layers()
    total_dur = timing["total_duration"]
    total_frames = int(round(total_dur * FPS))
    impact_t = timing["impact_t"]

    rng = random.Random(108)
    embers = [
        {"x": rng.uniform(0, W), "y": rng.uniform(0, H), "vy": rng.uniform(60, 150), "r": rng.uniform(2, 5), "ph": rng.uniform(0, 6.28)}
        for _ in range(44)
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
                prog = t / total_dur

                # Camera parallax & impact spring shake
                sx, sy = 0.0, 0.0
                dt_hit = t - impact_t
                if 0.0 <= dt_hit <= 0.70:
                    amp = 24.0 * math.exp(-dt_hit * 5.8)
                    sx = amp * math.sin(t * 70.0)
                    sy = amp * math.cos(t * 62.0)

                # Layer 2: Distant Temple Parallax
                bx = int(120 - 110 * prog + sx * 0.35)
                by = int(160 - 140 * prog + sy * 0.35)
                frame = bg_temple.crop((bx, by, bx + W, by + H)).copy()
                draw = ImageDraw.Draw(frame, "RGBA")

                # Volumetric golden god-rays
                for ray_i in range(4):
                    rx = 220 + ray_i * 210 + 35 * math.sin(t * 0.8 + ray_i)
                    draw.polygon([(rx - 40, 0), (rx + 40, 0), (rx + 210, H), (rx - 140, H)], fill=(255, 200, 95, 22))

                # Eye ignition & arm thrust animation curves
                eye_power = 0.15 if t < impact_t else min(1.0, 0.35 + 0.65 * min(1.0, (t - impact_t) / 0.45))
                arm_lift = 0.20 + 0.80 * (0.5 + 0.5 * math.sin(max(0.0, t - impact_t) * 1.4)) if t >= impact_t else 0.15 * prog
                blink = (t % 3.4) < 0.13

                # Layer 4: Blazing Prabhamandala Ring behind Shiva
                shiva_y = 980 + 18 * math.sin(t * 2.2) + sy * 0.7
                shiva_x = 540 + sx * 0.7
                draw_prabhamandala(draw, shiva_x, shiva_y - 40, 390, t, eye_power)

                # Layer 5: Articulated Semi-Realistic Anime Shiva
                shiva_scale = 1.42 + 0.12 * min(1.0, prog * 1.3)
                draw_anime_shiva(draw, shiva_x, shiva_y, shiva_scale, t, eye_power, arm_lift, blink)

                # Flash on Third Eye Awakening!
                if 0.0 <= dt_hit <= 0.18:
                    fa = int(165 * (1.0 - dt_hit / 0.18))
                    draw.rectangle([0, 0, W, H], fill=(255, 232, 165, fa))

                # Layer 6: Blurred Foreground Stone Pillars (fast parallax!)
                fg_off_y = int(80 - 70 * prog + sy * 1.25)
                frame.paste(fg_pillar, (int(-165 + 45 * prog + sx * 1.25), fg_off_y))
                frame.paste(fg_pillar, (int(W - 115 - 45 * prog + sx * 1.25), fg_off_y))

                # Layer 7: Embers
                draw2 = ImageDraw.Draw(frame, "RGBA")
                for eb in embers:
                    ey = (eb["y"] - eb["vy"] * t) % H
                    ex = (eb["x"] + 22 * math.sin(t * 2.1 + eb["ph"])) % W
                    r = eb["r"]
                    draw2.ellipse([ex - r, ey - r, ex + r, ey + r], fill=(255, 210, 95, 200))

                proc.stdin.write(frame.tobytes())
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
