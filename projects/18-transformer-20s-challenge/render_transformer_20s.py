"""
Render 20.00s Technical AI Explainer: Full Transformer Pipeline in 20 Seconds
- Live 20.0s -> 0.0s circular ring + digital countdown timer at top-right
- Proper step-by-step animated technical diagrams:
  1. Tokenization ("The sky is" -> IDs 464, 6766, 318)
  2. Embeddings + Positional Encoding sine wave
  3. Q, K, V Self-Attention diagram + 3x3 Attention Matrix + weighted sum
  4. MLP + Softmax probability bars ("blue" 84% wins!)
- Word-by-word Gold/White pop highlight ASS captions (NO dark rectangle bar)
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
INK = (24, 20, 16)


def ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60.0
    return f"{h}:{m:02d}:{s:05.2f}"


def write_word_pop_ass(timing: dict) -> None:
    header = """[Script Info]
Title: Transformer Pipeline in 20s - Word-Pop Captions
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: PopCap,Poppins,50,&H00FFFFFF,&H00FFFFFF,&H00080610,&H00000000,-1,0,0,0,100,100,1,0,1,6,3,2,70,70,190,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    for sc in timing["scenes"]:
        words = sc["words"]
        chunks = [words[i : i + 4] for i in range(0, len(words), 4)]
        for ch in chunks:
            c_end = ch[-1]["end"] + 0.12
            for idx, active in enumerate(ch):
                w_start = active["start"]
                w_end = active["end"] if idx < len(ch) - 1 else c_end
                parts = []
                for j, item in enumerate(ch):
                    if j == idx:
                        parts.append(
                            f"{{\\c&H0038D4FF&\\fscx114\\fscy114\\t(0,80,\\fscx104\\fscy104)}}{item['word']}{{\\r}}"
                        )
                    else:
                        parts.append(item["word"])
                events.append(
                    f"Dialogue: 1,{ass_time(w_start)},{ass_time(w_end)},PopCap,,0,0,0,,{' '.join(parts)}"
                )

    with open(ASS_PATH, "w", encoding="utf-8") as f:
        f.write(header + "\n".join(events) + "\n")


def make_blueprint_bg():
    rng = np.random.default_rng(108)
    base = np.full((H, W, 3), (240, 232, 212), dtype=np.float32)
    grain = rng.normal(0.0, 3.8, (H, W, 1)).astype(np.float32)
    arr = np.clip(base + grain, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr, mode="RGB")
    draw = ImageDraw.Draw(img, "RGBA")
    for gx in range(0, W, 90):
        draw.line([(gx, 0), (gx, H)], fill=(188, 176, 152, 95), width=2)
    for gy in range(0, H, 90):
        draw.line([(0, gy), (W, gy)], fill=(188, 176, 152, 95), width=2)
    return img


def draw_timer(draw: ImageDraw.ImageDraw, t: float, total_dur: float, font_num, font_lbl):
    rem = max(0.0, total_dur - t)
    frac = rem / total_dur
    cx, cy, r = 930, 165, 82
    col = (218, 52, 38) if rem <= 4.0 else (235, 145, 25)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(252, 246, 232), outline=INK, width=5)
    draw.arc([cx - r + 10, cy - r + 10, cx + r - 10, cy + r - 10], -90, -90 + 360 * frac, fill=col, width=12)
    txt = f"{rem:04.1f}s"
    draw.text((cx - 56, cy - 22), txt, fill=INK, font=font_num)
    draw.text((cx - 46, cy + 92), "TIMER", fill=INK, font=font_lbl)


def draw_box(draw: ImageDraw.ImageDraw, cx: float, cy: float, w: float, h: float, title: str, font, fill=(252, 248, 238)):
    draw.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=16, fill=fill, outline=INK, width=4)
    bb = draw.textbbox((0, 0), title, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((cx - tw / 2, cy - th / 2 - 4), title, fill=INK, font=font)


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(TIMING_PATH, "r", encoding="utf-8") as f:
        timing = json.load(f)

    write_word_pop_ass(timing)
    bg_plate = make_blueprint_bg()
    font_h1 = ImageFont.truetype(os.path.join(FONTS_DIR, "Cinzel-Black.ttf"), 44)
    font_b = ImageFont.truetype(os.path.join(FONTS_DIR, "PoppinsDeva-Bold.ttf"), 30)
    font_s = ImageFont.truetype(os.path.join(FONTS_DIR, "PoppinsDeva-Bold.ttf"), 24)

    scenes = timing["scenes"]
    total_dur = timing["total_duration"]
    total_frames = int(round(total_dur * FPS))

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

                frame = bg_plate.copy()
                draw = ImageDraw.Draw(frame, "RGBA")

                # Header & Live 20s Timer
                draw.text((64, 110), "TRANSFORMER PIPELINE", fill=INK, font=font_h1)
                draw.text((64, 168), f"STAGE {sid} / 4", fill=(185, 78, 22), font=font_b)
                draw_timer(draw, t, total_dur, font_b, font_s)

                # Persistent Pipeline Mini-Bar at top (y=280)
                stages = ["1. TOKENS", "2. EMBED", "3. Q·K·V", "4. SOFTMAX"]
                for si, st_txt in enumerate(stages):
                    sx = 155 + si * 255
                    col = (255, 212, 85) if (si + 1) == sid else ((188, 226, 172) if (si + 1) < sid else (235, 228, 212))
                    draw_box(draw, sx, 290, 225, 68, st_txt, font_s, col)

                # Main Technical Diagram Area (y=400..1500)
                tokens = [("The", "464"), ("sky", "6766"), ("is", "318")]
                xs = [230, 540, 850]

                if sid == 1:
                    # Stage 1: Raw Sentence -> Split into Numbered Tokens
                    draw_box(draw, 540, 520, 620, 100, 'INPUT:  "The sky is"', font_b, (255, 240, 195))
                    spread = min(1.0, p * 1.6)
                    for i, (tok, tid) in enumerate(tokens):
                        tx = 540 + (xs[i] - 540) * spread
                        ty = 520 + (820 - 520) * spread
                        draw.line([(540, 570), (tx, ty - 60)], fill=INK, width=5)
                        draw_box(draw, tx, ty, 240, 110, f'"{tok}"  ->  #{tid}', font_b, (255, 225, 115))

                elif sid == 2:
                    # Stage 2: Token IDs -> Embedding Vector Columns + Positional Sine Wave
                    vals_list = [[0.8, 0.3, 0.9, 0.5], [0.4, 0.9, 0.2, 0.8], [0.6, 0.4, 0.7, 0.3]]
                    for i, (tok, tid) in enumerate(tokens):
                        draw_box(draw, xs[i], 490, 210, 82, f"#{tid} ({tok})", font_b, (255, 225, 115))
                        draw.line([(xs[i], 535), (xs[i], 640)], fill=INK, width=5)
                        # Vector bars
                        draw.rounded_rectangle([xs[i] - 95, 645, xs[i] + 95, 975], radius=16, fill=(252, 248, 238), outline=INK, width=4)
                        for bi, v in enumerate(vals_list[i]):
                            bx = xs[i] - 66 + bi * 44
                            bh = int(210 * v * min(1.0, p * 2.0))
                            draw.rectangle([bx - 12, 920 - bh, bx + 12, 920], fill=(75, 155, 215), outline=INK, width=3)
                        draw.text((xs[i] - 68, 932), "VEC [d=512]", fill=INK, font=font_s)

                    # Positional Encoding Sine Wave
                    draw.text((120, 1060), "+ POSITIONAL ENCODING (SIN/COS)", fill=(185, 78, 22), font=font_b)
                    pts = [(x, 1210 + 75 * math.sin(x * 0.015 + t * 5.0)) for x in range(120, 965, 20)]
                    draw.line(pts, fill=(45, 135, 195), width=7, joint="curve")

                elif sid == 3:
                    # Stage 3: Q, K, V Self-Attention Working & 3x3 Attention Matrix
                    qkv_labels = [("Q (Query)", (255, 195, 95)), ("K (Key)", (145, 215, 245)), ("V (Value)", (165, 228, 155))]
                    for i, (lbl, col) in enumerate(qkv_labels):
                        draw_box(draw, xs[i], 495, 240, 85, lbl, font_b, col)
                        draw.line([(xs[i], 540), (540, 680)], fill=INK, width=5)

                    draw_box(draw, 540, 725, 580, 95, "Score = Softmax( Q · K^T / sqrt(d) )", font_b, (255, 232, 160))

                    # 3x3 Attention Weight Matrix Heatmap
                    weights = [
                        [0.65, 0.25, 0.10],
                        [0.15, 0.72, 0.13],
                        [0.12, 0.78, 0.10],
                    ]
                    gx0, gy0, cell = 330, 860, 140
                    draw.text((gx0, 815), "ATTENTION WEIGHTS MATRIX", fill=INK, font=font_s)
                    reveal = min(1.0, p * 1.8)
                    for r in range(3):
                        for c in range(3):
                            wval = weights[r][c]
                            cx_c = gx0 + c * cell
                            cy_c = gy0 + r * cell
                            fill_c = (255, int(240 - 110 * wval * reveal), int(220 - 165 * wval * reveal))
                            draw.rectangle([cx_c, cy_c, cx_c + cell - 8, cy_c + cell - 8], fill=fill_c, outline=INK, width=4)
                            draw.text((cx_c + 34, cy_c + 48), f"{wval:.2f}", fill=INK, font=font_s)

                    draw.line([(540, 1290), (540, 1365)], fill=INK, width=5)
                    draw_box(draw, 540, 1415, 540, 86, "Context Output = SUM (Weight · V)", font_b, (175, 232, 165))

                else:
                    # Stage 4: MLP -> Softmax Probability Bars -> Winner "blue" (84%)!
                    draw_box(draw, 540, 480, 560, 86, "FEED-FORWARD MLP + LINEAR", font_b, (220, 232, 248))
                    draw.line([(540, 525), (540, 600)], fill=INK, width=5)
                    draw.text((130, 615), "SOFTMAX NEXT-TOKEN PROBABILITIES:", fill=INK, font=font_b)

                    preds = [
                        ("blue", 0.84, (255, 195, 55)),
                        ("clear", 0.11, (145, 200, 235)),
                        ("dark", 0.04, (195, 195, 195)),
                        ("pizza", 0.01, (215, 185, 185)),
                    ]
                    bar_grow = min(1.0, p * 1.9)
                    for bi, (wtxt, prob, col) in enumerate(preds):
                        by = 720 + bi * 125
                        draw.text((130, by + 18), f'"{wtxt}"', fill=INK, font=font_b)
                        bw = int(560 * prob * bar_grow)
                        draw.rounded_rectangle([310, by, 310 + max(24, bw), by + 74], radius=12, fill=col, outline=INK, width=4)
                        draw.text((330 + max(24, bw), by + 18), f"{int(prob * 100 * bar_grow)}%", fill=INK, font=font_b)

                    # Final Prediction Result Box
                    if p > 0.45:
                        draw_box(draw, 540, 1330, 740, 120, 'OUTPUT:  "The sky is BLUE"', font_h1, (255, 220, 95))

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
