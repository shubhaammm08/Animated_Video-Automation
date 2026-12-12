"""
Render 29.90s Unified Parchment-Ink 2D Animation: Samudra Manthan (Full Cast)
- 100% unified hand-inked style across ALL backgrounds (sky, clouds, waves, Mount Mandara,
  Himalayas) and ALL characters (Devas, Asuras, Vasuki, Kurma, Lord Shiva Neelkanth)
- True 30fps tug-of-war motion, panic flee, poison absorption, & Neelkanth ignition
- Word-by-word Gold/White pop highlight ASS captions (NO dark rectangle bar)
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
OUT_MP4 = os.path.join(OUT_DIR, "samudra-manthan-unified-9x16.mp4")
LOG_PATH = os.path.join(OUT_DIR, "ffmpeg_render.log")

W, H = 1080, 1920
FPS = 30
INK = (26, 18, 14)


def ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60.0
    return f"{h}:{m:02d}:{s:05.2f}"


def write_word_pop_ass(timing: dict) -> None:
    header = """[Script Info]
Title: Samudra Manthan Unified 2D - Word-Pop Captions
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
        f"Dialogue: 2,{ass_time(0.00)},{ass_time(2.40)},HookTop,,0,0,0,,{{\\fad(60,250)}}SAMUDRA MANTHAN",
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
    fin_start = max(total - 2.2, 27.2)
    events.append(
        f"Dialogue: 3,{ass_time(fin_start)},{ass_time(total)},FinaleHi,,0,0,0,,{{\\pos(540,420)\\fad(250,200)}}॥ हर हर महादेव ॥"
    )
    events.append(
        f"Dialogue: 3,{ass_time(fin_start)},{ass_time(total)},FinaleEn,,0,0,0,,{{\\pos(540,515)\\fad(250,200)}}HAR HAR MAHADEV"
    )

    with open(ASS_PATH, "w", encoding="utf-8") as f:
        f.write(header + "\n".join(events) + "\n")


def make_parchment_sky(top_rgb, bot_rgb, grain_map) -> Image.Image:
    col = np.zeros((H, 1, 3), dtype=np.float32)
    ys = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
    for c in range(3):
        col[:, 0, c] = top_rgb[c] + (bot_rgb[c] - top_rgb[c]) * ys[:, 0]
    arr = np.broadcast_to(col, (H, W, 3)).copy() + grain_map
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")


def draw_inked_cloud(draw: ImageDraw.ImageDraw, cx: float, cy: float, s: float, col=(248, 240, 224)):
    puffs = [(-50, 8, 32), (-16, -12, 42), (24, -6, 38), (56, 10, 28)]
    for dx, dy, r in puffs:
        rr = r * s
        draw.ellipse([cx + dx * s - rr, cy + dy * s - rr, cx + dx * s + rr, cy + dy * s + rr], fill=col, outline=INK, width=4)


def draw_inked_waves(draw: ImageDraw.ImageDraw, y_base: float, t: float, col_top=(62, 138, 165), col_bot=(32, 82, 112)):
    for layer, (dy, amp, spd, col) in enumerate([(0, 24, 3.2, col_top), (75, 20, -2.6, col_bot)]):
        pts = [(0, H)]
        for x in range(0, W + 40, 40):
            wy = y_base + dy + amp * math.sin(x * 0.014 + t * spd + layer)
            pts.append((x, wy))
        pts.append((W, H))
        draw.polygon(pts, fill=col, outline=INK, width=5)


def draw_kurma_and_mandara(draw: ImageDraw.ImageDraw, cx: float, y_water: float, twist: float):
    """Hand-inked Giant Tortoise Kurma supporting twisting Mount Mandara."""
    # Kurma Tortoise shell floating in water
    draw.chord([cx - 165, y_water - 65, cx + 165, y_water + 85], 180, 360, fill=(112, 138, 86), outline=INK, width=6)
    # Kurma head peeking left
    draw.ellipse([cx - 215, y_water - 25, cx - 145, y_water + 25], fill=(138, 164, 104), outline=INK, width=5)
    draw.ellipse([cx - 195, y_water - 12, cx - 183, y_water], fill=INK)

    # Mount Mandara (rocky ochre peak twisting left-right)
    lean = 18 * twist
    m_pts = [
        (cx - 115, y_water - 35),
        (cx - 75 + lean * 0.4, y_water - 290),
        (cx + lean, y_water - 465),
        (cx + 75 + lean * 0.4, y_water - 280),
        (cx + 115, y_water - 35),
    ]
    draw.polygon(m_pts, fill=(182, 134, 84), outline=INK, width=6)
    # Rock ink hatching
    draw.line([(cx - 40, y_water - 180), (cx + 10 + lean * 0.6, y_water - 370)], fill=INK, width=4)
    draw.line([(cx + 35, y_water - 120), (cx - 15 + lean * 0.3, y_water - 260)], fill=INK, width=4)


def draw_vasuki_rope(draw: ImageDraw.ImageDraw, cx: float, y_mid: float, pull_x: float):
    """Hand-inked Giant Serpent Vasuki coiled around Mount Mandara, held by Asuras (L) & Devas (R)."""
    # Rope stretching from Asuras (left) -> around mountain -> to Devas (right)
    rope_col = (88, 146, 98)
    pts_l = [(110 + pull_x, y_mid + 35), (270 + pull_x * 0.6, y_mid + 18), (cx - 88, y_mid)]
    pts_r = [(cx + 88, y_mid), (790 + pull_x * 0.6, y_mid + 18), (960 + pull_x, y_mid + 35)]
    draw.line(pts_l, fill=rope_col, width=24, joint="curve")
    draw.line(pts_l, fill=INK, width=4, joint="curve")
    draw.line(pts_r, fill=rope_col, width=24, joint="curve")
    draw.line(pts_r, fill=INK, width=4, joint="curve")
    # Coil around Mount Mandara
    draw.arc([cx - 102, y_mid - 26, cx + 102, y_mid + 26], 0, 180, fill=rope_col, width=24)
    draw.arc([cx - 102, y_mid - 26, cx + 102, y_mid + 26], 0, 180, fill=INK, width=5)
    # Vasuki hooded serpent head near Asuras on left
    hx, hy = 115 + pull_x, y_mid + 15
    draw.ellipse([hx - 38, hy - 34, hx + 24, hy + 26], fill=rope_col, outline=INK, width=5)
    draw.ellipse([hx - 24, hy - 14, hx - 12, hy - 2], fill=(255, 220, 80), outline=INK, width=2)


def draw_stick_warrior(draw: ImageDraw.ImageDraw, cx: float, cy: float, is_asura: bool, lean: float, panic_run: float, t: float):
    """Unified parchment-ink stick character for Asuras (left) and Devas (right)."""
    s = 1.05
    head_col = (214, 178, 172) if is_asura else (252, 240, 215)
    dhoti_col = (135, 58, 48) if is_asura else (245, 165, 38)

    if panic_run > 0:
        dir_x = -1 if is_asura else 1
        cx += dir_x * panic_run * 420
        lean = dir_x * 0.35

    hx = cx + lean * 45
    hy = cy - 95 * s
    hip_x, hip_y = cx, cy + 15 * s
    sh_x, sh_y = cx + lean * 28, cy - 55 * s

    # Legs (braced tug-of-war or running panic)
    if panic_run > 0:
        cyc = math.sin(t * 16.0)
        draw.line([(hip_x, hip_y), (hip_x - 35 * cyc, hip_y + 75)], fill=INK, width=7)
        draw.line([(hip_x, hip_y), (hip_x + 35 * cyc, hip_y + 75)], fill=INK, width=7)
    else:
        draw.line([(hip_x, hip_y), (hip_x - 32, hip_y + 75)], fill=INK, width=7)
        draw.line([(hip_x, hip_y), (hip_x + 32, hip_y + 75)], fill=INK, width=7)

    # Torso & dhoti
    draw.line([(sh_x, sh_y), (hip_x, hip_y)], fill=INK, width=8)
    draw.polygon([(hip_x - 22, hip_y - 6), (hip_x + 22, hip_y - 6), (hip_x + 28, hip_y + 30), (hip_x - 28, hip_y + 30)], fill=dhoti_col, outline=INK, width=4)

    # Arms (pulling rope or waving in panic)
    if panic_run > 0:
        draw.line([(sh_x, sh_y), (sh_x - 38, sh_y - 48)], fill=INK, width=7)
        draw.line([(sh_x, sh_y), (sh_x + 38, sh_y - 48)], fill=INK, width=7)
    else:
        reach = 52 if is_asura else -52
        draw.line([(sh_x, sh_y), (sh_x + reach, sh_y + 20)], fill=INK, width=7)

    # Head + Crown (Deva) or Horns (Asura)
    r = 32 * s
    draw.ellipse([hx - r, hy - r, hx + r, hy + r], fill=head_col, outline=INK, width=5)
    if is_asura:
        draw.arc([hx - r - 12, hy - r - 22, hx - 4, hy - r + 14], 150, 290, fill=INK, width=6)
        draw.arc([hx + 4, hy - r - 22, hx + r + 12, hy - r + 14], 250, 30, fill=INK, width=6)
    else:
        draw.polygon([(hx - 20, hy - r + 4), (hx, hy - r - 26), (hx + 20, hy - r + 4)], fill=(255, 205, 55), outline=INK, width=4)

    # Eyes & mouth
    for ex in (hx - 11, hx + 11):
        draw.ellipse([ex - 4, hy - 6, ex + 4, hy + 2], fill=INK)
    if panic_run > 0:
        draw.ellipse([hx - 9, hy + 8, hx + 9, hy + 22], fill=INK)
    else:
        draw.line([(hx - 9, hy + 14), (hx + 9, hy + 14)], fill=INK, width=4)


def draw_inked_shiva(draw: ImageDraw.ImageDraw, cx: float, cy: float, s: float, t: float, blue_throat: float):
    """Unified hand-inked Lord Shiva matching the exact parchment-ink cast grammar."""
    # Golden hand-inked halo
    hr = 250 * s
    draw.ellipse([cx - hr, cy - 30 * s - hr, cx + hr, cy - 30 * s + hr], outline=(235, 165, 40), width=7)
    # Flowing Jata strands
    for st in range(-3, 4):
        pts = [(cx + st * 14 * s + st * 22 * s * (k / 5.0) + 14 * s * math.sin(t * 4.5 - k), cy - 130 * s + 165 * s * (k / 5.0)) for k in range(6)]
        draw.line(pts, fill=INK, width=max(4, int(10 * s)), joint="curve")

    # Legs, Torso, Tiger-skin dhoti
    draw.line([(cx - 18 * s, cy + 55 * s), (cx - 42 * s, cy + 195 * s)], fill=INK, width=max(5, int(10 * s)))
    draw.line([(cx + 18 * s, cy + 55 * s), (cx + 42 * s, cy + 195 * s)], fill=INK, width=max(5, int(10 * s)))
    draw.line([(cx, cy - 80 * s), (cx, cy + 60 * s)], fill=INK, width=max(6, int(12 * s)))
    draw.polygon([(cx - 38 * s, cy + 35 * s), (cx + 38 * s, cy + 35 * s), (cx + 52 * s, cy + 115 * s), (cx - 52 * s, cy + 115 * s)], fill=(228, 138, 38), outline=INK, width=5)

    # Arms + Trishul
    draw.line([(cx, cy - 55 * s), (cx - 75 * s, cy + 10 * s)], fill=INK, width=max(5, int(10 * s)))
    draw.line([(cx, cy - 55 * s), (cx + 85 * s, cy - 25 * s)], fill=INK, width=max(5, int(10 * s)))
    tx = cx + 92 * s
    draw.line([(tx, cy + 185 * s), (tx, cy - 245 * s)], fill=(240, 185, 45), width=max(5, int(8 * s)))
    draw.line([(tx, cy + 185 * s), (tx, cy - 245 * s)], fill=INK, width=2)
    draw.arc([tx - 32 * s, cy - 220 * s, tx + 32 * s, cy - 155 * s], 10, 170, fill=(240, 185, 45), width=7)

    # Head (ash-blue / ivory fill) + Crescent Moon + Third Eye
    r = 46 * s
    hy = cy - 125 * s
    draw.ellipse([cx - r, hy - r, cx + r, hy + r], fill=(192, 220, 244), outline=INK, width=6)
    draw.ellipse([cx - 24 * s, hy - r - 24 * s, cx + 24 * s, hy - r + 10 * s], fill=INK)
    draw.arc([cx + 10 * s, hy - r - 22 * s, cx + 44 * s, hy - r + 12 * s], 250, 95, fill=(255, 245, 200), width=6)
    draw.ellipse([cx - 5 * s, hy - 22 * s, cx + 5 * s, hy - 10 * s], fill=(255, 195, 45))
    for ex in (cx - 16 * s, cx + 16 * s):
        draw.ellipse([ex - 5 * s, hy - 5 * s, ex + 5 * s, hy + 5 * s], fill=INK)
    draw.line([(cx - 11 * s, hy + 20 * s), (cx + 11 * s, hy + 20 * s)], fill=INK, width=4)

    # NEELKANTH Blue Throat Glow!
    if blue_throat > 0.05:
        for rr, a in [(38 * s, int(110 * blue_throat)), (20 * s, int(220 * blue_throat))]:
            draw.ellipse([cx - rr, cy - 68 * s - rr * 0.7, cx + rr, cy - 68 * s + rr * 0.7], fill=(40, 165, 255, a))


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(TIMING_PATH, "r", encoding="utf-8") as f:
        timing = json.load(f)

    write_word_pop_ass(timing)
    scenes = timing["scenes"]
    total_dur = timing["total_duration"]
    total_frames = int(round(total_dur * FPS))
    impact_t = timing["impact_t"]

    rng = np.random.default_rng(108)
    grain_map = rng.normal(0.0, 4.5, (H, W, 1)).astype(np.float32)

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

                # Unified parchment palette per scene
                sky_palettes = {
                    1: ((218, 198, 162), (242, 224, 188)),
                    2: ((162, 178, 152), (210, 212, 178)),
                    3: ((168, 182, 208), (225, 222, 206)),
                    4: ((235, 195, 138), (248, 232, 196)),
                }
                frame = make_parchment_sky(*sky_palettes[sid], grain_map)
                draw = ImageDraw.Draw(frame, "RGBA")

                # Unified hand-inked drifting clouds
                for ci, (cx0, cy0, cs) in enumerate([(220, 340, 1.3), (780, 420, 1.1), (480, 260, 1.4)]):
                    draw_inked_cloud(draw, (cx0 + t * (28 + ci * 12)) % (W + 200) - 100, cy0, cs)

                if sid in (1, 2):
                    # Distant hand-inked hills
                    draw.polygon([(0, 1260), (260, 1080), (540, 1180), (840, 1060), (1080, 1220), (1080, 1450), (0, 1450)], fill=(198, 168, 126), outline=INK, width=4)
                    pull = math.sin(t * 5.0)
                    panic = max(0.0, (p - 0.30) / 0.70) if sid == 2 else 0.0
                    draw_inked_waves(draw, 1310, t)
                    draw_kurma_and_mandara(draw, 540, 1310, pull if sid == 1 else 0.0)
                    draw_vasuki_rope(draw, 540, 1090, pull * 36 if sid == 1 else 0.0)
                    # Asuras (Left) & Devas (Right)
                    draw_stick_warrior(draw, 165 + pull * 18, 1180, True, -0.35 * pull, panic, t)
                    draw_stick_warrior(draw, 295 + pull * 18, 1210, True, -0.35 * pull, panic, t)
                    draw_stick_warrior(draw, 785 + pull * 18, 1210, False, 0.35 * pull, panic, t)
                    draw_stick_warrior(draw, 915 + pull * 18, 1180, False, 0.35 * pull, panic, t)

                    if sid == 2:
                        # Erupting Halahala green-violet poison clouds!
                        for k in range(7):
                            px = 540 + 180 * math.sin(t * 2.4 + k)
                            py = 1120 - 420 * p + 60 * math.cos(t * 2.0 + k)
                            rr = 70 + 35 * math.sin(t * 3 + k)
                            draw.ellipse([px - rr, py - rr, px + rr, py + rr], fill=(68, 185, 92, 135), outline=INK, width=4)

                else:
                    # Hand-inked Kailash Himalayan peaks
                    draw.polygon([(0, 1380), (240, 960), (540, 740), (820, 980), (1080, 1380)], fill=(208, 204, 198), outline=INK, width=5)
                    draw.polygon([(410, 895), (540, 740), (675, 895), (580, 860), (540, 910), (495, 865)], fill=(248, 246, 240), outline=INK, width=4)
                    draw_inked_waves(draw, 1360, t, (78, 148, 175), (42, 96, 128))
                    blue_glow = min(1.0, p * 1.4) if sid == 3 else 1.0
                    draw_inked_shiva(draw, 540, 1110 + 10 * math.sin(t * 2.2), 1.35, t, blue_glow)

                    if sid == 3 and p < 0.65:
                        # Poison orb shrinking into Shiva's hand/mouth!
                        or_r = 55 * (1.0 - p / 0.65)
                        ox, oy = 540 - 75 * (1.0 - p / 0.65), 1110 - 110 * (p / 0.65)
                        draw.ellipse([ox - or_r, oy - or_r, ox + or_r, oy + or_r], fill=(68, 205, 105, 220), outline=INK, width=4)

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
