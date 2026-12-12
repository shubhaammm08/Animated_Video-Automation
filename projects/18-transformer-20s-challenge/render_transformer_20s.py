"""
Upgraded 20.00s High-Retention Transformer Pipeline Explainer:
- Dark Cyber-Gold high-contrast visual aesthetic (#0C101C + #38D4FF + #FFC838)
- Animated glowing data packets shooting along wires between stages
- Camera spring recoil/shake on every stage transition + instant 0s flash hook
- Live pulsing 20.0s -> 00.0s countdown timer + Word-by-Word Gold/White Pop captions
"""
import json
import math
import os
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(BASE_DIR, "..", ".."))
TIMING_PATH = os.path.join(BASE_DIR, "assets", "audio", "timing.json")
FONTS_DIR = os.path.join(REPO_ROOT, "skills", "puppet-skill", "engine", "fonts")
ASS_PATH = os.path.join(BASE_DIR, "assets", "audio", "subtitles.ass")
OUT_DIR = os.path.join(BASE_DIR, "renders", "final")
OUT_MP4 = os.path.join(OUT_DIR, "transformer-20s-9x16.mp4")
LOG_PATH = os.path.join(OUT_DIR, "ffmpeg_render.log")

W, H = 1080, 1920
FPS = 30
CYAN = (56, 212, 255)
GOLD = (255, 200, 56)
GREEN = (64, 224, 136)
RED = (255, 72, 64)
WHITE = (248, 250, 255)


def ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60.0
    return f"{h}:{m:02d}:{s:05.2f}"


def write_word_pop_ass(timing: dict) -> None:
    header = """[Script Info]
Title: Transformer Pipeline 20s Hook - Word-Pop Captions
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: PopCap,Poppins,54,&H00FFFFFF,&H00FFFFFF,&H0004060E,&H00000000,-1,0,0,0,100,100,1,0,1,6,3,2,65,65,185,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    for sc in timing["scenes"]:
        words = sc["words"]
        chunks = [words[i : i + 3] for i in range(0, len(words), 3)]
        for ch in chunks:
            c_end = ch[-1]["end"] + 0.10
            for idx, active in enumerate(ch):
                w_start = active["start"]
                w_end = active["end"] if idx < len(ch) - 1 else c_end
                parts = []
                for j, item in enumerate(ch):
                    if j == idx:
                        parts.append(
                            f"{{\\c&H0038C8FF&\\fscx118\\fscy118\\t(0,75,\\fscx105\\fscy105)}}{item['word']}{{\\r}}"
                        )
                    else:
                        parts.append(item["word"])
                events.append(
                    f"Dialogue: 1,{ass_time(w_start)},{ass_time(w_end)},PopCap,,0,0,0,,{' '.join(parts)}"
                )

    with open(ASS_PATH, "w", encoding="utf-8") as f:
        f.write(header + "\n".join(events) + "\n")


def make_cyber_bg():
    base = np.zeros((H, W, 3), dtype=np.float32)
    ys = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
    base[:, :, 0] = 10 + 8 * ys
    base[:, :, 1] = 14 + 10 * ys
    base[:, :, 2] = 28 + 18 * ys
    img = Image.fromarray(base.astype(np.uint8), mode="RGB")
    draw = ImageDraw.Draw(img, "RGBA")
    for gx in range(0, W, 90):
        draw.line([(gx, 0), (gx, H)], fill=(38, 56, 95, 70), width=2)
    for gy in range(0, H, 90):
        draw.line([(0, gy), (W, gy)], fill=(38, 56, 95, 70), width=2)
    return img


def draw_timer(draw: ImageDraw.ImageDraw, t: float, total_dur: float, font_num, font_lbl):
    rem = max(0.0, total_dur - t)
    frac = rem / total_dur
    cx, cy, r = 925, 165, 84
    col = RED if rem <= 3.5 else GOLD
    pulse = 1.0 + (0.06 * abs(math.sin(t * math.pi * 2)) if rem <= 3.5 else 0.0)
    rr = r * pulse
    draw.ellipse([cx - rr - 10, cy - rr - 10, cx + rr + 10, cy + rr + 10], fill=(col[0], col[1], col[2], 45))
    draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(16, 22, 38), outline=col, width=4)
    draw.arc([cx - rr + 10, cy - rr + 10, cx + rr - 10, cy + rr - 10], -90, -90 + 360 * frac, fill=col, width=12)
    draw.text((cx - 54, cy - 20), f"{rem:04.1f}s", fill=WHITE, font=font_num)
    draw.text((cx - 42, cy + 94), "CLOCK", fill=col, font=font_lbl)


def draw_neon_box(draw: ImageDraw.ImageDraw, cx: float, cy: float, w: float, h: float, title: str, font, border_col=CYAN, fill=(18, 26, 46)):
    draw.rounded_rectangle([cx - w / 2 - 5, cy - h / 2 - 5, cx + w / 2 + 5, cy + h / 2 + 5], radius=20, fill=(border_col[0], border_col[1], border_col[2], 50))
    draw.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=16, fill=fill, outline=border_col, width=4)
    bb = draw.textbbox((0, 0), title, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((cx - tw / 2, cy - th / 2 - 4), title, fill=WHITE, font=font)


def draw_packet_wire(draw: ImageDraw.ImageDraw, p0, p1, t: float, col=GOLD):
    draw.line([p0, p1], fill=(col[0], col[1], col[2], 120), width=5)
    frac = (t * 2.2) % 1.0
    px = p0[0] + (p1[0] - p0[0]) * frac
    py = p0[1] + (p1[1] - p0[1]) * frac
    draw.ellipse([px - 10, py - 10, px + 10, py + 10], fill=WHITE, outline=col, width=4)


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(TIMING_PATH, "r", encoding="utf-8") as f:
        timing = json.load(f)

    write_word_pop_ass(timing)
    bg_plate = make_cyber_bg()
    font_h1 = ImageFont.truetype(os.path.join(FONTS_DIR, "Cinzel-Black.ttf"), 44)
    font_b = ImageFont.truetype(os.path.join(FONTS_DIR, "PoppinsDeva-Bold.ttf"), 30)
    font_s = ImageFont.truetype(os.path.join(FONTS_DIR, "PoppinsDeva-Bold.ttf"), 23)

    scenes = timing["scenes"]
    total_dur = timing["total_duration"]
    total_frames = int(round(total_dur * FPS))
    stage_hits = [sc["scene_start"] for sc in scenes]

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

                # Camera spring shake on every stage transition!
                sx, sy = 0.0, 0.0
                flash_a = 0
                for ht in stage_hits:
                    dt = t - ht
                    if 0.0 <= dt <= 0.35:
                        amp = 18.0 * math.exp(-dt * 9.0)
                        sx += amp * math.sin(t * 75.0)
                        sy += amp * math.cos(t * 68.0)
                    if 0.0 <= dt <= 0.12:
                        flash_a = max(flash_a, int(110 * (1.0 - dt / 0.12)))

                frame = bg_plate.copy()
                draw = ImageDraw.Draw(frame, "RGBA")

                draw.text((64 + sx, 110 + sy), "HOW CHATGPT THINKS", fill=GOLD, font=font_h1)
                draw.text((64 + sx, 168 + sy), f"STAGE {sid} / 4  ·  LIVE DEMO", fill=CYAN, font=font_b)
                draw_timer(draw, t, total_dur, font_b, font_s)

                stages = ["1. HOOK", "2. EMBED", "3. Q·K·V", "4. WINNER"]
                for si, st_txt in enumerate(stages):
                    bx = 155 + si * 255 + sx * 0.4
                    bc = GOLD if (si + 1) == sid else (GREEN if (si + 1) < sid else (75, 95, 135))
                    draw_neon_box(draw, bx, 290 + sy * 0.4, 225, 66, st_txt, font_s, bc)

                xs = [230, 540, 850]
                tokens = [("The", "464"), ("sky", "6766"), ("is", "318")]

                if sid == 1:
                    # Pulsing AI Neural Core + Token Split
                    core_r = 120 + 18 * math.sin(t * 9.0)
                    draw.ellipse([540 - core_r + sx, 560 - core_r + sy, 540 + core_r + sx, 560 + core_r + sy], fill=(56, 212, 255, 45), outline=CYAN, width=5)
                    draw_neon_box(draw, 540 + sx, 560 + sy, 560, 100, 'INPUT:  "The sky is"', font_b, GOLD)
                    spread = min(1.0, p * 1.5)
                    for i, (tok, tid) in enumerate(tokens):
                        tx = 540 + (xs[i] - 540) * spread + sx
                        ty = 560 + (920 - 560) * spread + sy
                        draw_packet_wire(draw, (540 + sx, 610 + sy), (tx, ty - 55), t + i * 0.2, CYAN)
                        draw_neon_box(draw, tx, ty, 240, 105, f'"{tok}" -> #{tid}', font_b, CYAN)

                elif sid == 2:
                    # Animated Vector Bars + Glowing Positional Sine Wave
                    vals_list = [[0.8, 0.3, 0.9, 0.5], [0.4, 0.9, 0.2, 0.8], [0.6, 0.4, 0.7, 0.3]]
                    for i, (tok, tid) in enumerate(tokens):
                        draw_neon_box(draw, xs[i] + sx, 485 + sy, 215, 80, f"#{tid} ({tok})", font_b, GOLD)
                        draw_packet_wire(draw, (xs[i] + sx, 525 + sy), (xs[i] + sx, 640 + sy), t + i * 0.3, GOLD)
                        draw.rounded_rectangle([xs[i] - 95 + sx, 640 + sy, xs[i] + 95 + sx, 975 + sy], radius=16, fill=(18, 26, 46), outline=CYAN, width=4)
                        for bi, v in enumerate(vals_list[i]):
                            bx = xs[i] - 66 + bi * 44 + sx
                            bh = int(210 * v * min(1.0, p * 2.2) * (0.92 + 0.08 * math.sin(t * 8 + bi)))
                            draw.rectangle([bx - 12, 920 - bh + sy, bx + 12, 920 + sy], fill=CYAN, outline=WHITE, width=2)
                        draw.text((xs[i] - 62 + sx, 934 + sy), "VEC [512]", fill=WHITE, font=font_s)

                    draw.text((130 + sx, 1055 + sy), "+ POSITIONAL ENCODING WAVE", fill=GOLD, font=font_b)
                    pts = [(x + sx, 1210 + sy + 78 * math.sin(x * 0.016 + t * 7.0)) for x in range(120, 965, 18)]
                    draw.line(pts, fill=CYAN, width=7, joint="curve")

                elif sid == 3:
                    # Q, K, V Firing Packets into Score Box -> 3x3 Attention Matrix
                    qkv = [("Q (Query)", GOLD), ("K (Key)", CYAN), ("V (Value)", GREEN)]
                    for i, (lbl, col) in enumerate(qkv):
                        draw_neon_box(draw, xs[i] + sx, 485 + sy, 240, 82, lbl, font_b, col)
                        draw_packet_wire(draw, (xs[i] + sx, 528 + sy), (540 + sx, 675 + sy), t + i * 0.25, col)

                    draw_neon_box(draw, 540 + sx, 725 + sy, 600, 92, "Score = Softmax( Q · K^T / sqrt(d) )", font_b, GOLD)

                    weights = [[0.65, 0.25, 0.10], [0.15, 0.72, 0.13], [0.12, 0.78, 0.10]]
                    gx0, gy0, cell = 330 + sx, 860 + sy, 140
                    draw.text((gx0, 815 + sy), "ATTENTION MATRIX", fill=CYAN, font=font_s)
                    for r in range(3):
                        for c in range(3):
                            wv = weights[r][c]
                            cx_c, cy_c = gx0 + c * cell, gy0 + r * cell
                            glow = min(1.0, p * 2.0) * wv
                            fc = (int(20 + 235 * glow), int(28 + 145 * glow), int(55 - 20 * glow))
                            draw.rectangle([cx_c, cy_c, cx_c + cell - 8, cy_c + cell - 8], fill=fc, outline=GOLD if wv > 0.6 else CYAN, width=4)
                            draw.text((cx_c + 34, cy_c + 48), f"{wv:.2f}", fill=WHITE, font=font_s)

                    draw_packet_wire(draw, (540 + sx, 1285 + sy), (540 + sx, 1370 + sy), t, GREEN)
                    draw_neon_box(draw, 540 + sx, 1415 + sy, 560, 86, "Output = SUM ( Weight · V )", font_b, GREEN)

                else:
                    # Stage 4: Softmax Probability Race -> "BLUE" Wins!
                    draw_neon_box(draw, 540 + sx, 480 + sy, 580, 84, "MLP + SOFTMAX CLASSIFIER", font_b, CYAN)
                    draw_packet_wire(draw, (540 + sx, 522 + sy), (540 + sx, 605 + sy), t, GOLD)
                    draw.text((130 + sx, 620 + sy), "NEXT-TOKEN PROBABILITY:", fill=GOLD, font=font_b)

                    preds = [("blue", 0.84, GOLD), ("clear", 0.11, CYAN), ("dark", 0.04, (140, 155, 185)), ("pizza", 0.01, (195, 95, 105))]
                    grow = min(1.0, p * 2.1)
                    for bi, (wt, pr, col) in enumerate(preds):
                        by = 720 + bi * 125 + sy
                        draw.text((130 + sx, by + 18), f'"{wt}"', fill=WHITE, font=font_b)
                        bw = int(550 * pr * grow)
                        draw.rounded_rectangle([310 + sx, by, 310 + max(24, bw) + sx, by + 74], radius=12, fill=col, outline=WHITE, width=3)
                        draw.text((330 + max(24, bw) + sx, by + 18), f"{int(pr * 100 * grow)}%", fill=col, font=font_b)

                    if p > 0.40:
                        draw_neon_box(draw, 540 + sx, 1330 + sy, 760, 120, 'PREDICTION:  "The sky is BLUE"', font_h1, GOLD, (38, 28, 14))

                if flash_a > 0:
                    draw.rectangle([0, 0, W, H], fill=(255, 240, 195, flash_a))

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
