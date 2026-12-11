"""Master renderer for Mythology Reel Project (preview + final 9:16 MP4)."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import wave
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "project-files"))

from paper_engine import (
    FPS,
    HEIGHT,
    WIDTH,
    create_felt_grain_overlay,
    draw_word_captions,
)
from scenes.all_scenes import SCENE_MAP

TIMING_JSON = ROOT / "assets" / "audio" / "timing.json"
SFX_DIR = ROOT / "assets" / "audio" / "sfx"
PREVIEW_DIR = ROOT / "renders" / "previews"
FINAL_DIR = ROOT / "renders" / "final"
MASTER_WAV = ROOT / "assets" / "audio" / "master_mix.wav"
FINAL_MP4 = FINAL_DIR / "baal-hanuman-mythology-9x16.mp4"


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
            duck_mask[max(0, i0 - int(0.12 * sr)) : min(n_total, i1 + int(0.12 * sr))] = 0.35

    win = int(0.10 * sr)
    duck_smooth = np.clip(np.convolve(duck_mask, np.ones(win) / win, mode="same"), 0.34, 1.0)

    sfx_track = np.zeros(n_total, dtype=np.float64)

    def place(name: str, at_s: float, gain: float = 0.45) -> None:
        p = SFX_DIR / f"{name}.wav"
        if not p.exists():
            return
        s = load_wav_mono(p)
        i0 = int(at_s * sr)
        i1 = min(n_total, i0 + len(s))
        if i1 > i0 and i0 >= 0:
            sfx_track[i0:i1] += s[: i1 - i0] * gain

    sc_map = {sc["id"]: sc for sc in timing["scenes"]}
    place("bell", sc_map[1]["scene_start"] + 0.1, 0.42)
    place("sparkle", sc_map[2]["scene_start"] + 0.3, 0.40)
    place("whoosh", sc_map[3]["scene_start"] + 0.2, 0.45)
    place("boom", sc_map[4]["scene_start"] + 0.7, 0.45)
    place("bell", sc_map[5]["scene_start"] + 0.2, 0.42)

    master = music * 0.36 * duck_smooth + vo_track + sfx_track
    save_wav_mono(MASTER_WAV, master, sr)
    return MASTER_WAV


def render_frame(grain: Image.Image, timing: dict, t_global: float) -> Image.Image:
    scenes = timing["scenes"]
    active = scenes[-1]
    for sc in scenes:
        if sc["scene_start"] <= t_global < sc["scene_end"]:
            active = sc
            break

    canvas = Image.new("RGBA", (WIDTH, HEIGHT), (18, 16, 38, 255))
    SCENE_MAP[active["id"]](canvas, max(0.0, t_global - active["scene_start"]), active["scene_dur"])
    canvas.alpha_composite(grain)
    draw_word_captions(canvas, active["words"], t_global)
    return canvas


def run_preview(timing: dict) -> None:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    grain = create_felt_grain_overlay(WIDTH, HEIGHT)
    thumbs = []
    for sc in timing["scenes"]:
        mid_t = sc["scene_start"] + sc["scene_dur"] * 0.48
        frame = render_frame(grain, timing, mid_t)
        out = PREVIEW_DIR / f"scene_{sc['id']:02d}_preview.png"
        frame.save(out)
        thumbs.append(frame.resize((360, 640), Image.Resampling.LANCZOS))
    sheet = Image.new("RGBA", (360 * 5 + 30 * 6, 640 + 60), (12, 10, 26, 255))
    for i, th in enumerate(thumbs):
        sheet.alpha_composite(th, (30 + i * (360 + 30), 30))
    sheet_path = PREVIEW_DIR / "storyboard_sheet.png"
    sheet.save(sheet_path)
    print(f"Saved storyboard sheet: {sheet_path}")


def run_final_render(timing: dict) -> None:
    FINAL_DIR.mkdir(parents=True, exist_ok=True)
    audio_path = mix_audio(timing)
    total_frames = int(round(float(timing["total_duration"]) * FPS))
    grain = create_felt_grain_overlay(WIDTH, HEIGHT)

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
    with open(log_path, "w", encoding="utf-8") as log_f:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=log_f)
        assert proc.stdin is not None
        for f_idx in range(total_frames):
            frame = render_frame(grain, timing, f_idx / FPS).convert("RGB")
            proc.stdin.write(frame.tobytes())
            if (f_idx + 1) % 150 == 0 or f_idx + 1 == total_frames:
                print(f"Rendered {f_idx + 1}/{total_frames} frames", flush=True)
        proc.stdin.close()
        ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg failed (exit {ret}). See {log_path}")
    print(f"Exported final MP4: {FINAL_MP4}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    timing = json.loads(TIMING_JSON.read_text(encoding="utf-8"))
    if args.preview:
        run_preview(timing)
    else:
        run_final_render(timing)


if __name__ == "__main__":
    main()
