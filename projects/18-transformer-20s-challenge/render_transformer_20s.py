"""
Render ~29s Interactive AI Teacher Transformer Explainer:
- Cyber-Gold AI Teacher character on screen (blinking, RMS lip-sync, walking/gesturing,
  pointing laser/stick directly at Tokens, Embeddings, Q·K^T, Quiz & Winner!)
- 3-Second Interactive Viewer Quiz ("COMMENT A, B, or C BEFORE 0!")
- Live countdown timer + glowing data packets + Word-by-Word Gold/White Pop captions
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
Title: Interactive AI Teacher Transformer - Word-Pop Captions
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: PopCap,Poppins,52,&H00FFFFFF,&H00FFFFFF,&H0004060E,&H00000000,-1,0,0,0,100,100,1,0,1,6,3,2,65,65,165,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    for sc in timing["scenes"]:
        words = sc["words"]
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


def draw_timer(draw: ImageDraw.ImageDraw, t: float, total_dur: float, quiz_rem: float, font_num, font_lbl):
    cx, cy, r = 925, 165, 84
    if quiz_rem > 0:
        col = RED
        frac = quiz_rem / 3.0
        txt = f"{math.ceil(quiz_rem):d}!"
        lbl = "QUIZ"
        pulse = 1.0 + 0.08 * abs(math.sin(t * math.pi * 3))
    else:
        rem = max(0.0, total_dur - t)
        frac = rem / total_dur
        col = RED if rem <= 3.5 else GOLD
        txt = f"{rem:04.1f}s"
        lbl = "CLOCK"
        pulse = 1.0

    rr = r * pulse
    draw.ellipse([cx - rr - 10, cy - rr - 10, cx + rr + 10, cy + rr + 10], fill=(col[0], col[1], col[2], 45))
    draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(16, 22, 38), outline=col, width=4)
    draw.arc([cx - rr + 10, cy - rr + 10, cx + rr - 10, cy + rr - 10], -90, -90 + 360 * frac, fill=col, width=12)
    draw.text((cx - (22 if quiz_rem > 0 else 54), cy - 20), txt, fill=WHITE, font=font_num)
    draw.text((cx - 40, cy + 94), lbl, fill=col, font=font_lbl)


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


def draw_cyber_teacher(draw: ImageDraw.ImageDraw, cx: float, cy: float, pose: str, t: float, mouth_open: float, blink: bool, target_xy=None):
    """Animated Cyber-Gold AI Teacher with glowing glasses, tie, laser pointer & lip-sync."""
    s = 1.05
    bob = 6 * math.sin(t * 4.0)
    cy += bob
    hx, hy = cx, cy - 105 * s
    sh_y = cy - 58 * s
    hip_y = cy + 32 * s

    # Legs
    draw.line([(cx, hip_y), (cx - 24 * s, hip_y + 78 * s)], fill=CYAN, width=8)
    draw.line([(cx, hip_y), (cx + 24 * s, hip_y + 78 * s)], fill=CYAN, width=8)

    # Torso & Gold Tie
    draw.line([(cx, sh_y), (cx, hip_y)], fill=CYAN, width=9)
    draw.polygon([(cx - 8 * s, sh_y), (cx + 8 * s, sh_y), (cx + 12 * s, sh_y + 40 * s), (cx, sh_y + 50 * s), (cx - 12 * s, sh_y + 40 * s)], fill=GOLD)

    # Arms + Laser Pointer
    if pose == "point" and target_xy is not None:
        hx_hand, hy_hand = cx + 68 * s, sh_y - 42 * s
        draw.line([(cx, sh_y), (hx_hand, hy_hand)], fill=CYAN, width=8)
        draw.line([(cx, sh_y), (cx - 48 * s, sh_y + 28 * s)], fill=CYAN, width=8)
        # Glowing pointer beam toward diagram!
        draw.line([(hx_hand, hy_hand), target_xy], fill=(255, 200, 56, 150), width=4)
        draw.ellipse([target_xy[0] - 8, target_xy[1] - 8, target_xy[0] + 8, target_xy[1] + 8], fill=GOLD)
    elif pose == "celebrate":
        draw.line([(cx, sh_y), (cx - 58 * s, sh_y - 62 * s)], fill=CYAN, width=8)
        draw.line([(cx, sh_y), (cx + 58 * s, sh_y - 62 * s)], fill=CYAN, width=8)
    elif pose == "quiz":
        # Hand cupped / pointing toward viewer!
        draw.line([(cx, sh_y), (cx + 62 * s, sh_y - 24 * s)], fill=CYAN, width=8)
        draw.line([(cx, sh_y), (cx - 52 * s, sh_y - 45 * s)], fill=CYAN, width=8)
    else:
        draw.line([(cx, sh_y), (cx - 48 * s, sh_y + 26 * s)], fill=CYAN, width=8)
        draw.line([(cx, sh_y), (cx + 54 * s, sh_y - 12 * s)], fill=CYAN, width=8)

    # Head + Glowing Cyan Glasses
    r = 42 * s
    draw.ellipse([hx - r, hy - r, hx + r, hy + r], fill=(20, 28, 48), outline=CYAN, width=5)
    for gx in (hx - 14 * s, hx + 14 * s):
        draw.ellipse([gx - 11 * s, hy - 13 * s, gx + 11 * s, hy + 9 * s], outline=GOLD, width=4)
        if not blink:
            draw.ellipse([gx - 4 * s, hy - 5 * s, gx + 4 * s, hy + 3 * s], fill=WHITE)
        else:
            draw.line([(gx - 7 * s, hy - 2 * s), (gx + 7 * s, hy - 2 * s)], fill=WHITE, width=3)
    draw.line([(hx - 3 * s, hy - 2 * s), (hx + 3 * s, hy - 2 * s)], fill=GOLD, width=3)

    # RMS Lip-Sync Mouth
    my = hy + 19 * s
    if mouth_open > 0.12:
        mh = (4 + 10 * mouth_open) * s
        draw.ellipse([hx - 11 * s, my - mh * 0.5, hx + 11 * s, my + mh], fill=GOLD, outline=WHITE, width=2)
    else:
        draw.arc([hx - 12 * s, my - 6 * s, hx + 12 * s, my + 9 * s], 10, 170, fill=WHITE, width=4)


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
    rms_arr = timing["lip_sync_rms"]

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
                blink = (t % 3.1) < 0.13

                cur_idx = 0
                for idx, sc in enumerate(scenes):
                    if t >= sc["scene_start"]:
                        cur_idx = idx
                sc = scenes[cur_idx]
                sid = sc["id"]
                p = (t - sc["scene_start"]) / max(0.01, sc["scene_dur"])

                sx, sy = 0.0, 0.0
                flash_a = 0
                for ht in stage_hits:
                    dt = t - ht
                    if 0.0 <= dt <= 0.35:
                        amp = 16.0 * math.exp(-dt * 9.0)
                        sx += amp * math.sin(t * 75.0)
                        sy += amp * math.cos(t * 68.0)
                    if 0.0 <= dt <= 0.12:
                        flash_a = max(flash_a, int(95 * (1.0 - dt / 0.12)))

                frame = bg_plate.copy()
                draw = ImageDraw.Draw(frame, "RGBA")

                quiz_rem = max(0.0, scenes[3]["scene_end"] - t) if sid == 4 and (scenes[3]["scene_end"] - t) <= 3.0 else 0.0
                draw.text((64 + sx, 110 + sy), "HOW CHATGPT THINKS", fill=GOLD, font=font_h1)
                draw.text((64 + sx, 168 + sy), f"STEP {sid} / 5  ·  INTERACTIVE", fill=CYAN, font=font_b)
                draw_timer(draw, t, total_dur, quiz_rem, font_b, font_s)

                stages = ["1. HOOK", "2. EMBED", "3. Q·K·V", "4. QUIZ!", "5. WINNER"]
                for si, st_txt in enumerate(stages):
                    bx = 125 + si * 207 + sx * 0.4
                    bc = GOLD if (si + 1) == sid else (GREEN if (si + 1) < sid else (75, 95, 135))
                    draw_neon_box(draw, bx, 290 + sy * 0.4, 188, 62, st_txt, font_s, bc)

                xs = [230, 540, 850]
                tokens = [("The", "464"), ("sky", "6766"), ("is", "318")]
                teacher_pose = "idle"
                teacher_xy = (185, 1460)
                target_xy = None

                if sid == 1:
                    core_r = 115 + 16 * math.sin(t * 9.0)
                    draw.ellipse([540 - core_r + sx, 560 - core_r + sy, 540 + core_r + sx, 560 + core_r + sy], fill=(56, 212, 255, 45), outline=CYAN, width=5)
                    draw_neon_box(draw, 540 + sx, 560 + sy, 560, 96, 'INPUT:  "The sky is ___"', font_b, GOLD)
                    teacher_pose = "point"
                    target_xy = (540 + sx, 610 + sy)

                elif sid == 2:
                    vals_list = [[0.8, 0.3, 0.9, 0.5], [0.4, 0.9, 0.2, 0.8], [0.6, 0.4, 0.7, 0.3]]
                    for i, (tok, tid) in enumerate(tokens):
                        draw_neon_box(draw, xs[i] + sx, 475 + sy, 215, 76, f"#{tid} ({tok})", font_b, GOLD)
                        draw_packet_wire(draw, (xs[i] + sx, 515 + sy), (xs[i] + sx, 615 + sy), t + i * 0.3, GOLD)
                        draw.rounded_rectangle([xs[i] - 95 + sx, 615 + sy, xs[i] + 95 + sx, 920 + sy], radius=16, fill=(18, 26, 46), outline=CYAN, width=4)
                        for bi, v in enumerate(vals_list[i]):
                            bx = xs[i] - 66 + bi * 44 + sx
                            bh = int(190 * v * min(1.0, p * 2.2) * (0.92 + 0.08 * math.sin(t * 8 + bi)))
                            draw.rectangle([bx - 12, 875 - bh + sy, bx + 12, 875 + sy], fill=CYAN, outline=WHITE, width=2)
                    draw.text((280 + sx, 985 + sy), "+ POSITIONAL ENCODING", fill=GOLD, font=font_b)
                    pts = [(x + sx, 1110 + sy + 60 * math.sin(x * 0.016 + t * 7.0)) for x in range(280, 965, 18)]
                    draw.line(pts, fill=CYAN, width=6, joint="curve")
                    teacher_pose = "point"
                    target_xy = (540 + sx, 890 + sy)

                elif sid == 3:
                    qkv = [("Q (Query)", GOLD), ("K (Key)", CYAN), ("V (Value)", GREEN)]
                    for i, (lbl, col) in enumerate(qkv):
                        draw_neon_box(draw, xs[i] + sx, 475 + sy, 240, 78, lbl, font_b, col)
                        draw_packet_wire(draw, (xs[i] + sx, 515 + sy), (540 + sx, 645 + sy), t + i * 0.25, col)
                    draw_neon_box(draw, 540 + sx, 690 + sy, 600, 84, "Score = Softmax( Q · K^T / sqrt(d) )", font_b, GOLD)
                    weights = [[0.65, 0.25, 0.10], [0.15, 0.72, 0.13], [0.12, 0.78, 0.10]]
                    gx0, gy0, cell = 370 + sx, 810 + sy, 130
                    for r in range(3):
                        for c in range(3):
                            wv = weights[r][c]
                            cx_c, cy_c = gx0 + c * cell, gy0 + r * cell
                            glow = min(1.0, p * 2.0) * wv
                            fc = (int(20 + 235 * glow), int(28 + 145 * glow), int(55 - 20 * glow))
                            draw.rectangle([cx_c, cy_c, cx_c + cell - 8, cy_c + cell - 8], fill=fc, outline=GOLD if wv > 0.6 else CYAN, width=4)
                            draw.text((cx_c + 28, cy_c + 44), f"{wv:.2f}", fill=WHITE, font=font_s)
                    teacher_pose = "point"
                    target_xy = (480 + sx, 980 + sy)

                elif sid == 4:
                    # 3-Second Interactive Viewer Quiz!
                    draw_neon_box(draw, 540 + sx, 500 + sy, 760, 110, 'QUIZ:  "The sky is ___ ?"', font_h1, GOLD, (38, 28, 14))
                    draw.text((295 + sx, 590 + sy), "COMMENT YOUR GUESS!", fill=RED, font=font_b)
                    opts = [("A)  BLUE", CYAN), ("B)  CLEAR", GOLD), ("C)  PIZZA", GREEN)]
                    for oi, (otxt, ocol) in enumerate(opts):
                        oy = 735 + oi * 140 + sy
                        draw_neon_box(draw, 620 + sx, oy, 480, 100, otxt, font_b, ocol)
                    teacher_pose = "quiz"
                    teacher_xy = (205, 1180)

                else:
                    # Stage 5: Winner Reveal!
                    draw.text((280 + sx, 455 + sy), "SOFTMAX WINNER:", fill=GOLD, font=font_b)
                    preds = [("A) blue", 0.84, GOLD), ("B) clear", 0.11, CYAN), ("C) pizza", 0.01, (195, 95, 105))]
                    grow = min(1.0, p * 2.1)
                    for bi, (wt, pr, col) in enumerate(preds):
                        by = 535 + bi * 120 + sy
                        draw.text((260 + sx, by + 18), wt, fill=WHITE, font=font_b)
                        bw = int(420 * pr * grow)
                        draw.rounded_rectangle([470 + sx, by, 470 + max(24, bw) + sx, by + 72], radius=12, fill=col, outline=WHITE, width=3)
                        draw.text((490 + max(24, bw) + sx, by + 18), f"{int(pr * 100 * grow)}%", fill=col, font=font_b)
                    if p > 0.30:
                        draw_neon_box(draw, 600 + sx, 1060 + sy, 640, 110, 'A) "BLUE" WINS (84%)!', font_b, GOLD, (38, 28, 14))
                    teacher_pose = "celebrate"
                    teacher_xy = (185, 1320)

                # Draw the Animated Cyber-Gold AI Teacher on screen!
                draw_cyber_teacher(draw, teacher_xy[0] + sx * 0.5, teacher_xy[1] + sy * 0.5, teacher_pose, t, mouth_open, blink, target_xy)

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
