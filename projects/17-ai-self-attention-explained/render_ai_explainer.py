"""
Render 37.31s Unified Parchment-Ink 2D AI Explainer:
"How Self-Attention Works (Dog & Ball Example)"
- 100% unified hand-inked notebook-parchment style across presenter, dog, ball, word cards & BG
- Real 30fps motion: presenter kicks away scary math, dog chases ball, glowing attention
  beams animate & snap from DOG -> BALL when FAST flips to ROUND!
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
OUT_MP4 = os.path.join(OUT_DIR, "self-attention-explained-9x16.mp4")
LOG_PATH = os.path.join(OUT_DIR, "ffmpeg_render.log")

W, H = 1080, 1920
FPS = 30
INK = (26, 20, 16)


def ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60.0
    return f"{h}:{m:02d}:{s:05.2f}"


def write_word_pop_ass(timing: dict) -> None:
    header = """[Script Info]
Title: Self-Attention Explained - Word-Pop Captions
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: HookTop,Cinzel,52,&H0038D4FF,&H000000FF,&H00080610,&H00000000,-1,0,0,0,100,100,3,0,1,5,3,8,60,60,115,1
Style: PopCap,Poppins,48,&H00FFFFFF,&H00FFFFFF,&H00080610,&H00000000,-1,0,0,0,100,100,1,0,1,6,3,2,70,70,210,1
Style: FinaleMain,Cinzel,58,&H0038D4FF,&H000000FF,&H00080610,&H00000000,-1,0,0,0,100,100,3,0,1,5,3,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = [
        f"Dialogue: 2,{ass_time(0.00)},{ass_time(2.60)},HookTop,,0,0,0,,{{\\fad(60,250)}}HOW CHATGPT THINKS",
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
    events.append(
        f"Dialogue: 3,{ass_time(total - 2.1)},{ass_time(total)},FinaleMain,,0,0,0,,{{\\pos(540,360)\\fad(220,200)}}SELF-ATTENTION = CONTEXT"
    )

    with open(ASS_PATH, "w", encoding="utf-8") as f:
        f.write(header + "\n".join(events) + "\n")


def make_notebook_bg():
    rng = np.random.default_rng(42)
    base = np.full((H, W, 3), (242, 232, 208), dtype=np.float32)
    grain = rng.normal(0.0, 4.0, (H, W, 1)).astype(np.float32)
    arr = np.clip(base + grain, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr, mode="RGB")
    draw = ImageDraw.Draw(img, "RGBA")
    # Subtle unified hand-inked notebook grid
    for gx in range(0, W, 90):
        draw.line([(gx, 0), (gx, H)], fill=(195, 182, 155, 95), width=2)
    for gy in range(0, H, 90):
        draw.line([(0, gy), (W, gy)], fill=(195, 182, 155, 95), width=2)
    return img


def draw_presenter(draw: ImageDraw.ImageDraw, cx: float, cy: float, pose: str, t: float, mouth_open: float, blink: bool):
    """Unified parchment-ink stickman AI Detective with glasses, pointer & lip-sync."""
    s = 1.18
    hx, hy = cx, cy - 110 * s
    sh_y = cy - 62 * s
    hip_y = cy + 35 * s

    # Legs
    if pose == "kick":
        draw.line([(cx, hip_y), (cx - 28 * s, hip_y + 85 * s)], fill=INK, width=8)
        draw.line([(cx, hip_y), (cx + 75 * s, hip_y + 18 * s)], fill=INK, width=8)
    else:
        draw.line([(cx, hip_y), (cx - 26 * s, hip_y + 85 * s)], fill=INK, width=8)
        draw.line([(cx, hip_y), (cx + 26 * s, hip_y + 85 * s)], fill=INK, width=8)

    # Torso & small scarf/tie
    draw.line([(cx, sh_y), (cx, hip_y)], fill=INK, width=9)
    draw.polygon([(cx - 8 * s, sh_y), (cx + 8 * s, sh_y), (cx + 12 * s, sh_y + 42 * s), (cx, sh_y + 52 * s), (cx - 12 * s, sh_y + 42 * s)], fill=(235, 110, 35), outline=INK, width=3)

    # Arms
    if pose == "point_up":
        draw.line([(cx, sh_y), (cx + 68 * s, sh_y - 52 * s)], fill=INK, width=8)
        draw.line([(cx, sh_y), (cx - 52 * s, sh_y + 28 * s)], fill=INK, width=8)
    elif pose == "celebrate":
        draw.line([(cx, sh_y), (cx - 62 * s, sh_y - 68 * s)], fill=INK, width=8)
        draw.line([(cx, sh_y), (cx + 62 * s, sh_y - 68 * s)], fill=INK, width=8)
    else:
        draw.line([(cx, sh_y), (cx - 54 * s, sh_y + 32 * s)], fill=INK, width=8)
        draw.line([(cx, sh_y), (cx + 58 * s, sh_y + 12 * s)], fill=INK, width=8)

    # Head + glasses
    r = 44 * s
    draw.ellipse([hx - r, hy - r, hx + r, hy + r], fill=(252, 248, 238), outline=INK, width=6)
    for gx in (hx - 15 * s, hx + 15 * s):
        draw.ellipse([gx - 12 * s, hy - 14 * s, gx + 12 * s, hy + 10 * s], outline=INK, width=4)
        if not blink:
            draw.ellipse([gx - 4 * s, hy - 6 * s, gx + 4 * s, hy + 2 * s], fill=INK)
        else:
            draw.line([(gx - 7 * s, hy - 2 * s), (gx + 7 * s, hy - 2 * s)], fill=INK, width=4)
    draw.line([(hx - 3 * s, hy - 2 * s), (hx + 3 * s, hy - 2 * s)], fill=INK, width=4)

    # Lip-sync mouth
    my = hy + 20 * s
    if mouth_open > 0.12:
        mh = (4 + 10 * mouth_open) * s
        draw.ellipse([hx - 11 * s, my - mh * 0.5, hx + 11 * s, my + mh], fill=(140, 35, 28), outline=INK, width=3)
    else:
        draw.arc([hx - 12 * s, my - 6 * s, hx + 12 * s, my + 10 * s], 10, 170, fill=INK, width=4)


def draw_dog(draw: ImageDraw.ImageDraw, cx: float, cy: float, t: float, highlight: bool):
    col = (245, 175, 65) if highlight else (205, 165, 118)
    bounce = 8 * abs(math.sin(t * 7.0))
    cy -= bounce
    # Body
    draw.ellipse([cx - 52, cy - 26, cx + 52, cy + 26], fill=col, outline=INK, width=5)
    # Tail wagging
    draw.line([(cx - 48, cy - 6), (cx - 78, cy - 32 + 16 * math.sin(t * 14.0))], fill=INK, width=6)
    # Legs
    cyc = 18 * math.sin(t * 10.0)
    draw.line([(cx - 32, cy + 20), (cx - 38 - cyc, cy + 56)], fill=INK, width=6)
    draw.line([(cx + 32, cy + 20), (cx + 38 + cyc, cy + 56)], fill=INK, width=6)
    # Head & floppy ear
    draw.ellipse([cx + 26, cy - 52, cx + 84, cy + 6], fill=col, outline=INK, width=5)
    draw.ellipse([cx + 22, cy - 38, cx + 44, cy - 2], fill=(135, 85, 45), outline=INK, width=4)
    draw.ellipse([cx + 58, cy - 34, cx + 68, cy - 24], fill=INK)


def draw_ball(draw: ImageDraw.ImageDraw, cx: float, cy: float, t: float, highlight: bool):
    bounce = 14 * abs(math.sin(t * 5.0))
    cy -= bounce
    if highlight:
        draw.ellipse([cx - 54, cy - 54, cx + 54, cy + 54], fill=(255, 215, 65, 110))
    draw.ellipse([cx - 36, cy - 36, cx + 36, cy + 36], fill=(232, 68, 52), outline=INK, width=5)
    draw.arc([cx - 26, cy - 26, cx + 26, cy + 26], 30, 150, fill=(255, 245, 220), width=4)


def draw_word_card(draw: ImageDraw.ImageDraw, cx: float, cy: float, text: str, font, active_pct: int = 0):
    bw, bh = 215, 96
    fill = (255, 224, 110) if active_pct >= 80 else (252, 246, 232)
    if active_pct >= 80:
        draw.rounded_rectangle([cx - bw // 2 - 8, cy - bh // 2 - 8, cx + bw // 2 + 8, cy + bh // 2 + 8], radius=22, fill=(255, 195, 45, 120))
    draw.rounded_rectangle([cx - bw // 2, cy - bh // 2, cx + bw // 2, cy + bh // 2], radius=18, fill=fill, outline=INK, width=5)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text((cx - tw // 2, cy - th // 2 - 6), text, fill=INK, font=font)
    if active_pct > 0:
        badge = f"{active_pct}%"
        draw.text((cx - 28, cy + bh // 2 + 12), badge, fill=(195, 75, 15) if active_pct >= 80 else (110, 100, 88), font=font)


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(TIMING_PATH, "r", encoding="utf-8") as f:
        timing = json.load(f)

    write_word_pop_ass(timing)
    bg_plate = make_notebook_bg()
    font_bold = ImageFont.truetype(os.path.join(FONTS_DIR, "PoppinsDeva-Bold.ttf"), 34)
    font_math = ImageFont.truetype(os.path.join(FONTS_DIR, "Cinzel-Black.ttf"), 40)

    scenes = timing["scenes"]
    total_dur = timing["total_duration"]
    total_frames = int(round(total_dur * FPS))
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
                blink = (t % 3.2) < 0.13

                cur_idx = 0
                for idx, sc in enumerate(scenes):
                    if t >= sc["scene_start"]:
                        cur_idx = idx
                sc = scenes[cur_idx]
                sid = sc["id"]
                p = (t - sc["scene_start"]) / max(0.01, sc["scene_dur"])

                frame = bg_plate.copy()
                draw = ImageDraw.Draw(frame, "RGBA")

                # Scene 1: Scary Transformer Math card kicked off-screen by presenter!
                if sid == 1:
                    kick_p = max(0.0, (p - 0.35) / 0.65)
                    mx = 580 + 780 * (kick_p ** 1.6)
                    my = 620 - 260 * kick_p
                    draw.rounded_rectangle([mx - 260, my - 90, mx + 260, my + 90], radius=22, fill=(255, 210, 200), outline=INK, width=5)
                    draw.text((mx - 215, my - 24), "Attn = Softmax(QK^T)", fill=(185, 28, 28), font=font_math)
                    pose = "kick" if 0.30 <= p <= 0.65 else "idle"
                    draw_presenter(draw, 250 + 80 * min(1.0, p * 2), 920, pose, t, mouth_open, blink)

                else:
                    # Scenes 2-5: Visual Dog & Ball + Interactive Word Cards + Attention Beam!
                    dog_hi = sid == 3
                    ball_hi = sid == 5
                    draw_dog(draw, 255, 515, t, dog_hi)
                    draw_ball(draw, 805, 515, t, ball_hi)

                    # Word Cards row
                    last_word = "ROUND" if (sid == 5 or (sid == 4 and p > 0.55)) else "FAST"
                    dog_pct = 90 if sid == 3 else (8 if sid == 5 else 0)
                    ball_pct = 10 if sid == 3 else (92 if sid == 5 else 0)

                    # Animated Attention Beams from [IT] (540, 960) to [DOG] (200, 740) or [BALL] (540, 740)
                    it_x, it_y = 260, 1020
                    dog_x, dog_y = 260, 740
                    ball_x, ball_y = 800, 740

                    if sid == 3:
                        grow = min(1.0, p * 1.8)
                        draw.line([(it_x, it_y - 48), (dog_x, it_y - 48 + (dog_y + 48 - (it_y - 48)) * grow)], fill=(255, 175, 25, 230), width=14)
                        draw.line([(it_x, it_y - 48), (ball_x, ball_y + 48)], fill=(150, 140, 125, 140), width=4)
                    elif sid == 5:
                        snap = min(1.0, p * 3.0)
                        draw.line([(it_x, it_y - 48), (dog_x, dog_y + 48)], fill=(150, 140, 125, 120), width=4)
                        tx = it_x + (ball_x - it_x) * snap
                        ty = (it_y - 48) + ((ball_y + 48) - (it_y - 48)) * snap
                        draw.line([(it_x, it_y - 48), (tx, ty)], fill=(255, 175, 25, 240), width=16)

                    draw_word_card(draw, dog_x, dog_y, "DOG", font_bold, dog_pct)
                    draw_word_card(draw, ball_x, ball_y, "BALL", font_bold, ball_pct)
                    draw_word_card(draw, it_x, it_y, "IT", font_bold, 0)
                    draw_word_card(draw, 800, 1020, last_word, font_bold, 95 if sid == 4 and p > 0.55 else 0)

                    pose = "celebrate" if sid == 5 else ("point_up" if sid in (3, 4) else "idle")
                    draw_presenter(draw, 540, 1340, pose, t, mouth_open, blink)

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
