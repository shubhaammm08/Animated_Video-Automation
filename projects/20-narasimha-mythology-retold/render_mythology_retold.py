"""
Upgraded @MythologyRetold-x8r Style Short (Project 20: Narasimha Avatar):
- Radial backlight glows behind every portrait (matching reverse-engineered keyframes_sheet.png)
- Ornate faceted anatomy: pectoral/clavicle shading, golden bajuband armbands with gems,
  kundal earrings, sacred janeu thread, 3 vibhuti lines, dhoti pleats & animated tears
- Ornate glowing-archway palace shot + shattered pillar reveal
- Top-Center Pill + Large Gold Power-Word Hindi Captions (Spacing=0 for crisp Devanagari!)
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
OUT_MP4 = os.path.join(OUT_DIR, "narasimha-mythology-retold-9x16.mp4")
LOG_PATH = os.path.join(OUT_DIR, "ffmpeg_render.log")

W, H = 1080, 1920
FPS = 30


def ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60.0
    return f"{h}:{m:02d}:{s:05.2f}"


def write_top_pill_ass(timing: dict) -> None:
    """BIG, BOLD English Word-Pop Captions in Center (no dark box, crisp thick outline)."""
    header = """[Script Info]
Title: Narasimha @MythologyRetold-x8r - Big Center English Captions
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: CenterBig,Poppins,76,&H00FFFFFF,&H00FFFFFF,&H0006040C,&H00000000,-1,0,0,0,100,100,1,0,1,8,4,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    for sc in timing["scenes"]:
        words = sc["words"]
        chunks = [words[i : i + 3] for i in range(0, len(words), 3)]
        for ch in chunks:
            c_end = ch[-1]["end"] + 0.14
            for idx, active in enumerate(ch):
                w_start = active["start"]
                w_end = active["end"] if idx < len(ch) - 1 else c_end
                parts = []
                for j, item in enumerate(ch):
                    if j == idx:
                        parts.append(
                            f"{{\\c&H0038D4FF&\\fscx118\\fscy118\\t(0,80,\\fscx106\\fscy106)}}{item['word']}{{\\r}}"
                        )
                    elif item["is_power"]:
                        parts.append(f"{{\\c&H0078E5FF&}}{item['word']}{{\\r}}")
                    else:
                        parts.append(item["word"])
                events.append(
                    f"Dialogue: 1,{ass_time(w_start)},{ass_time(w_end)},CenterBig,,0,0,0,,{{\\pos(540,980)}}{' '.join(parts)}"
                )

    with open(ASS_PATH, "w", encoding="utf-8") as f:
        f.write(header + "\n".join(events) + "\n")


def make_radial_glow_bg(edge_rgb, glow_rgb, t: float, stars: list) -> Image.Image:
    """Deep dark-edge background with warm radial center glow matching @MythologyRetold-x8r."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = (xx - W * 0.5) / (W * 0.52)
    dy = (yy - H * 0.45) / (H * 0.36)
    d = np.sqrt(dx * dx + dy * dy)
    g = np.clip(1.0 - d * 0.78, 0.0, 1.0) ** 1.5

    arr = np.zeros((H, W, 3), dtype=np.float32)
    for c in range(3):
        arr[:, :, c] = edge_rgb[c] + (glow_rgb[c] - edge_rgb[c]) * g
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")
    draw = ImageDraw.Draw(img, "RGBA")

    for i, y_band in enumerate([320, 560, 820]):
        pts = [(0, y_band), (360, y_band - 55), (720, y_band + 35), (W, y_band - 40), (W, H), (0, H)]
        draw.polygon(pts, fill=(255, 255, 255, 8 + i * 3))

    for sx, sy, sr, ph in stars:
        py = (sy - 18.0 * t) % H
        alpha = int(110 + 110 * math.sin(t * 2.5 + ph))
        draw.ellipse([sx - sr, py - sr, sx + sr, py + sr], fill=(255, 238, 195, max(20, alpha)))
    return img


def draw_concentric_halo(draw: ImageDraw.ImageDraw, cx: float, cy: float, base_r: float, t: float, col=(255, 195, 75)):
    for k in range(4):
        rr = base_r + ((t * 55.0 + k * 90.0) % 360.0)
        alpha = max(0, int(135 * (1.0 - (rr - base_r) / 360.0)))
        draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(col[0], col[1], col[2], alpha), width=4)


def draw_ornate_archway(draw: ImageDraw.ImageDraw, cx: float, glow_col=(255, 195, 85), pillar_split: float = 0.0, crack_p: float = 0.0):
    """Ornate glowing palace archway + central pillar that cracks & splits open!"""
    draw.rectangle([0, 240, 160, 1800], fill=(16, 20, 42, 235))
    draw.rectangle([W - 160, 240, W, 1800], fill=(16, 20, 42, 235))
    draw.chord([210, 280, 870, 940], 180, 360, fill=(glow_col[0], glow_col[1], glow_col[2], 70), outline=(235, 185, 75), width=10)
    draw.rectangle([210, 610, 245, 1780], fill=(215, 165, 65, 220))
    draw.rectangle([835, 610, 870, 1780], fill=(215, 165, 65, 220))
    for a in np.linspace(math.pi + 0.25, math.tau - 0.25, 7):
        jx = 540 + math.cos(a) * 330
        jy = 610 + math.sin(a) * 330
        draw.ellipse([jx - 10, jy - 10, jx + 10, jy + 10], fill=(220, 55, 45), outline=(255, 225, 115), width=3)

    # Central stone pillar (splits apart left/right when Narasimha bursts out!)
    off = 320 * pillar_split
    if pillar_split < 0.95:
        draw.rectangle([cx - 65 - off, 300, cx - off, 1760], fill=(92, 62, 54, 240))
        draw.rectangle([cx + off, 300, cx + 65 + off, 1760], fill=(54, 34, 36, 240))
        if crack_p > 0.05:
            # Glowing golden fracture lines spreading up the pillar!
            pts = [(cx, 1120), (cx - 24, 960), (cx + 28, 790), (cx - 18, 620), (cx + 12, 460)]
            n_seg = max(2, int(len(pts) * crack_p))
            draw.line(pts[:n_seg], fill=(255, 225, 95), width=10, joint="curve")
            # Flying stone debris chunks!
            for di in range(8):
                ang = (di / 8.0) * math.tau
                dist = 240 * crack_p
                dx = cx + math.cos(ang) * dist
                dy = 1040 + math.sin(ang) * dist + 140 * (crack_p ** 2)
                draw.polygon([(dx - 16, dy - 12), (dx + 18, dy - 6), (dx + 8, dy + 16), (dx - 12, dy + 10)], fill=(115, 78, 64), outline=(24, 14, 10), width=3)


def draw_detailed_split_char(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    s: float,
    skin_l,
    skin_r,
    cloth_l,
    cloth_r,
    crown_col,
    t: float,
    mouth_open: float,
    blink: bool,
    namaste: bool = False,
    lion_mane: bool = False,
    raise_mace: float = 0.0,
    tear: bool = False,
):
    """Ornate @MythologyRetold-x8r portrait with pectoral facets, bajuband gems, kundal earrings, janeu & tears."""
    # Torso & Pectoral shading facets
    draw.polygon([(cx - 195 * s, cy + 380 * s), (cx - 155 * s, cy + 40 * s), (cx, cy + 20 * s), (cx, cy + 380 * s)], fill=skin_l)
    draw.polygon([(cx, cy + 20 * s), (cx + 155 * s, cy + 40 * s), (cx + 195 * s, cy + 380 * s), (cx, cy + 380 * s)], fill=skin_r)
    # Pectoral shading triangles
    draw.polygon([(cx - 130 * s, cy + 65 * s), (cx - 12 * s, cy + 65 * s), (cx - 25 * s, cy + 145 * s)], fill=(int(skin_l[0]*0.85), int(skin_l[1]*0.85), int(skin_l[2]*0.85)))
    draw.polygon([(cx + 12 * s, cy + 65 * s), (cx + 130 * s, cy + 65 * s), (cx + 25 * s, cy + 145 * s)], fill=(int(skin_r[0]*0.80), int(skin_r[1]*0.80), int(skin_r[2]*0.80)))

    # Golden Bajuband armbands with crimson diamond gems
    for side, col in ((-1, skin_l), (1, skin_r)):
        bx = cx + side * 165 * s
        by = cy + 155 * s
        draw.line([(bx - 24 * s, by), (bx + 24 * s, by)], fill=crown_col, width=max(4, int(12 * s)))
        draw.polygon([(bx, by - 14 * s), (bx + 12 * s, by), (bx, by + 14 * s), (bx - 12 * s, by)], fill=(215, 42, 42))

    # Sacred Janeu thread & Diagonal sash
    draw.line([(cx - 95 * s, cy + 28 * s), (cx + 135 * s, cy + 370 * s)], fill=(255, 242, 200), width=max(3, int(6 * s)))
    draw.polygon([(cx - 150 * s, cy + 45 * s), (cx - 65 * s, cy + 45 * s), (cx + 165 * s, cy + 380 * s), (cx + 75 * s, cy + 380 * s)], fill=cloth_l)
    draw.polygon([(cx, cy + 165 * s), (cx + 165 * s, cy + 380 * s), (cx + 75 * s, cy + 380 * s)], fill=cloth_r)

    # 3 Vibhuti ash lines on chest
    for vy in (110, 126, 142):
        draw.line([(cx - 32 * s, cy + vy * s), (cx + 32 * s, cy + vy * s)], fill=(245, 248, 255), width=max(2, int(4 * s)))

    # Neck & Rudraksha Necklace
    draw.rectangle([cx - 38 * s, cy - 45 * s, cx, cy + 30 * s], fill=skin_l)
    draw.rectangle([cx, cy - 45 * s, cx + 38 * s, cy + 30 * s], fill=skin_r)
    for ang in np.linspace(0.35, math.pi - 0.35, 11):
        nx = cx + math.cos(ang) * 96 * s
        ny = cy + 32 * s + math.sin(ang) * 74 * s
        draw.ellipse([nx - 8 * s, ny - 8 * s, nx + 8 * s, ny + 8 * s], fill=(165, 62, 32) if nx < cx else (95, 32, 18))

    if lion_mane:
        for i in range(16):
            a = -math.pi + (i / 15.0) * math.pi * 1.4 - 0.2 * math.pi
            mx = cx + math.cos(a) * 205 * s
            my = cy - 160 * s + math.sin(a) * 225 * s
            mcol = (255, 185, 45) if mx < cx else (175, 95, 18)
            draw.polygon([(cx, cy - 150 * s), (mx, my), (cx + math.cos(a + 0.22) * 160 * s, cy - 150 * s + math.sin(a + 0.22) * 170 * s)], fill=mcol)

    # Faceted Head & Kundal Earrings
    hy = cy - 160 * s
    for side in (-1, 1):
        ex_ear = cx + side * 105 * s
        draw.ellipse([ex_ear - 16 * s, hy + 10 * s, ex_ear + 16 * s, hy + 42 * s], outline=crown_col, width=max(3, int(6 * s)))
        draw.polygon([(ex_ear, hy + 38 * s), (ex_ear + 10 * s, hy + 52 * s), (ex_ear, hy + 66 * s), (ex_ear - 10 * s, hy + 52 * s)], fill=(45, 195, 125))

    left_face = [(cx, hy - 115 * s), (cx - 95 * s, hy - 70 * s), (cx - 102 * s, hy + 28 * s), (cx - 58 * s, hy + 102 * s), (cx, hy + 128 * s)]
    right_face = [(cx, hy - 115 * s), (cx + 95 * s, hy - 70 * s), (cx + 102 * s, hy + 28 * s), (cx + 58 * s, hy + 102 * s), (cx, hy + 128 * s)]
    draw.polygon(left_face, fill=skin_l)
    draw.polygon(right_face, fill=skin_r)

    # Faceted Crown
    draw.polygon([(cx, hy - 265 * s), (cx - 78 * s, hy - 105 * s), (cx, hy - 95 * s)], fill=crown_col)
    draw.polygon([(cx, hy - 265 * s), (cx + 78 * s, hy - 105 * s), (cx, hy - 95 * s)], fill=(int(crown_col[0] * 0.65), int(crown_col[1] * 0.65), int(crown_col[2] * 0.65)))
    draw.polygon([(cx - 8 * s, hy - 86 * s), (cx + 8 * s, hy - 86 * s), (cx, hy - 42 * s)], fill=(255, 225, 180))

    # Sharp Eyes (blinking) + Expressive Tear streak
    ey = hy - 14 * s
    for side in (-1, 1):
        ex = cx + side * 46 * s
        if blink:
            draw.line([(ex - 22 * s, ey), (ex + 22 * s, ey)], fill=(20, 12, 18), width=max(3, int(5 * s)))
        else:
            draw.polygon([(ex - 24 * s, ey + 2 * s), (ex, ey - 11 * s), (ex + 24 * s, ey + 2 * s), (ex, ey + 11 * s)], fill=(255, 248, 220))
            draw.ellipse([ex - 7 * s, ey - 7 * s, ex + 7 * s, ey + 7 * s], fill=(255, 185, 35) if lion_mane else (24, 16, 22))
        draw.line([(ex - 24 * s, ey - 22 * s - side * 5 * s), (ex + 24 * s, ey - 22 * s + side * 5 * s)], fill=(20, 12, 24), width=max(3, int(6 * s)))

    if tear:
        ty_drop = (t * 65.0) % (55 * s)
        draw.line([(cx - 46 * s, ey + 12 * s), (cx - 46 * s, ey + 12 * s + ty_drop)], fill=(215, 245, 255), width=max(2, int(4 * s)))

    # Nose ridge & Lip-Sync Mouth
    draw.line([(cx, hy - 12 * s), (cx, hy + 34 * s)], fill=(20, 14, 24, 140), width=max(2, int(4 * s)))
    my = hy + 68 * s
    if mouth_open > 0.14:
        mh = (5 + 16 * mouth_open) * s
        draw.polygon([(cx - 22 * s, my), (cx, my - mh * 0.4), (cx + 22 * s, my), (cx, my + mh)], fill=(42, 12, 16))
    else:
        draw.line([(cx - 20 * s, my), (cx + 20 * s, my)], fill=(24, 12, 18), width=max(2, int(4 * s)))

    if namaste:
        ny = cy + 165 * s + 8 * math.sin(t * 2.5)
        draw.polygon([(cx - 26 * s, ny + 55 * s), (cx, ny - 35 * s), (cx, ny + 55 * s)], fill=skin_l)
        draw.polygon([(cx, ny - 35 * s), (cx + 26 * s, ny + 55 * s), (cx, ny + 55 * s)], fill=skin_r)
    elif raise_mace != 0:
        # Articulated mace-swinging arm! raise_mace: 0->1 wind-up, >1 swing into pillar!
        sh = (cx + 125 * s, cy + 65 * s)
        ang = -0.9 - 1.2 * min(1.0, raise_mace) if raise_mace <= 1.0 else -2.1 + 1.45 * min(1.0, raise_mace - 1.0)
        elb = (sh[0] + math.cos(ang) * 115 * s, sh[1] + math.sin(ang) * 115 * s)
        hand = (elb[0] + math.cos(ang - 0.4) * 105 * s, elb[1] + math.sin(ang - 0.4) * 105 * s)
        draw.line([sh, elb, hand], fill=skin_r, width=max(8, int(28 * s)), joint="curve")
        m_end = (hand[0] + math.cos(ang - 0.8) * 185 * s, hand[1] + math.sin(ang - 0.8) * 185 * s)
        draw.line([hand, m_end], fill=crown_col, width=max(6, int(12 * s)))
        draw.ellipse([m_end[0] - 38 * s, m_end[1] - 38 * s, m_end[0] + 38 * s, m_end[1] + 38 * s], fill=crown_col)


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(TIMING_PATH, "r", encoding="utf-8") as f:
        timing = json.load(f)

    write_top_pill_ass(timing)
    scenes = timing["scenes"]
    total_dur = timing["total_duration"]
    total_frames = int(round(total_dur * FPS))
    impact_t = timing["impact_t"]
    rms_arr = timing["lip_sync_rms"]

    rng = random.Random(108)
    stars = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1.5, 4.0), rng.uniform(0, 6.28)) for _ in range(60)]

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
                blink = (t % 3.3) < 0.14

                cur_idx = 0
                for idx, sc in enumerate(scenes):
                    if t >= sc["scene_start"]:
                        cur_idx = idx
                sc = scenes[cur_idx]
                sid = sc["id"]
                p = (t - sc["scene_start"]) / max(0.01, sc["scene_dur"])

                bg_pals = {
                    1: ((12, 16, 48), (48, 82, 165)),    # Deep Indigo + Blue Glow
                    2: ((28, 12, 36), (225, 95, 32)),    # Dark Plum + Fiery Orange Glow
                    3: ((12, 24, 42), (45, 165, 185)),   # Deep Slate + Teal Glow
                    4: ((32, 16, 12), (255, 195, 65)),   # Dark Bronze + Golden Glow
                    5: ((24, 12, 48), (195, 75, 175)),   # Deep Indigo + Magenta Glow
                }
                frame = make_radial_glow_bg(*bg_pals[sid], t, stars)
                draw = ImageDraw.Draw(frame, "RGBA")

                sx, sy = 0.0, 0.0
                dt_hit = t - impact_t
                if 0.0 <= dt_hit <= 0.70:
                    amp = 22.0 * math.exp(-dt_hit * 5.5)
                    sx = amp * math.sin(t * 70.0)
                    sy = amp * math.cos(t * 62.0)

                if sid == 1:
                    draw_concentric_halo(draw, 540, 860, 240, t, (255, 155, 55))
                    draw_detailed_split_char(draw, 540, 1080, 1.30 + 0.08 * p, (175, 78, 68), (92, 34, 38), (225, 165, 45), (145, 95, 22), (255, 205, 65), t, mouth_open, blink)

                elif sid == 2:
                    draw_ornate_archway(draw, 540, (255, 135, 45), pillar_split=0.0, crack_p=0.0)
                    draw_detailed_split_char(draw, 760, 1140, 0.90, (175, 78, 68), (92, 34, 38), (225, 165, 45), (145, 95, 22), (255, 205, 65), t, mouth_open, blink, raise_mace=min(0.8, p * 1.4))
                    draw_detailed_split_char(draw, 310, 1270, 0.72, (92, 168, 238), (44, 88, 152), (255, 195, 65), (185, 125, 35), (255, 215, 95), t, 0.0, blink, namaste=True, tear=True)

                elif sid == 3:
                    if p < 0.48:
                        draw_concentric_halo(draw, 540, 880, 220, t, (115, 225, 255))
                        draw_detailed_split_char(draw, 540, 1100, 1.24 + 0.08 * p, (92, 168, 238), (44, 88, 152), (255, 195, 65), (185, 125, 35), (255, 215, 95), t, mouth_open, blink, namaste=True, tear=True)
                    else:
                        # REAL PILLAR SMASH ACTION! Wind-up -> Swing -> Impact + Cracks + Debris!
                        sp = (p - 0.48) / 0.52
                        mace_phase = 0.6 + 1.4 * min(1.0, sp * 1.5)
                        crack_p = max(0.0, (sp - 0.50) / 0.50)
                        shk_x = 18 * math.sin(t * 75) if crack_p > 0 else 0
                        draw_ornate_archway(draw, 540 + shk_x, (255, 165, 55), pillar_split=0.0, crack_p=crack_p)
                        draw_detailed_split_char(draw, 740 + shk_x, 1140, 1.02, (175, 78, 68), (92, 34, 38), (225, 165, 45), (145, 95, 22), (255, 205, 65), t, 0.0, blink, raise_mace=mace_phase)

                elif sid == 4:
                    split_p = min(1.0, p * 2.2)
                    draw_ornate_archway(draw, 540, (255, 225, 95), pillar_split=split_p, crack_p=0.0)
                    draw_concentric_halo(draw, 540 + sx, 900 + sy, 250, t, (255, 225, 95))
                    draw_detailed_split_char(draw, 540 + sx, 1100 + sy, 0.95 + 0.35 * min(1.0, p * 1.8), (255, 195, 75), (175, 105, 25), (215, 55, 35), (135, 28, 18), (255, 225, 85), t, mouth_open, blink, lion_mane=True)
                    if 0.0 <= dt_hit <= 0.20:
                        fa = int(200 * (1.0 - dt_hit / 0.20))
                        draw.rectangle([0, 0, W, H], fill=(255, 245, 200, fa))

                else:
                    draw_concentric_halo(draw, 540, 820, 270, t, (255, 205, 95))
                    draw_detailed_split_char(draw, 540, 960, 1.05, (255, 195, 75), (175, 105, 25), (215, 55, 35), (135, 28, 18), (255, 225, 85), t, 0.0, blink, lion_mane=True)
                    draw_detailed_split_char(draw, 540, 1440, 0.72, (92, 168, 238), (44, 88, 152), (255, 195, 65), (185, 125, 35), (255, 215, 95), t, mouth_open, blink, namaste=True)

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
