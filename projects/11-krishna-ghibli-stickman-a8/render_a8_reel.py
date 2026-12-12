"""
Render 9:16 A8 Studio Ghibli Stickman Reel: Young Krishna & The Yamuna Flute
1080x1920 @ 30fps with 2.5D Ken Burns camera motion, cross-dissolves,
floating golden fireflies, and HarfBuzz-shaped dual Hindi + English ASS subtitles.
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
OUT_MP4 = os.path.join(OUT_DIR, "krishna-ghibli-stickman-9x16.mp4")
LOG_PATH = os.path.join(OUT_DIR, "ffmpeg_render.log")

W, H = 1080, 1920
FPS = 30
XFADE = 0.75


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
Title: Young Krishna & The Yamuna Flute (A8 Studio Ghibli Stickman)
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: TitleHi,Tiro Devanagari Hindi,64,&H0066E5FF,&H000000FF,&H00120B08,&HC0000000,0,0,0,0,100,100,0,0,1,4,2,8,60,60,110,1
Style: TitleEn,Cormorant,36,&H00F2F4FF,&H000000FF,&H00120B08,&HC0000000,-1,0,0,0,100,100,2,0,1,3,2,8,60,60,190,1
Style: SubHi,Tiro Devanagari Hindi,48,&H00FFFFFF,&H000000FF,&H00100A06,&HB0000000,0,0,0,0,100,100,0,0,1,4,2,2,64,64,205,1
Style: SubEn,Cormorant,36,&H00D8EEFF,&H000000FF,&H00100A06,&HB0000000,-1,0,0,0,100,100,0.5,0,1,3,2,2,64,64,95,1
Style: FinaleHi,Tiro Devanagari Hindi,90,&H0066E5FF,&H000000FF,&H00120B08,&HD0000000,0,0,0,0,100,100,0,0,1,5,3,5,60,60,0,1
Style: FinaleEn,Cormorant,44,&H00FFFFFF,&H000000FF,&H00120B08,&HD0000000,-1,0,0,0,100,100,4,0,1,3,2,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = [
        f"Dialogue: 2,{ass_time(0.15)},{ass_time(2.50)},TitleHi,,0,0,0,,{{\\fad(300,350)}}॥ यमुना तीरे कान्हा ॥",
        f"Dialogue: 2,{ass_time(0.15)},{ass_time(2.50)},TitleEn,,0,0,0,,{{\\fad(300,350)}}KRISHNA & THE YAMUNA FLUTE",
    ]

    for sc in timing["scenes"]:
        t0 = max(0.0, sc["vo_start"] - 0.10)
        t1 = min(timing["total_duration"], sc["vo_start"] + sc["vo_dur"] + 0.25)
        events.append(
            f"Dialogue: 1,{ass_time(t0)},{ass_time(t1)},SubHi,,0,0,0,,{{\\fad(180,180)}}{sc['text']}"
        )
        events.append(
            f"Dialogue: 1,{ass_time(t0)},{ass_time(t1)},SubEn,,0,0,0,,{{\\fad(180,180)}}{sc['en']}"
        )

    total = timing["total_duration"]
    fin_start = max(total - 2.6, 33.2)
    events.append(
        f"Dialogue: 3,{ass_time(fin_start)},{ass_time(total)},FinaleHi,,0,0,0,,{{\\pos(540,860)\\fad(400,250)}}॥ राधे राधे ॥"
    )
    events.append(
        f"Dialogue: 3,{ass_time(fin_start)},{ass_time(total)},FinaleEn,,0,0,0,,{{\\pos(540,960)\\fad(400,250)}}RADHE RADHE"
    )

    with open(ASS_PATH, "w", encoding="utf-8") as f:
        f.write(header + "\n".join(events) + "\n")


# Camera trajectories per scene: (z0, z1, cx0, cy0, cx1, cy1)
CAMERAS = {
    1: (1.00, 1.09, 0.50, 0.50, 0.42, 0.56),   # Push toward Krishna & glowing diya on ghat
    2: (1.00, 1.08, 0.50, 0.50, 0.50, 0.44),   # Gentle crane up while Krishna plays flute
    3: (1.01, 1.09, 0.50, 0.52, 0.52, 0.54),   # Push in on Krishna, deer & calf
    4: (1.00, 1.09, 0.52, 0.52, 0.54, 0.56),   # Push toward leaf-boat diya release
    5: (1.09, 1.00, 0.50, 0.58, 0.50, 0.46),   # Pull back & tilt up to moonlit Yamuna
}


def render_camera_frame(img: Image.Image, scene_id: int, p: float) -> Image.Image:
    z0, z1, cx0, cy0, cx1, cy1 = CAMERAS[scene_id]
    ep = ease_in_out(p)
    z = z0 + (z1 - z0) * ep
    cx = cx0 + (cx1 - cx0) * ep
    cy = cy0 + (cy1 - cy0) * ep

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


def build_fireflies(count: int = 34, seed: int = 108):
    rng = random.Random(seed)
    flies = []
    for _ in range(count):
        flies.append({
            "x": rng.uniform(0.0, W),
            "y": rng.uniform(0.15 * H, 0.90 * H),
            "vy": rng.uniform(14.0, 42.0),
            "vx": rng.uniform(-16.0, 16.0),
            "phase": rng.uniform(0.0, math.tau),
            "r": rng.uniform(2.0, 4.2),
            "alpha": rng.uniform(0.35, 0.85),
        })
    return flies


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
    for y in range(int(H * 0.70), H):
        frac = max(0.0, (y - H * 0.70) / (H * 0.30))
        vig[y, :, 0] = 0.38 * (frac ** 1.4)

    flies = build_fireflies()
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
                frame_img = render_camera_frame(plates[sc["id"]], sc["id"], p)

                if cur_idx + 1 < len(scenes):
                    nxt = scenes[cur_idx + 1]
                    rem = sc["scene_end"] - t
                    if rem < XFADE:
                        alpha = ease_in_out(1.0 - rem / XFADE)
                        p_next = max(0.0, (t - nxt["scene_start"]) / max(0.01, nxt["scene_dur"]))
                        nxt_img = render_camera_frame(plates[nxt["id"]], nxt["id"], p_next)
                        frame_img = Image.blend(frame_img, nxt_img, alpha)

                fade_mult = 1.0
                if t < 0.45:
                    fade_mult = t / 0.45
                elif total_dur - t < 0.55:
                    fade_mult = max(0.0, (total_dur - t) / 0.55)

                arr = np.asarray(frame_img, dtype=np.float32)
                arr *= (1.0 - vig)
                if fade_mult < 1.0:
                    arr *= fade_mult

                out_img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")
                draw = ImageDraw.Draw(out_img, "RGBA")
                for fl in flies:
                    fy = (fl["y"] - fl["vy"] * t + 12.0 * math.cos(t * 1.4 + fl["phase"])) % H
                    fx = (fl["x"] + fl["vx"] * t + 20.0 * math.sin(t * 1.6 + fl["phase"])) % W
                    pulse = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(t * 3.2 + fl["phase"]))
                    a = int(255 * fl["alpha"] * pulse * fade_mult)
                    r = fl["r"]
                    draw.ellipse([fx - r * 2.4, fy - r * 2.4, fx + r * 2.4, fy + r * 2.4], fill=(255, 220, 110, a // 3))
                    draw.ellipse([fx - r, fy - r, fx + r, fy + r], fill=(255, 245, 180, a))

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
