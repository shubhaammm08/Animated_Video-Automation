"""
Render 34.12s Meaningful Story Reel: Samudra Manthan — How Mahadev Became Neelkanth
- 5 scene-matched scraped real-world/architectural parallax backgrounds
- Atmospheric effects synced to exact audio timestamps (churning wave, toxic Halahala,
  0.38s silence-drop zoom, cosmic impact, glowing blue Neelkanth throat & sunrise rays)
- Word-by-word Gold/White pop highlight ASS captions (NO dark rectangle bar)
"""
import json
import math
import os
import random
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(BASE_DIR, "..", ".."))
TIMING_PATH = os.path.join(BASE_DIR, "assets", "audio", "timing.json")
REFS_DIR = os.path.join(BASE_DIR, "assets", "refs")
FONTS_DIR = os.path.join(REPO_ROOT, "skills", "puppet-skill", "engine", "fonts")
ASS_PATH = os.path.join(BASE_DIR, "assets", "audio", "subtitles.ass")
OUT_DIR = os.path.join(BASE_DIR, "renders", "final")
OUT_MP4 = os.path.join(OUT_DIR, "neelkanth-story-9x16.mp4")
LOG_PATH = os.path.join(OUT_DIR, "ffmpeg_render.log")

W, H = 1080, 1920
FPS = 30
XFADE = 0.60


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
Title: Samudra Manthan - Neelkanth (Word-Pop Captions)
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: HookTop,Cinzel,54,&H0038D4FF,&H000000FF,&H00080610,&H00000000,-1,0,0,0,100,100,3,0,1,5,3,8,60,60,115,1
Style: PopCap,Poppins,50,&H00FFFFFF,&H00FFFFFF,&H00080610,&H00000000,-1,0,0,0,100,100,1,0,1,6,3,2,70,70,210,1
Style: FinaleHi,Tiro Devanagari Hindi,86,&H0038D4FF,&H000000FF,&H00080610,&H00000000,0,0,0,0,100,100,0,0,1,6,3,5,60,60,0,1
Style: FinaleEn,Cinzel,44,&H00FFFFFF,&H000000FF,&H00080610,&H00000000,-1,0,0,0,100,100,4,0,1,4,2,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = [
        f"Dialogue: 2,{ass_time(0.00)},{ass_time(2.40)},HookTop,,0,0,0,,{{\\fad(60,250)}}THE SECRET OF NEELKANTH",
    ]
    for sc in timing["scenes"]:
        words = sc["en_words"]
        chunks = [words[i : i + 4] for i in range(0, len(words), 4)]
        for ch in chunks:
            c_end = ch[-1]["end"] + 0.14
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
                events.append(
                    f"Dialogue: 1,{ass_time(w_start)},{ass_time(w_end)},PopCap,,0,0,0,,{' '.join(parts)}"
                )

    total = timing["total_duration"]
    fin_start = max(total - 2.3, 31.2)
    events.append(
        f"Dialogue: 3,{ass_time(fin_start)},{ass_time(total)},FinaleHi,,0,0,0,,{{\\pos(540,420)\\fad(250,200)}}॥ हर हर महादेव ॥"
    )
    events.append(
        f"Dialogue: 3,{ass_time(fin_start)},{ass_time(total)},FinaleEn,,0,0,0,,{{\\pos(540,515)\\fad(250,200)}}HAR HAR MAHADEV"
    )

    with open(ASS_PATH, "w", encoding="utf-8") as f:
        f.write(header + "\n".join(events) + "\n")


def load_graded_bg(path: str, mult_rgb, add_rgb=(0, 0, 0)) -> Image.Image:
    im = Image.open(path).convert("RGB")
    # Center-crop to 9:16 with overscan (1242x2208) for smooth Ken Burns parallax
    w, h = im.size
    target_w = min(w, int(h * 9 / 16))
    target_h = int(target_w * 16 / 9)
    x0 = (w - target_w) // 2
    y0 = (h - target_h) // 2
    cropped = im.crop((x0, y0, x0 + target_w, y0 + target_h)).resize((1242, 2208), Image.Resampling.LANCZOS)
    arr = np.asarray(cropped, dtype=np.float32)
    for c in range(3):
        arr[:, :, c] = np.clip(arr[:, :, c] * mult_rgb[c] + add_rgb[c], 0, 255)
    return Image.fromarray(arr.astype(np.uint8))


def render_bg_motion(bg: Image.Image, scene_id: int, p: float, t_abs: float, shake_xy=(0.0, 0.0)) -> Image.Image:
    ep = ease_in_out(p)
    if scene_id in (1, 3):
        z = 1.00 + 0.10 * ep
        cx, cy = 0.50 + 0.03 * (ep - 0.5), 0.50 - 0.04 * ep
    elif scene_id == 2:
        z = 1.08 - 0.06 * ep
        cx, cy = 0.50, 0.52 - 0.05 * ep
    elif scene_id == 4:
        z = 1.00 + 0.12 * ep
        cx, cy = 0.50, 0.54 - 0.08 * ep
    else:
        z = 1.09 - 0.09 * ep
        cx, cy = 0.50, 0.46 + 0.04 * ep

    iw, ih = bg.size
    cw, ch = iw / z, ih / z
    x0 = max(0.0, min(iw - cw, cx * iw - cw * 0.5 + shake_xy[0]))
    y0 = max(0.0, min(ih - ch, cy * ih - ch * 0.5 + shake_xy[1]))
    return bg.transform((W, H), Image.Transform.EXTENT, (x0, y0, x0 + cw, y0 + ch), resample=Image.Resampling.BILINEAR)


def draw_mahadev_silhouette(draw: ImageDraw.ImageDraw, cx: float, cy: float, s: float, t: float, blue_throat: float):
    """Smooth dramatic silhouette of Mahadev with glowing Trishul, crescent moon & blue Neelkanth throat."""
    sil = (14, 18, 32, 240)
    # Rotating sacred Prabhamandala ring
    ring_r = 340 * s
    draw.ellipse([cx - ring_r, cy - 40 * s - ring_r, cx + ring_r, cy - 40 * s + ring_r], outline=(255, 195, 65, 165), width=7)
    for i in range(20):
        ang = t * 0.65 + i * (math.tau / 20)
        r0 = ring_r * 0.98
        r1 = ring_r * (1.14 + 0.06 * math.sin(t * 6.0 + i))
        draw.polygon([
            (cx + math.cos(ang - 0.06) * r0, cy - 40 * s + math.sin(ang - 0.06) * r0),
            (cx + math.cos(ang) * r1, cy - 40 * s + math.sin(ang) * r1),
            (cx + math.cos(ang + 0.06) * r0, cy - 40 * s + math.sin(ang + 0.06) * r0),
        ], fill=(255, 180, 50, 175))

    # Flowing Jata strands
    for st in range(-3, 4):
        pts = []
        for k in range(7):
            f = k / 6.0
            pts.append((cx + st * 18 * s + st * 28 * s * f + 18 * s * math.sin(t * 4.5 - f * 3.0 + st), cy - 165 * s + 210 * s * f))
        draw.line(pts, fill=sil, width=max(4, int(13 * s)), joint="curve")

    # Broad meditative shoulders & torso silhouette
    draw.polygon([
        (cx - 105 * s, cy - 60 * s),
        (cx + 105 * s, cy - 60 * s),
        (cx + 68 * s, cy + 160 * s),
        (cx - 68 * s, cy + 160 * s),
    ], fill=sil)
    # Crossed lotus legs
    draw.ellipse([cx - 175 * s, cy + 125 * s, cx + 175 * s, cy + 255 * s], fill=sil)

    # Head + Jata bun + glowing Crescent Moon
    draw.ellipse([cx - 48 * s, cy - 220 * s, cx + 48 * s, cy - 115 * s], fill=sil)
    draw.ellipse([cx - 30 * s, cy - 265 * s, cx + 30 * s, cy - 205 * s], fill=sil)
    draw.arc([cx + 14 * s, cy - 255 * s, cx + 56 * s, cy - 213 * s], 250, 95, fill=(255, 248, 210, 245), width=max(4, int(8 * s)))

    # Glowing Third Eye
    draw.ellipse([cx - 6 * s, cy - 190 * s, cx + 6 * s, cy - 174 * s], fill=(255, 220, 90, 245))

    # NEELKANTH Glowing Blue Throat!
    if blue_throat > 0.05:
        for rr, a in [(46 * s, int(90 * blue_throat)), (28 * s, int(175 * blue_throat)), (14 * s, int(245 * blue_throat))]:
            draw.ellipse([cx - rr, cy - 95 * s - rr * 0.7, cx + rr, cy - 95 * s + rr * 0.7], fill=(45, 175, 255, a))

    # Golden Trishul held vertically on the right
    tx = cx + 145 * s
    draw.line([(tx, cy + 230 * s), (tx, cy - 330 * s)], fill=(255, 210, 75, 235), width=max(5, int(9 * s)))
    draw.arc([tx - 44 * s, cy - 295 * s, tx + 44 * s, cy - 210 * s], 10, 170, fill=(255, 210, 75, 235), width=max(4, int(9 * s)))
    draw.polygon([(tx - 10 * s, cy - 310 * s), (tx + 10 * s, cy - 310 * s), (tx, cy - 375 * s)], fill=(255, 235, 130, 245))


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(TIMING_PATH, "r", encoding="utf-8") as f:
        timing = json.load(f)

    write_word_pop_ass(timing)

    bgs = {
        1: load_graded_bg(os.path.join(REFS_DIR, "s1_ocean", "ref_02.jpg"), (0.55, 0.72, 0.95), (0, 8, 28)),
        2: load_graded_bg(os.path.join(REFS_DIR, "s2_poison", "ref_01.jpg"), (0.65, 0.85, 0.55), (8, 22, 12)),
        3: load_graded_bg(os.path.join(REFS_DIR, "s3_kailash", "ref_01.jpg"), (0.62, 0.68, 0.92), (10, 14, 34)),
        4: load_graded_bg(os.path.join(REFS_DIR, "s4_temple", "ref_02.jpg"), (0.48, 0.56, 0.88), (12, 16, 38)),
        5: load_graded_bg(os.path.join(REFS_DIR, "s5_sunrise", "ref_01.jpg"), (1.05, 0.88, 0.65), (18, 8, 0)),
    }

    scenes = timing["scenes"]
    total_dur = timing["total_duration"]
    total_frames = int(round(total_dur * FPS))
    impact_t = timing["impact_t"]

    rng = random.Random(108)
    particles = [
        {"x": rng.uniform(0, W), "y": rng.uniform(0, H), "vy": rng.uniform(45, 125), "r": rng.uniform(2, 5), "ph": rng.uniform(0, 6.28)}
        for _ in range(42)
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

                cur_idx = 0
                for idx, sc in enumerate(scenes):
                    if t >= sc["scene_start"]:
                        cur_idx = idx
                sc = scenes[cur_idx]
                sid = sc["id"]
                p = (t - sc["scene_start"]) / max(0.01, sc["scene_dur"])

                sx, sy = 0.0, 0.0
                dt_hit = t - impact_t
                if 0.0 <= dt_hit <= 0.65:
                    amp = 22.0 * math.exp(-dt_hit * 5.8)
                    sx = amp * math.sin(t * 72.0)
                    sy = amp * math.cos(t * 64.0)

                frame = render_bg_motion(bgs[sid], sid, p, t, (sx, sy))
                if cur_idx + 1 < len(scenes):
                    nxt = scenes[cur_idx + 1]
                    rem = sc["scene_end"] - t
                    if rem < XFADE:
                        alpha = ease_in_out(1.0 - rem / XFADE)
                        p_nxt = max(0.0, (t - nxt["scene_start"]) / max(0.01, nxt["scene_dur"]))
                        nxt_frame = render_bg_motion(bgs[nxt["id"]], nxt["id"], p_nxt, t, (sx, sy))
                        frame = Image.blend(frame, nxt_frame, alpha)

                draw = ImageDraw.Draw(frame, "RGBA")

                # Scene-synced atmospheric & hero overlays
                if sid == 2:
                    # Swirling toxic emerald Halahala mist
                    for k in range(6):
                        mx = 540 + 220 * math.sin(t * 1.6 + k)
                        my = 900 - 380 * p + 90 * math.cos(t * 2.1 + k)
                        draw.ellipse([mx - 140, my - 140, mx + 140, my + 140], fill=(45, 225, 115, 36))
                elif sid in (3, 4, 5):
                    # Mahadev silhouette with glowing blue Neelkanth throat in Scenes 4 & 5
                    blue_glow = 0.25 if sid == 3 else (min(1.0, p * 1.6) if sid == 4 else 1.0)
                    draw_mahadev_silhouette(draw, 540 + sx * 0.5, 980 + 14 * math.sin(t * 2.0) + sy * 0.5, 1.15, t, blue_glow)

                if sid == 5:
                    # Volumetric golden sunrise rays
                    for ri in range(4):
                        rx = 220 + ri * 210 + 30 * math.sin(t * 0.7 + ri)
                        draw.polygon([(rx - 40, 0), (rx + 40, 0), (rx + 220, H), (rx - 150, H)], fill=(255, 210, 110, 26))

                if 0.0 <= dt_hit <= 0.16:
                    fa = int(165 * (1.0 - dt_hit / 0.16))
                    draw.rectangle([0, 0, W, H], fill=(180, 235, 255, fa))

                # Embers / sacred ash particles
                for pt in particles:
                    py = (pt["y"] - pt["vy"] * t) % H
                    px = (pt["x"] + 20 * math.sin(t * 2.0 + pt["ph"])) % W
                    r = pt["r"]
                    p_col = (75, 245, 145, 185) if sid == 2 else ((95, 200, 255, 195) if sid == 4 else (255, 215, 105, 195))
                    draw.ellipse([px - r, py - r, px + r, py + r], fill=p_col)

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
