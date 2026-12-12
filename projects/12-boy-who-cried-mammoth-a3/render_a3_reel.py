"""
Render 9:16 A3 Prehistoric Dark Comedy Reel: The Boy Who Cried Mammoth
1080x1920 @ 30fps with comedic Ken Burns camera moves, hard cut into deadpan finale,
subtle dust motes, and HarfBuzz ASS subtitles.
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
SCENES_DIR = os.path.join(BASE_DIR, "assets", "scenes")
FONTS_DIR = os.path.join(REPO_ROOT, "skills", "puppet-skill", "engine", "fonts")
ASS_PATH = os.path.join(BASE_DIR, "assets", "audio", "subtitles.ass")
OUT_DIR = os.path.join(BASE_DIR, "renders", "final")
OUT_MP4 = os.path.join(OUT_DIR, "mammoth-boy-a3-9x16.mp4")
LOG_PATH = os.path.join(OUT_DIR, "ffmpeg_render.log")

W, H = 1080, 1920
FPS = 30
XFADE = 0.50


def ease_in_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60.0
    return f"{h}:{m:02d}:{s:05.2f}"


def write_ass_subtitles(timing: dict) -> None:
    header = """[Script Info]
Title: The Boy Who Cried Mammoth (A3 Prehistoric Dark Comedy)
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: TitleMain,Cinzel,52,&H0048C8FF,&H000000FF,&H00100C08,&HC0000000,-1,0,0,0,100,100,2,0,1,4,2,8,60,60,115,1
Style: TitleSub,Poppins,30,&H00F4EFE6,&H000000FF,&H00100C08,&HC0000000,-1,0,0,0,100,100,2,0,1,3,2,8,60,60,185,1
Style: SubMain,Poppins,42,&H00FFFFFF,&H000000FF,&H00120E0A,&HB0000000,-1,0,0,0,100,100,0.5,0,1,4,2,2,64,64,130,1
Style: FinaleMain,Cinzel,62,&H0048C8FF,&H000000FF,&H00100C08,&HD0000000,-1,0,0,0,100,100,3,0,1,4,2,5,60,60,0,1
Style: FinaleSub,Poppins,32,&H00FFFFFF,&H000000FF,&H00100C08,&HD0000000,-1,0,0,0,100,100,2,0,1,3,2,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = [
        f"Dialogue: 2,{ass_time(0.10)},{ass_time(2.40)},TitleMain,,0,0,0,,{{\\fad(200,300)}}THE BOY WHO CRIED MAMMOTH",
        f"Dialogue: 2,{ass_time(0.10)},{ass_time(2.40)},TitleSub,,0,0,0,,{{\\fad(200,300)}}AN AESOP FABLE · PREHISTORIC EDITION",
    ]

    for sc in timing["scenes"]:
        t0 = max(0.0, sc["vo_start"] - 0.08)
        t1 = min(timing["total_duration"], sc["vo_start"] + sc["vo_dur"] + 0.22)
        events.append(
            f"Dialogue: 1,{ass_time(t0)},{ass_time(t1)},SubMain,,0,0,0,,{{\\fad(120,120)}}{sc['text']}"
        )

    total = timing["total_duration"]
    fin_start = max(total - 2.3, 40.5)
    events.append(
        f"Dialogue: 3,{ass_time(fin_start)},{ass_time(total)},FinaleMain,,0,0,0,,{{\\pos(540,870)\\fad(250,200)}}MORAL: DON'T CRY MAMMOTH"
    )
    events.append(
        f"Dialogue: 3,{ass_time(fin_start)},{ass_time(total)},FinaleSub,,0,0,0,,{{\\pos(540,955)\\fad(250,200)}}AESOP'S FABLES · A3"
    )

    with open(ASS_PATH, "w", encoding="utf-8") as f:
        f.write(header + "\n".join(events) + "\n")


# Camera trajectories per scene: (z0, z1, cx0, cy0, cx1, cy1)
CAMERAS = {
    1: (1.00, 1.10, 0.50, 0.50, 0.38, 0.36),   # Push toward Pip kicking feet on cliff
    2: (1.08, 1.00, 0.50, 0.56, 0.50, 0.48),   # Pull back from laughing Pip to deadpan tribe
    3: (1.00, 1.09, 0.50, 0.50, 0.48, 0.46),   # Push into Chief Grog's furious stare
    4: (1.02, 1.11, 0.48, 0.64, 0.52, 0.42),   # Low-angle tilt up from screaming Pip to Mammoth
    5: (1.00, 1.06, 0.50, 0.50, 0.50, 0.48),   # Slow deadpan push on unbothered tribe
}


def render_camera_frame(img: Image.Image, scene_id: int, p: float, t_abs: float) -> Image.Image:
    z0, z1, cx0, cy0, cx1, cy1 = CAMERAS[scene_id]
    ep = ease_in_out(p)
    z = z0 + (z1 - z0) * ep
    cx = cx0 + (cx1 - cx0) * ep
    cy = cy0 + (cy1 - cy0) * ep

    # Comedic panic micro-shake in Scene 4 when mammoth looms
    if scene_id == 4 and 0.45 <= p <= 0.85:
        amp = 8.0 * math.sin(math.pi * (p - 0.45) / 0.40)
        cx += (amp * math.sin(t_abs * 42.0)) / W
        cy += (amp * math.cos(t_abs * 49.0)) / H

    iw, ih = img.size
    crop_w = iw / z
    crop_h = ih / z
    x0 = max(0.0, min(iw - crop_w, cx * iw - crop_w * 0.5))
    y0 = max(0.0, min(ih - crop_h, cy * ih - crop_h * 0.5))

    return img.transform(
        (W, H),
        Image.Transform.EXTENT,
        (x0, y0, x0 + crop_w, y0 + crop_h),
        resample=Image.Resampling.BILINEAR,
    )


def build_motes(count: int = 24, seed: int = 303):
    rng = random.Random(seed)
    motes = []
    for _ in range(count):
        motes.append({
            "x": rng.uniform(0.0, W),
            "y": rng.uniform(0.0, H),
            "vy": rng.uniform(18.0, 50.0),
            "vx": rng.uniform(-12.0, 12.0),
            "phase": rng.uniform(0.0, math.tau),
            "r": rng.uniform(1.6, 3.4),
            "alpha": rng.uniform(0.25, 0.65),
        })
    return motes


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(TIMING_PATH, "r", encoding="utf-8") as f:
        timing = json.load(f)

    write_ass_subtitles(timing)
    print("Wrote subtitles:", ASS_PATH)

    plates = {}
    for sc in timing["scenes"]:
        sid = sc["id"]
        path = os.path.join(SCENES_DIR, f"scene_{sid:02d}.png")
        im = Image.open(path).convert("RGB")
        plates[sid] = im.resize((1242, 2208), Image.Resampling.LANCZOS)

    vig = np.zeros((H, W, 1), dtype=np.float32)
    for y in range(int(H * 0.72), H):
        frac = max(0.0, (y - H * 0.72) / (H * 0.28))
        vig[y, :, 0] = 0.44 * (frac ** 1.3)

    motes = build_motes()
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
                p = (t - sc["scene_start"]) / max(0.01, sc["scene_dur"])
                frame_img = render_camera_frame(plates[sc["id"]], sc["id"], p, t)

                # Cross-dissolve except hard comedic cut from Scene 4 -> Scene 5
                if cur_idx + 1 < len(scenes) and sc["id"] != 4:
                    nxt = scenes[cur_idx + 1]
                    rem = sc["scene_end"] - t
                    if rem < XFADE:
                        alpha = ease_in_out(1.0 - rem / XFADE)
                        p_next = max(0.0, (t - nxt["scene_start"]) / max(0.01, nxt["scene_dur"]))
                        nxt_img = render_camera_frame(plates[nxt["id"]], nxt["id"], p_next, t)
                        frame_img = Image.blend(frame_img, nxt_img, alpha)

                fade_mult = 1.0
                if t < 0.35:
                    fade_mult = t / 0.35
                elif total_dur - t < 0.45:
                    fade_mult = max(0.0, (total_dur - t) / 0.45)

                arr = np.asarray(frame_img, dtype=np.float32)
                arr *= (1.0 - vig)
                if fade_mult < 1.0:
                    arr *= fade_mult

                out_img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")
                draw = ImageDraw.Draw(out_img, "RGBA")
                for mt in motes:
                    my = (mt["y"] - mt["vy"] * t) % H
                    mx = (mt["x"] + mt["vx"] * t + 12.0 * math.sin(t * 1.8 + mt["phase"])) % W
                    pulse = 0.5 + 0.5 * math.sin(t * 3.5 + mt["phase"])
                    a = int(255 * mt["alpha"] * pulse * fade_mult)
                    r = mt["r"]
                    draw.ellipse([mx - r, my - r, mx + r, my + r], fill=(255, 195, 110, a))

                proc.stdin.write(out_img.tobytes())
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
