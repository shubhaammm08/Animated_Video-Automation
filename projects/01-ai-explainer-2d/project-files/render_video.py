"""Master video renderer: previews, audio mixdown, SRT captions, and final H.264 MP4 export."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import wave
from pathlib import Path
from typing import Dict, List

import imageio_ffmpeg
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "project-files"))

from engine import (
    CORAL,
    CYAN,
    FPS,
    GOLD,
    HEIGHT,
    VIOLET,
    WIDTH,
    create_base_background,
    draw_ambient_grid_and_particles,
    draw_caption_bar,
)
from scenes import SCENE_RENDERERS

TIMING_JSON = ROOT / "assets" / "audio" / "timing.json"
SFX_DIR = ROOT / "assets" / "audio" / "sfx"
PREVIEW_DIR = ROOT / "renders" / "previews"
FINAL_DIR = ROOT / "renders" / "final"
MASTER_WAV = ROOT / "assets" / "audio" / "master_mix.wav"
FINAL_MP4 = FINAL_DIR / "how-ai-learns-9x16.mp4"
FINAL_SRT = FINAL_DIR / "captions.srt"

SCENE_ACCENTS = {
    1: CYAN,
    2: CYAN,
    3: CORAL,
    4: VIOLET,
    5: GOLD,
    6: GOLD,
}


def load_wav_mono(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        frames = wf.readframes(wf.getnframes())
        data = np.frombuffer(frames, dtype=np.int16).astype(np.float64) / 32768.0
        return data


def save_wav_mono(path: Path, samples: np.ndarray, sr: int = 44100) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # Soft tanh limiter to prevent harsh clipping
    limited = np.tanh(samples * 0.92) / 0.92
    clipped = np.clip(limited, -0.98, 0.98)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def format_srt_ts(sec: float) -> str:
    ms = int(round((sec % 1.0) * 1000))
    total_s = int(sec)
    s = total_s % 60
    m = (total_s // 60) % 60
    h = total_s // 3600
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def write_srt(timing: dict) -> None:
    FINAL_DIR.mkdir(parents=True, exist_ok=True)
    lines = []
    for idx, sc in enumerate(timing["scenes"], start=1):
        start_s = sc["vo_start"]
        end_s = sc["vo_start"] + sc["vo_dur"]
        lines.append(f"{idx}")
        lines.append(f"{format_srt_ts(start_s)} --> {format_srt_ts(end_s)}")
        lines.append(sc["text"])
        lines.append("")
    FINAL_SRT.write_text("\n".join(lines), encoding="utf-8")


def mix_audio(timing: dict) -> Path:
    sr = 44100
    total_dur = float(timing["total_duration"])
    n_total = int(total_dur * sr)

    music = load_wav_mono(Path(timing["music_wav"]))
    if len(music) < n_total:
        music = np.pad(music, (0, n_total - len(music)))
    else:
        music = music[:n_total]

    vo_track = np.zeros(n_total, dtype=np.float64)
    duck_mask = np.ones(n_total, dtype=np.float64)

    for sc in timing["scenes"]:
        vo = load_wav_mono(Path(sc["vo_wav"]))
        i0 = int(sc["vo_start"] * sr)
        i1 = min(n_total, i0 + len(vo))
        if i1 > i0:
            vo_track[i0:i1] += vo[: i1 - i0] * 1.05
            # Duck music to 0.36 during VO
            d0 = max(0, i0 - int(0.15 * sr))
            d1 = min(n_total, i1 + int(0.15 * sr))
            duck_mask[d0:d1] = 0.36

    # Smooth ducking envelope
    win = int(0.12 * sr)
    kernel = np.ones(win) / win
    duck_smooth = np.convolve(duck_mask, kernel, mode="same")
    duck_smooth = np.clip(duck_smooth, 0.34, 1.0)

    sfx_track = np.zeros(n_total, dtype=np.float64)

    def place_sfx(name: str, at_sec: float, gain: float = 0.45) -> None:
        p = SFX_DIR / f"{name}.wav"
        if not p.exists():
            return
        s = load_wav_mono(p)
        i0 = int(at_sec * sr)
        i1 = min(n_total, i0 + len(s))
        if i1 > i0 and i0 >= 0:
            sfx_track[i0:i1] += s[: i1 - i0] * gain

    sc_map = {sc["id"]: sc for sc in timing["scenes"]}
    place_sfx("pop", sc_map[1]["scene_start"] + 0.15, 0.45)
    place_sfx("whoosh", sc_map[1]["scene_start"] + 1.95, 0.45)
    place_sfx("tick", sc_map[2]["scene_start"] + 0.85, 0.35)
    place_sfx("tick", sc_map[2]["scene_start"] + 2.15, 0.35)
    place_sfx("tick", sc_map[2]["scene_start"] + 3.45, 0.35)
    place_sfx("scan", sc_map[3]["scene_start"] + 0.55, 0.40)
    place_sfx("tick", sc_map[4]["scene_start"] + 1.2, 0.30)
    place_sfx("tick", sc_map[4]["scene_start"] + 2.8, 0.30)
    place_sfx("bullseye", sc_map[5]["scene_start"] + 0.85, 0.42)
    place_sfx("bullseye", sc_map[5]["scene_start"] + 2.25, 0.42)
    place_sfx("bullseye", sc_map[5]["scene_start"] + 3.65, 0.42)
    place_sfx("resolve", sc_map[6]["scene_start"] + 0.3, 0.45)

    master = music * 0.38 * duck_smooth + vo_track + sfx_track
    save_wav_mono(MASTER_WAV, master, sr)
    return MASTER_WAV


def render_frame(base_bg: Image.Image, timing: dict, t_global: float) -> Image.Image:
    scenes = timing["scenes"]
    active = scenes[-1]
    for sc in scenes:
        if sc["scene_start"] <= t_global < sc["scene_end"]:
            active = sc
            break

    sid = active["id"]
    t_local = max(0.0, t_global - active["scene_start"])
    accent = SCENE_ACCENTS.get(sid, CYAN)

    canvas = base_bg.copy()
    draw_ambient_grid_and_particles(canvas, t_global, accent=accent)
    SCENE_RENDERERS[sid](canvas, t_local, active["scene_dur"])

    # Show caption during VO window (with 0.2s tail)
    if active["vo_start"] - 0.05 <= t_global <= active["vo_start"] + active["vo_dur"] + 0.25:
        draw_caption_bar(canvas, active["text"], accent=accent)

    return canvas


def run_preview(timing: dict) -> None:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    base_bg = create_base_background(WIDTH, HEIGHT)
    thumbs = []
    for sc in timing["scenes"]:
        mid_t = sc["scene_start"] + sc["scene_dur"] * 0.52
        frame = render_frame(base_bg, timing, mid_t)
        out = PREVIEW_DIR / f"scene_{sc['id']:02d}_preview.png"
        frame.save(out)
        thumbs.append(frame.resize((360, 640), Image.Resampling.LANCZOS))
        print(f"Saved preview: {out}")

    # 3x2 storyboard contact sheet
    sheet = Image.new("RGBA", (360 * 3 + 40 * 4, 640 * 2 + 40 * 3), (11, 16, 32, 255))
    for idx, th in enumerate(thumbs):
        r = idx // 3
        c = idx % 3
        x = 40 + c * (360 + 40)
        y = 40 + r * (640 + 40)
        sheet.alpha_composite(th, (x, y))
    sheet_path = PREVIEW_DIR / "storyboard_sheet.png"
    sheet.save(sheet_path)
    print(f"Saved storyboard contact sheet: {sheet_path}")


def run_final_render(timing: dict) -> None:
    FINAL_DIR.mkdir(parents=True, exist_ok=True)
    write_srt(timing)
    audio_path = mix_audio(timing)
    total_dur = float(timing["total_duration"])
    total_frames = int(round(total_dur * FPS))
    base_bg = create_base_background(WIDTH, HEIGHT)

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg,
        "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}",
        "-pix_fmt", "rgb24",
        "-r", str(FPS),
        "-i", "-",
        "-i", str(audio_path),
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
        "-shortest",
        str(FINAL_MP4),
    ]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    for f_idx in range(total_frames):
        t_global = f_idx / FPS
        frame = render_frame(base_bg, timing, t_global).convert("RGB")
        proc.stdin.write(frame.tobytes())
        if (f_idx + 1) % 150 == 0 or f_idx + 1 == total_frames:
            print(f"Rendered {f_idx + 1}/{total_frames} frames ({100 * (f_idx + 1) / total_frames:.0f}%)", flush=True)

    proc.stdin.close()
    stderr_out = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
    ret = proc.wait()
    if ret != 0:
        print(stderr_out)
        raise RuntimeError(f"FFmpeg failed with exit code {ret}")
    print(f"Exported final MP4: {FINAL_MP4}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true", help="Render scene preview keyframes & storyboard sheet only")
    args = parser.parse_args()

    timing = json.loads(TIMING_JSON.read_text(encoding="utf-8"))
    if args.preview:
        run_preview(timing)
    else:
        run_final_render(timing)


if __name__ == "__main__":
    main()
