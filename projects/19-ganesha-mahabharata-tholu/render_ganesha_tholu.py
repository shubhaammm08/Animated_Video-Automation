"""
Render 30.92s Traditional Andhra Pradesh Tholu Bommalata Leather Shadow Puppetry:
"Lord Ganesha Writing the Mahabharata (Breaking His Tusk)"
- Warm oil-lamp backlit parchment screen (#FFCE62) with flickering glow
- Authentic pigments: Crimson (#B91C1C), Turmeric (#EAB308), Leaf Green (#15803D),
  Terracotta-Ochre (#D69852), Deep Leather Outline (#180E0A), Brass-Pin Rivets (#F5B22A)
- Punched pinhole perforations across crowns, dhotis, canopies & temple arch
- Articulated Sage Ved Vyasa & Lord Ganesha puppets (swaying trunk, writing arm,
  snapping stylus -> breaking tusk -> writing with broken tusk on Taalpatra scroll!)
- Word-by-Word Gold/White Pop English captions (NO dark bar)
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
FPS = 30

OUTLINE = (24, 14, 10)
CRIMSON = (185, 28, 28)
TURMERIC = (234, 179, 8)
LEAF_GREEN = (21, 128, 61)
OCHRE = (214, 152, 82)
BRASS = (245, 178, 42)
LAMP_GLOW = (255, 206, 98)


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


def make_backlit_screen() -> Image.Image:
    """Warm oil-lamp backlit parchment leather screen (#FFCE62 center -> deep amber edges)."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = (xx - W * 0.5) / (W * 0.65)
    dy = (yy - H * 0.48) / (H * 0.55)
    dist = np.sqrt(dx * dx + dy * dy)
    glow = np.clip(1.0 - dist * 0.65, 0.25, 1.0)
    rng = np.random.default_rng(108)
    grain = rng.normal(0.0, 4.5, (H, W)).astype(np.float32)

    arr = np.zeros((H, W, 3), dtype=np.float32)
    arr[:, :, 0] = np.clip(255 * glow + grain, 0, 255)
    arr[:, :, 1] = np.clip(198 * glow + 14 + grain, 0, 255)
    arr[:, :, 2] = np.clip(92 * glow + 6 + grain, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), mode="RGB")


def punch_dots(draw: ImageDraw.ImageDraw, pts, r: int = 3):
    """Draw backlit pinhole perforations (#FFCE62) along leather borders."""
    for x, y in pts:
        draw.ellipse([x - r, y - r, x + r, y + r], fill=LAMP_GLOW, outline=OUTLINE, width=1)


def draw_rivet(draw: ImageDraw.ImageDraw, x: float, y: float, r: float = 6):
    draw.ellipse([x - r, y - r, x + r, y + r], fill=BRASS, outline=OUTLINE, width=2)


def draw_perforated_canopy(draw: ImageDraw.ImageDraw, t: float):
    """Swaying Tholu Bommalata leaf-green perforated tree canopies & temple arch."""
    sway = 8 * math.sin(t * 1.4)
    # Top arch frame (crimson + turmeric)
    draw.polygon([(0, 0), (W, 0), (W, 130), (880, 185), (540, 120), (200, 185), (0, 130)], fill=CRIMSON, outline=OUTLINE, width=6)
    punch_dots(draw, [(x, 105) for x in range(40, W - 20, 34)], r=4)
    # Leaf-green perforated canopy clusters left & right
    for cx, cy, rad in [(90 + sway, 240, 115), (210 + sway, 195, 95), (990 - sway, 240, 115), (870 - sway, 195, 95)]:
        draw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=LEAF_GREEN, outline=OUTLINE, width=5)
        dots = [(cx + math.cos(a) * (rad * 0.65), cy + math.sin(a) * (rad * 0.65)) for a in np.linspace(0, math.tau, 10, endpoint=False)]
        punch_dots(draw, dots, r=4)


def draw_vyasa_puppet(draw: ImageDraw.ImageDraw, cx: float, cy: float, t: float, gesture: float):
    """Articulated Sage Ved Vyasa leather puppet dictating on the left."""
    # Seated crimson/ochre dhoti & torso
    draw.polygon([(cx - 85, cy + 40), (cx + 85, cy + 40), (cx + 110, cy + 165), (cx - 110, cy + 165)], fill=CRIMSON, outline=OUTLINE, width=5)
    punch_dots(draw, [(x, cy + 145) for x in range(int(cx - 90), int(cx + 95), 24)], r=3)
    draw.polygon([(cx - 58, cy - 85), (cx + 58, cy - 85), (cx + 75, cy + 45), (cx - 75, cy + 45)], fill=OCHRE, outline=OUTLINE, width=5)
    # Saffron shawl
    draw.polygon([(cx - 60, cy - 85), (cx + 20, cy - 85), (cx + 68, cy + 45), (cx - 42, cy + 45)], fill=TURMERIC, outline=OUTLINE, width=4)

    # Articulated dictating right arm + brass-pin rivets
    sh = (cx + 52, cy - 68)
    ang = -0.35 + 0.25 * math.sin(t * 4.0) * gesture
    elb = (sh[0] + math.cos(ang) * 75, sh[1] + math.sin(ang) * 75)
    hand = (elb[0] + math.cos(ang - 0.5) * 72, elb[1] + math.sin(ang - 0.5) * 72)
    draw.line([sh, elb, hand], fill=OCHRE, width=24, joint="curve")
    draw.line([sh, elb, hand], fill=OUTLINE, width=4, joint="curve")
    draw_rivet(draw, *sh)
    draw_rivet(draw, *elb)
    draw_rivet(draw, *hand)

    # Head, topknot, white beard
    hy = cy - 145
    draw.ellipse([cx - 48, hy - 48, cx + 48, hy + 48], fill=OCHRE, outline=OUTLINE, width=5)
    draw.ellipse([cx - 24, hy - 78, cx + 18, hy - 42], fill=OUTLINE)  # Jata topknot
    draw.polygon([(cx - 34, hy + 15), (cx + 42, hy + 15), (cx + 18, hy + 95), (cx - 18, hy + 95)], fill=(248, 244, 234), outline=OUTLINE, width=4)
    draw.ellipse([cx + 12, hy - 14, cx + 26, hy], fill=OUTLINE)  # Profile eye


def draw_ganesha_puppet(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    t: float,
    sid: int,
    p: float,
    tusk_broken: bool,
):
    """Articulated Lord Ganesha leather puppet with golden crown, brass rivets, swaying trunk & writing arm."""
    # Back halo mandala (perforated turmeric gold)
    hr = 215
    draw.ellipse([cx - hr, cy - 70 - hr, cx + hr, cy - 70 + hr], outline=TURMERIC, width=8)
    punch_dots(draw, [(cx + math.cos(a) * (hr - 18), cy - 70 + math.sin(a) * (hr - 18)) for a in np.linspace(0, math.tau, 24, endpoint=False)], r=4)

    # Seated Crimson & Turmeric Dhoti
    draw.polygon([(cx - 115, cy + 45), (cx + 115, cy + 45), (cx + 145, cy + 175), (cx - 145, cy + 175)], fill=CRIMSON, outline=OUTLINE, width=6)
    punch_dots(draw, [(x, cy + 155) for x in range(int(cx - 120), int(cx + 125), 26)], r=4)

    # Terracotta-ochre Torso + Turmeric Sacred Sash
    draw.polygon([(cx - 82, cy - 85), (cx + 82, cy - 85), (cx + 102, cy + 50), (cx - 102, cy + 50)], fill=OCHRE, outline=OUTLINE, width=6)
    draw.line([(cx - 72, cy - 75), (cx + 86, cy + 42)], fill=TURMERIC, width=22)
    draw.line([(cx - 72, cy - 75), (cx + 86, cy + 42)], fill=OUTLINE, width=4)

    # Left Arm (holding Modaka / blessing)
    l_sh = (cx - 78, cy - 68)
    l_elb = (l_sh[0] - 65, l_sh[1] + 55)
    l_hand = (l_elb[0] - 35, l_elb[1] - 42 + 12 * math.sin(t * 2.5))
    draw.line([l_sh, l_elb, l_hand], fill=OCHRE, width=28, joint="curve")
    draw.line([l_sh, l_elb, l_hand], fill=OUTLINE, width=4, joint="curve")
    draw_rivet(draw, *l_sh)
    draw_rivet(draw, *l_elb)
    draw_rivet(draw, *l_hand)

    # Right Writing Arm (moves across the Taalpatra scroll, snaps back when stylus breaks, then writes with tusk!)
    r_sh = (cx + 78, cy - 68)
    write_x = 45 * math.sin(t * 7.0)
    if sid == 3 and p < 0.35:
        # Raising hand to cheek/tusk!
        r_elb = (r_sh[0] + 65, r_sh[1] - 10)
        r_hand = (cx + 35, cy - 110)
    else:
        r_elb = (r_sh[0] + 55, r_sh[1] + 55)
        r_hand = (cx - 40 + write_x, cy + 95 + 8 * math.cos(t * 9.0))
    draw.line([r_sh, r_elb, r_hand], fill=OCHRE, width=28, joint="curve")
    draw.line([r_sh, l_elb[0] * 0 + r_elb[0], r_elb[1]] if False else [r_sh, r_elb, r_hand], fill=OUTLINE, width=4, joint="curve")
    draw_rivet(draw, *r_sh)
    draw_rivet(draw, *r_elb)
    draw_rivet(draw, *r_hand)

    # Stylus or Broken Tusk Pen in right hand
    pen_col = (255, 248, 228) if tusk_broken else (180, 120, 50)
    draw.line([r_hand, (r_hand[0] - 28, r_hand[1] + 38)], fill=pen_col, width=8)
    draw.line([r_hand, (r_hand[0] - 28, r_hand[1] + 38)], fill=OUTLINE, width=2)

    # Elephant Head, Ears, Golden Crown & Perforations
    hy = cy - 155
    for side in (-1, 1):
        draw.ellipse([cx + side * 68 - 44, hy - 48, cx + side * 68 + 44, hy + 52], fill=OCHRE, outline=OUTLINE, width=5)
    draw.ellipse([cx - 64, hy - 62, cx + 64, hy + 58], fill=OCHRE, outline=OUTLINE, width=6)

    # Golden Kirita Mukuta Crown with punched perforations
    crown = [(cx - 52, hy - 52), (cx - 32, hy - 145), (cx, hy - 175), (cx + 32, hy - 145), (cx + 52, hy - 52)]
    draw.polygon(crown, fill=TURMERIC, outline=OUTLINE, width=5)
    punch_dots(draw, [(cx - 24, hy - 80), (cx, hy - 105), (cx + 24, hy - 80), (cx, hy - 65)], r=4)

    # Eyes & Tilak
    for side in (-1, 1):
        draw.ellipse([cx + side * 26 - 8, hy - 18, cx + side * 26 + 8, hy - 2], fill=OUTLINE)
    draw.line([(cx, hy - 44), (cx, hy - 24)], fill=CRIMSON, width=6)

    # Left Tusk (always intact) & Right Tusk (intact -> breaks in Scene 3!)
    draw.arc([cx - 56, hy + 18, cx - 16, hy + 68], 70, 220, fill=(255, 248, 232), width=10)
    if not tusk_broken:
        draw.arc([cx + 16, hy + 18, cx + 56, hy + 68], 320, 110, fill=(255, 248, 232), width=10)
    else:
        draw.line([(cx + 24, hy + 26), (cx + 34, hy + 40)], fill=(255, 248, 232), width=8)  # Short broken stump!

    # Swaying Elephant Trunk
    sway_tr = 18 * math.sin(t * 2.8)
    trunk_pts = [(cx, hy + 12), (cx - 12 + sway_tr * 0.4, hy + 55), (cx - 28 + sway_tr, hy + 95), (cx - 10 + sway_tr, hy + 115)]
    draw.line(trunk_pts, fill=OCHRE, width=28, joint="curve")
    draw.line(trunk_pts, fill=OUTLINE, width=4, joint="curve")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(TIMING_PATH, "r", encoding="utf-8") as f:
        timing = json.load(f)

    write_word_pop_ass(timing)
    screen_base = make_backlit_screen()
    scenes = timing["scenes"]
    total_dur = timing["total_duration"]
    total_frames = int(round(total_dur * FPS))
    snap_t = timing["snap_t"]

    rng = random.Random(108)
    sparks = [{"x": rng.uniform(0, W), "y": rng.uniform(250, 1550), "vy": rng.uniform(25, 70), "r": rng.uniform(2, 4)} for _ in range(28)]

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

                # Warm oil-lamp flicker
                flicker = 0.96 + 0.04 * math.sin(t * 11.0) + 0.02 * math.cos(t * 19.0)
                arr = np.clip(np.asarray(screen_base, dtype=np.float32) * flicker, 0, 255).astype(np.uint8)
                frame = Image.fromarray(arr, mode="RGB")
                draw = ImageDraw.Draw(frame, "RGBA")

                draw_perforated_canopy(draw, t)

                # Ground shadow stage + Palm-leaf Taalpatra scroll in front of Ganesha
                draw.rectangle([0, 1410, W, 1540], fill=(128, 72, 32), outline=OUTLINE, width=5)
                draw.rounded_rectangle([490, 1295, 860, 1405], radius=16, fill=(245, 224, 165), outline=OUTLINE, width=5)

                tusk_broken = (t >= snap_t + 0.15)
                draw_vyasa_puppet(draw, 225, 1235, t, 1.0 if sid in (1, 2) else 0.4)
                draw_ganesha_puppet(draw, 705, 1225, t, sid, p, tusk_broken)

                # Flash on tusk break!
                dt_snap = t - snap_t
                if 0.0 <= dt_snap <= 0.18:
                    fa = int(170 * (1.0 - dt_snap / 0.18))
                    draw.rectangle([0, 0, W, H], fill=(255, 242, 185, fa))

                # Oil-lamp floating sparks
                for sp in sparks:
                    sy = (sp["y"] - sp["vy"] * t) % 1450 + 140
                    sx = (sp["x"] + 16 * math.sin(t * 2.0 + sp["y"])) % W
                    r = sp["r"]
                    draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 235, 145, 175))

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
