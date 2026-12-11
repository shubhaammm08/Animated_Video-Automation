"""Cinematic 2.5D camera, cross-dissolve, particle & audio-mix renderer for 3D plates."""
from __future__ import annotations

import json
import math
import subprocess
import wave
from pathlib import Path
from typing import List, Tuple

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SCENES_DIR = ROOT / "assets" / "scenes"
AUDIO_DIR = ROOT / "assets" / "audio"
SFX_DIR = AUDIO_DIR / "sfx"
TIMING_JSON = AUDIO_DIR / "timing.json"
MASTER_WAV = AUDIO_DIR / "master_mix.wav"
FINAL_DIR = ROOT / "renders" / "final"
FINAL_MP4 = FINAL_DIR / "baal-hanuman-3d-cinematic-9x16.mp4"

WIDTH = 1080
HEIGHT = 1920
FPS = 30
TRANSITION_SEC = 0.85

GOLD = (251, 191, 36)
WHITE = (255, 255, 255)
CREAM = (255, 251, 235)
FONT_BOLD = Path("C:/Windows/Fonts/segoeuib.ttf")

# Per-scene camera keyframes: (zoom_start, zoom_end, pan_x_start, pan_x_end, pan_y_start, pan_y_end)
CAMERA_MOVES = {
    1: (1.00, 1.11, 0.00, 0.00, 0.02, -0.02),
    2: (1.03, 1.13, 0.00, 0.00, 0.04, -0.04),
    3: (1.05, 1.15, -0.02, 0.02, 0.04, -0.04),
    4: (1.02, 1.12, 0.00, 0.00, 0.01, -0.01),
    5: (1.09, 1.09, -0.04, 0.04, 0.00, 0.00),
    6: (1.12, 1.01, 0.00, 0.00, -0.02, 0.01),
}


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def ease_in_out_sine(t: float) -> float:
    t = clamp(t)
    return -(math.cos(math.pi * t) - 1.0) / 2.0


def load_wav_mono(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        return np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0


def save_wav_mono(path: Path, samples: np.ndarray, sr: int = 44100) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    limited = np.tanh(samples * 0.92) / 0.92
    pcm = (np.clip(limited, -0.98, 0.98) * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def mix_audio(timing: dict) -> Path:
    sr = 44100
    n_total = int(float(timing["total_duration"]) * sr)
    music = load_wav_mono(Path(timing["music_wav"]))
    music = music[:n_total] if len(music) >= n_total else np.pad(music, (0, n_total - len(music)))

    vo_track = np.zeros(n_total, dtype=np.float64)
    duck_mask = np.ones(n_total, dtype=np.float64)
    for sc in timing["scenes"]:
        vo = load_wav_mono(Path(sc["vo_wav"]))
        i0 = int(sc["vo_start"] * sr)
        i1 = min(n_total, i0 + len(vo))
        if i1 > i0:
            vo_track[i0:i1] += vo[: i1 - i0] * 1.05
            duck_mask[max(0, i0 - int(0.18 * sr)) : min(n_total, i1 + int(0.18 * sr))] = 0.34

    win = int(0.14 * sr)
    duck_smooth = np.clip(np.convolve(duck_mask, np.ones(win) / win, mode="same"), 0.32, 1.0)

    sfx_track = np.zeros(n_total, dtype=np.float64)

    def place(name: str, at_s: float, gain: float = 0.42) -> None:
        p = SFX_DIR / f"{name}.wav"
        if not p.exists():
            return
        s = load_wav_mono(p)
        i0 = int(at_s * sr)
        i1 = min(n_total, i0 + len(s))
        if i1 > i0 and i0 >= 0:
            sfx_track[i0:i1] += s[: i1 - i0] * gain

    sc_map = {sc["id"]: sc for sc in timing["scenes"]}
    place("bell", sc_map[1]["scene_start"] + 0.15, 0.38)
    place("whoosh", sc_map[3]["scene_start"] + 0.25, 0.42)
    place("boom", sc_map[5]["scene_start"] + 0.20, 0.45)
    place("bell", sc_map[6]["scene_start"] + 0.30, 0.38)

    master = music * 0.36 * duck_smooth + vo_track + sfx_track
    save_wav_mono(MASTER_WAV, master, sr)
    return MASTER_WAV


def sample_camera_plate(plate: Image.Image, sid: int, frac: float) -> Image.Image:
    """Apply smooth Ken Burns zoom + pan on a pre-upscaled 1080x1920 plate."""
    z0, z1, px0, px1, py0, py1 = CAMERA_MOVES[sid]
    e = ease_in_out_sine(frac)
    zoom = z0 + (z1 - z0) * e
    px = px0 + (px1 - px0) * e
    py = py0 + (py1 - py0) * e

    crop_w = WIDTH / zoom
    crop_h = HEIGHT / zoom
    cx = WIDTH * (0.5 + px)
    cy = HEIGHT * (0.5 + py)
    x0 = clamp(cx - crop_w / 2, 0.0, WIDTH - crop_w)
    y0 = clamp(cy - crop_h / 2, 0.0, HEIGHT - crop_h)
    return plate.transform(
        (WIDTH, HEIGHT),
        Image.Transform.EXTENT,
        (x0, y0, x0 + crop_w, y0 + crop_h),
        resample=Image.Resampling.BILINEAR,
    )


def draw_embers(canvas: Image.Image, t: float, dark_scene: bool = False) -> None:
    overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for i in range(22):
        px = (i * 197 + 60 + math.sin(t * 0.7 + i) * 35) % WIDTH
        py = (i * 283 + 120 - t * (28 + (i % 5) * 9)) % HEIGHT
        r = 2.5 + (i % 3) * 1.8
        a = int((45 + 45 * math.sin(t * 2.1 + i)) * (0.6 if dark_scene else 1.0))
        col = (200, 220, 255) if dark_scene else GOLD
        d.ellipse([px - r, py - r, px + r, py + r], fill=col + (max(10, min(140, a)),))
    canvas.alpha_composite(overlay)


def draw_word_captions(canvas: Image.Image, words: List[dict], t_global: float, font: ImageFont.FreeTypeFont) -> None:
    chunks = [words[i : i + 3] for i in range(0, len(words), 3)]
    active = None
    for ch in chunks:
        if ch[0]["start"] - 0.1 <= t_global <= ch[-1]["end"] + 0.2:
            active = ch
            break
    if not active:
        return

    overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    spaces = "   "
    widths = [d.textbbox((0, 0), item["word"], font=font)[2] for item in active]
    sp_w = d.textbbox((0, 0), spaces, font=font)[2]
    total_w = sum(widths) + sp_w * (len(active) - 1)
    x_cur = (WIDTH - total_w) / 2.0
    cy = 1520.0

    for idx, item in enumerate(active):
        is_on = item["start"] - 0.05 <= t_global <= item["end"] + 0.06
        col = GOLD if is_on else WHITE
        for ox, oy in [(-3, -3), (3, -3), (-3, 3), (3, 3), (0, 5)]:
            d.text((x_cur + ox, cy + oy), item["word"], font=font, fill=(8, 6, 16, 235), anchor="lm")
        d.text((x_cur, cy), item["word"], font=font, fill=col + (255,), anchor="lm")
        x_cur += widths[idx] + sp_w

    canvas.alpha_composite(overlay)


def main() -> None:
    FINAL_DIR.mkdir(parents=True, exist_ok=True)
    timing = json.loads(TIMING_JSON.read_text(encoding="utf-8"))
    audio_path = mix_audio(timing)
    total_dur = float(timing["total_duration"])
    total_frames = int(round(total_dur * FPS))

    plates = {}
    for sid in range(1, 7):
        im = Image.open(SCENES_DIR / f"scene_{sid:02d}.png").convert("RGBA")
        plates[sid] = im.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)

    font_cap = ImageFont.truetype(str(FONT_BOLD), 52) if FONT_BOLD.exists() else ImageFont.load_default()
    font_cta = ImageFont.truetype(str(FONT_BOLD), 36) if FONT_BOLD.exists() else ImageFont.load_default()

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg, "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}", "-pix_fmt", "rgb24", "-r", str(FPS), "-i", "-",
        "-i", str(audio_path),
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest",
        str(FINAL_MP4),
    ]

    log_path = FINAL_DIR / "ffmpeg_render.log"
    scenes = timing["scenes"]

    with open(log_path, "w", encoding="utf-8") as log_f:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=log_f)
        assert proc.stdin is not None

        for f_idx in range(total_frames):
            t_global = f_idx / FPS
            active_idx = len(scenes) - 1
            for idx, sc in enumerate(scenes):
                if sc["scene_start"] <= t_global < sc["scene_end"]:
                    active_idx = idx
                    break

            sc = scenes[active_idx]
            sid = sc["id"]
            frac = clamp((t_global - sc["scene_start"]) / max(0.1, sc["scene_dur"]))
            frame = sample_camera_plate(plates[sid], sid, frac)

            # Smooth cross-dissolve into next scene during last TRANSITION_SEC
            time_left = sc["scene_end"] - t_global
            if active_idx + 1 < len(scenes) and time_left < TRANSITION_SEC:
                nxt = scenes[active_idx + 1]
                nxt_frac = clamp((t_global - nxt["scene_start"]) / max(0.1, nxt["scene_dur"]))
                nxt_frame = sample_camera_plate(plates[nxt["id"]], nxt["id"], nxt_frac)
                blend = ease_in_out_sine(1.0 - time_left / TRANSITION_SEC)
                frame = Image.blend(frame, nxt_frame, blend)

            draw_embers(frame, t_global, dark_scene=(sid == 5))

            # Subtle CTA pill in final 3.8s
            if sid == 6 and (sc["scene_end"] - t_global) < 4.0:
                p = clamp((t_global - (sc["scene_end"] - 4.0)) / 0.6)
                ca = int(255 * p)
                ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
                d = ImageDraw.Draw(ov)
                d.rounded_rectangle([290, 1340, 790, 1416], radius=38, fill=GOLD + (ca,), outline=CREAM + (ca,), width=3)
                d.text((540, 1378), "FOLLOW FOR MORE →", font=font_cta, fill=(18, 12, 24, ca), anchor="mm")
                frame.alpha_composite(ov)

            draw_word_captions(frame, sc["words"], t_global, font_cap)
            proc.stdin.write(frame.convert("RGB").tobytes())

            if (f_idx + 1) % 200 == 0 or f_idx + 1 == total_frames:
                print(f"Rendered {f_idx + 1}/{total_frames} frames", flush=True)

        proc.stdin.close()
        ret = proc.wait()

    if ret != 0:
        raise RuntimeError(f"FFmpeg failed (exit {ret}). Check {log_path}")
    print(f"Exported 3D cinematic MP4: {FINAL_MP4}")


if __name__ == "__main__":
    main()
