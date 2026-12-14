"""
Render 40.77s @MythologyRetold-x8r Style Short:
"Not Day, Not Night — How Lord Narasimha Defeated Hiranyakashipu"
- Stylized 2D geometric / faceted vector illustration with signature VERTICAL
  SPLIT-TONE light/shadow down the center of faces & bodies
- Layered moody palettes (starry indigo, sunset orange, teal, twilight purple)
- Expanding concentric halo rings, glowing particles, blinking, RMS lip-sync,
  folded namaste hands & 2-4s narrative cuts
- Clean full-frame video (NO burned-in captions; captions_hi.srt exported sidecar)
"""
import json
import math
import os
import random
import subprocess
import numpy as np
from PIL import Image, ImageDraw

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TIMING_PATH = os.path.join(BASE_DIR, "assets", "audio", "timing.json")
OUT_DIR = os.path.join(BASE_DIR, "renders", "final")
OUT_MP4 = os.path.join(OUT_DIR, "narasimha-mythology-retold-9x16.mp4")
LOG_PATH = os.path.join(OUT_DIR, "ffmpeg_render.log")

W, H = 1080, 1920
FPS = 30


def make_faceted_bg(top_rgb, bot_rgb, t: float, stars: list) -> Image.Image:
    col = np.zeros((H, 1, 3), dtype=np.uint8)
    ys = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
    for c in range(3):
        col[:, 0, c] = np.clip(top_rgb[c] + (bot_rgb[c] - top_rgb[c]) * ys[:, 0], 0, 255).astype(np.uint8)
    img = Image.fromarray(np.broadcast_to(col, (H, W, 3)).copy(), mode="RGB")
    draw = ImageDraw.Draw(img, "RGBA")

    # Subtle geometric faceted bands across sky
    for i, y_band in enumerate([360, 640, 920]):
        pts = [(0, y_band), (360, y_band - 55), (720, y_band + 35), (W, y_band - 40), (W, H), (0, H)]
        draw.polygon(pts, fill=(255, 255, 255, 10 + i * 4))

    # Twinkling stars / glowing particles
    for sx, sy, sr, ph in stars:
        py = (sy - 18.0 * t) % H
        alpha = int(120 + 110 * math.sin(t * 2.5 + ph))
        draw.ellipse([sx - sr, py - sr, sx + sr, py + sr], fill=(255, 238, 195, max(20, alpha)))
    return img


def draw_concentric_halo(draw: ImageDraw.ImageDraw, cx: float, cy: float, base_r: float, t: float, col=(255, 195, 75)):
    for k in range(4):
        rr = base_r + ((t * 55.0 + k * 90.0) % 360.0)
        alpha = max(0, int(115 * (1.0 - (rr - base_r) / 360.0)))
        draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(col[0], col[1], col[2], alpha), width=4)


def draw_palace_arch(draw: ImageDraw.ImageDraw, cx: float, t: float, cracked: bool = False):
    """Faceted stone palace archway & central pillar."""
    # Left & right faceted pillars
    for px in (120, 820):
        draw.rectangle([px, 260, px + 70, 1780], fill=(38, 28, 52, 220))
        draw.rectangle([px + 70, 260, px + 140, 1780], fill=(20, 14, 34, 230))
    # Central pillar (cracks & splits in Scene 4)
    if not cracked:
        draw.rectangle([cx - 55, 220, cx, 1750], fill=(92, 62, 54, 235))
        draw.rectangle([cx, 220, cx + 55, 1750], fill=(48, 30, 32, 240))


def draw_split_character(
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
):
    """
    @MythologyRetold-x8r signature faceted 2D geometric portrait with vertical split-tone
    light/shadow down x=cx, sharp angular eyes, Rudraksha mala, blinking & lip-sync.
    """
    # Shoulders & Torso (Left lit, Right shadow)
    draw.polygon([(cx - 195 * s, cy + 380 * s), (cx - 155 * s, cy + 40 * s), (cx, cy + 20 * s), (cx, cy + 380 * s)], fill=skin_l)
    draw.polygon([(cx, cy + 20 * s), (cx + 155 * s, cy + 40 * s), (cx + 195 * s, cy + 380 * s), (cx, cy + 380 * s)], fill=skin_r)

    # Diagonal sacred sash / cloth
    draw.polygon([(cx - 150 * s, cy + 45 * s), (cx - 65 * s, cy + 45 * s), (cx + 165 * s, cy + 380 * s), (cx + 75 * s, cy + 380 * s)], fill=cloth_l)
    draw.polygon([(cx, cy + 165 * s), (cx + 165 * s, cy + 380 * s), (cx + 75 * s, cy + 380 * s)], fill=cloth_r)

    # Neck (split-tone)
    draw.rectangle([cx - 38 * s, cy - 45 * s, cx, cy + 30 * s], fill=skin_l)
    draw.rectangle([cx, cy - 45 * s, cx + 38 * s, cy + 30 * s], fill=skin_r)

    # Rudraksha / Jewel Necklace
    for ang in np.linspace(0.35, math.pi - 0.35, 9):
        nx = cx + math.cos(ang) * 92 * s
        ny = cy + 32 * s + math.sin(ang) * 68 * s
        draw.ellipse([nx - 8 * s, ny - 8 * s, nx + 8 * s, ny + 8 * s], fill=(165, 62, 32) if nx < cx else (95, 32, 18))

    # Lion Mane Facets for Lord Narasimha
    if lion_mane:
        for i in range(14):
            a = -math.pi + (i / 13.0) * math.pi * 1.4 - 0.2 * math.pi
            mx = cx + math.cos(a) * 195 * s
            my = cy - 160 * s + math.sin(a) * 215 * s
            mcol = (255, 185, 45) if mx < cx else (175, 95, 18)
            draw.polygon([(cx, cy - 150 * s), (mx, my), (cx + math.cos(a + 0.25) * 155 * s, cy - 150 * s + math.sin(a + 0.25) * 165 * s)], fill=mcol)

    # Faceted Angular Head (Left lit, Right shadow!)
    hy = cy - 160 * s
    left_face = [(cx, hy - 115 * s), (cx - 95 * s, hy - 70 * s), (cx - 102 * s, hy + 28 * s), (cx - 58 * s, hy + 102 * s), (cx, hy + 128 * s)]
    right_face = [(cx, hy - 115 * s), (cx + 95 * s, hy - 70 * s), (cx + 102 * s, hy + 28 * s), (cx + 58 * s, hy + 102 * s), (cx, hy + 128 * s)]
    draw.polygon(left_face, fill=skin_l)
    draw.polygon(right_face, fill=skin_r)

    # Faceted Crown / Mukuta
    draw.polygon([(cx, hy - 255 * s), (cx - 74 * s, hy - 105 * s), (cx, hy - 95 * s)], fill=crown_col)
    draw.polygon([(cx, hy - 255 * s), (cx + 74 * s, hy - 105 * s), (cx, hy - 95 * s)], fill=(int(crown_col[0] * 0.65), int(crown_col[1] * 0.65), int(crown_col[2] * 0.65)))

    # Tilak on forehead
    draw.polygon([(cx - 8 * s, hy - 86 * s), (cx + 8 * s, hy - 86 * s), (cx, hy - 42 * s)], fill=(255, 225, 180))

    # Sharp Angular Eyes (blinking!)
    ey = hy - 14 * s
    for side in (-1, 1):
        ex = cx + side * 46 * s
        if blink:
            draw.line([(ex - 22 * s, ey), (ex + 22 * s, ey)], fill=(20, 12, 18), width=max(3, int(5 * s)))
        else:
            draw.polygon([(ex - 24 * s, ey + 2 * s), (ex, ey - 11 * s), (ex + 24 * s, ey + 2 * s), (ex, ey + 11 * s)], fill=(255, 248, 220))
            draw.ellipse([ex - 7 * s, ey - 7 * s, ex + 7 * s, ey + 7 * s], fill=(255, 185, 35) if lion_mane else (24, 16, 22))
        # Sharp eyebrows
        draw.line([(ex - 24 * s, ey - 22 * s - side * 5 * s), (ex + 24 * s, ey - 22 * s + side * 5 * s)], fill=(20, 12, 24), width=max(3, int(6 * s)))

    # Nose ridge & Lip-Sync Mouth
    draw.line([(cx, hy - 12 * s), (cx, hy + 34 * s)], fill=(20, 14, 24, 140), width=max(2, int(4 * s)))
    my = hy + 68 * s
    if mouth_open > 0.14:
        mh = (5 + 16 * mouth_open) * s
        draw.polygon([(cx - 22 * s, my), (cx, my - mh * 0.4), (cx + 22 * s, my), (cx, my + mh)], fill=(42, 12, 16))
    else:
        draw.line([(cx - 20 * s, my), (cx + 20 * s, my)], fill=(24, 12, 18), width=max(2, int(4 * s)))

    # Folded Namaste Hands or Raised Mace
    if namaste:
        ny = cy + 165 * s + 8 * math.sin(t * 2.5)
        draw.polygon([(cx - 26 * s, ny + 55 * s), (cx, ny - 35 * s), (cx, ny + 55 * s)], fill=skin_l)
        draw.polygon([(cx, ny - 35 * s), (cx + 26 * s, ny + 55 * s), (cx, ny + 55 * s)], fill=skin_r)
    elif raise_mace > 0:
        mx = cx + 175 * s
        my_m = cy + 120 * s - 160 * s * raise_mace
        draw.line([(cx + 125 * s, cy + 180 * s), (mx, my_m)], fill=skin_r, width=max(8, int(24 * s)))
        draw.line([(mx, my_m + 60 * s), (mx, my_m - 140 * s)], fill=crown_col, width=max(6, int(12 * s)))
        draw.ellipse([mx - 36 * s, my_m - 185 * s, mx + 36 * s, my_m - 115 * s], fill=crown_col)


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(TIMING_PATH, "r", encoding="utf-8") as f:
        timing = json.load(f)

    scenes = timing["scenes"]
    total_dur = timing["total_duration"]
    total_frames = int(round(total_dur * FPS))
    impact_t = timing["impact_t"]
    rms_arr = timing["lip_sync_rms"]

    rng = random.Random(108)
    stars = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1.5, 4.0), rng.uniform(0, 6.28)) for _ in range(55)]

    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
        "-i", "-",
        "-i", timing["master_wav"],
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        "-t", f"{total_dur:.3f}",
        OUT_MP4,
    ]

    print(f"Rendering {total_frames} frames ({total_dur:.2f}s @ {FPS}fps, clean full-frame) -> {OUT_MP4}")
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
                    1: ((12, 22, 68), (38, 62, 128)),    # Starry Indigo
                    2: ((145, 42, 24), (242, 135, 42)),  # Fiery Orange Palace
                    3: ((16, 78, 92), (38, 132, 145)),   # Teal Tension
                    4: ((195, 115, 22), (255, 215, 95)), # Golden Cosmic Explosion
                    5: ((48, 22, 82), (125, 58, 132)),   # Twilight Purple Finale
                }
                frame = make_faceted_bg(*bg_pals[sid], t, stars)
                draw = ImageDraw.Draw(frame, "RGBA")

                sx, sy = 0.0, 0.0
                dt_hit = t - impact_t
                if 0.0 <= dt_hit <= 0.70:
                    amp = 22.0 * math.exp(-dt_hit * 5.5)
                    sx = amp * math.sin(t * 70.0)
                    sy = amp * math.cos(t * 62.0)

                if sid == 1:
                    # Scene 1: Close-up split-tone portrait of Hiranyakashipu
                    draw_concentric_halo(draw, 540, 780, 220, t, (255, 145, 55))
                    sc_zoom = 1.32 + 0.10 * p
                    draw_split_character(draw, 540, 1020, sc_zoom, (175, 78, 68), (92, 34, 38), (225, 165, 45), (145, 95, 22), (255, 205, 65), t, mouth_open, blink)

                elif sid == 2:
                    # Scene 2: Palace Archway + Hiranyakashipu confronting Prahlada
                    draw_palace_arch(draw, 540, t, cracked=False)
                    draw_split_character(draw, 770, 1080, 0.92, (175, 78, 68), (92, 34, 38), (225, 165, 45), (145, 95, 22), (255, 205, 65), t, mouth_open, blink, raise_mace=min(1.0, p * 1.6))
                    draw_split_character(draw, 310, 1220, 0.72, (92, 168, 238), (44, 88, 152), (255, 195, 65), (185, 125, 35), (255, 215, 95), t, 0.0, blink, namaste=True)

                elif sid == 3:
                    # Scene 3: Close-up on Prahlada speaking calmly + namaste hands -> pillar strike
                    if p < 0.65:
                        draw_concentric_halo(draw, 540, 820, 200, t, (115, 225, 255))
                        draw_split_character(draw, 540, 1040, 1.25 + 0.08 * p, (92, 168, 238), (44, 88, 152), (255, 195, 65), (185, 125, 35), (255, 215, 95), t, mouth_open, blink, namaste=True)
                    else:
                        draw_palace_arch(draw, 540, t, cracked=False)
                        draw_split_character(draw, 740, 1080, 1.05, (175, 78, 68), (92, 34, 38), (225, 165, 45), (145, 95, 22), (255, 205, 65), t, 0.0, blink, raise_mace=1.0)

                elif sid == 4:
                    # Scene 4: Narasimha emerges from shattered pillar with concentric halo rings!
                    draw_palace_arch(draw, 540, t, cracked=True)
                    draw_concentric_halo(draw, 540 + sx, 840 + sy, 230, t, (255, 225, 95))
                    draw_split_character(draw, 540 + sx, 1030 + sy, 1.25 + 0.14 * p, (255, 195, 75), (175, 105, 25), (215, 55, 35), (135, 28, 18), (255, 225, 85), t, mouth_open, blink, lion_mane=True)
                    if 0.0 <= dt_hit <= 0.20:
                        fa = int(200 * (1.0 - dt_hit / 0.20))
                        draw.rectangle([0, 0, W, H], fill=(255, 245, 200, fa))

                else:
                    # Scene 5: Twilight Doorway Finale — Prahlada bowing under Narasimha's radiant halo
                    draw_concentric_halo(draw, 540, 720, 260, t, (255, 205, 95))
                    draw_split_character(draw, 540, 860, 1.05, (255, 195, 75), (175, 105, 25), (215, 55, 35), (135, 28, 18), (255, 225, 85), t, 0.0, blink, lion_mane=True)
                    draw_split_character(draw, 540, 1360, 0.72, (92, 168, 238), (44, 88, 152), (255, 195, 65), (185, 125, 35), (255, 215, 95), t, mouth_open, blink, namaste=True)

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
