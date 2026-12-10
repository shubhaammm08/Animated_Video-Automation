"""Generate per-scene neural voiceover, procedural music bed, and synced SFX."""
from __future__ import annotations

import asyncio
import json
import math
import subprocess
import wave
from pathlib import Path
from typing import List, Tuple

import edge_tts
import imageio_ffmpeg
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
AUDIO_DIR = ROOT / "assets" / "audio"
VO_DIR = AUDIO_DIR / "vo"
SFX_DIR = AUDIO_DIR / "sfx"
TIMING_JSON = AUDIO_DIR / "timing.json"

SAMPLE_RATE = 44100
VOICE = "en-US-AriaNeural"

SCENES = [
    {
        "id": 1,
        "name": "hook",
        "text": "Ever wonder how an AI goes from clueless... to genius?",
        "pad_after": 0.9,
    },
    {
        "id": 2,
        "name": "guess",
        "text": "At first, a neural network is just guessing randomly, like throwing darts blindfolded.",
        "pad_after": 0.7,
    },
    {
        "id": 3,
        "name": "error",
        "text": "Every miss creates an error signal. The AI measures the exact distance from the right answer.",
        "pad_after": 0.7,
    },
    {
        "id": 4,
        "name": "backprop",
        "text": "Then comes backpropagation. It tweaks millions of tiny connections, turning down bad paths and boosting good ones.",
        "pad_after": 0.7,
    },
    {
        "id": 5,
        "name": "loop",
        "text": "Repeat that loop a million times, and random guesses transform into sharp intelligence.",
        "pad_after": 0.8,
    },
    {
        "id": 6,
        "name": "cta",
        "text": "Guess. Measure. Adjust. That's how AI learns. Follow for more!",
        "pad_after": 1.3,
    },
]


def get_duration_sec(path: Path) -> float:
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    res = subprocess.run(
        [ffmpeg, "-i", str(path)],
        capture_output=True,
        text=True,
        check=False,
    )
    for line in res.stderr.splitlines():
        if "Duration:" in line:
            part = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = part.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 4.0


def save_wav(path: Path, samples: np.ndarray, sr: int = SAMPLE_RATE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    clipped = np.clip(samples, -0.98, 0.98)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def synth_sfx() -> None:
    SFX_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Pop (bouncy upward sine sweep)
    t = np.linspace(0, 0.14, int(SAMPLE_RATE * 0.14), endpoint=False)
    freq = 260 + 520 * (t / 0.14) ** 0.7
    env = np.sin(math.pi * t / 0.14) ** 0.6
    pop = 0.45 * np.sin(2 * math.pi * np.cumsum(freq) / SAMPLE_RATE) * env
    save_wav(SFX_DIR / "pop.wav", pop)

    # 2. Whoosh (filtered noise sweep)
    dur = 0.45
    t = np.linspace(0, dur, int(SAMPLE_RATE * dur), endpoint=False)
    rng = np.random.default_rng(42)
    noise = rng.normal(0, 1, len(t))
    # Simple moving average lowpass + envelope
    kernel = np.ones(28) / 28.0
    smooth = np.convolve(noise, kernel, mode="same")
    env = np.sin(math.pi * t / dur) ** 1.4
    whoosh = 0.45 * smooth * env
    save_wav(SFX_DIR / "whoosh.wav", whoosh)

    # 3. Tick / dart throw
    t = np.linspace(0, 0.08, int(SAMPLE_RATE * 0.08), endpoint=False)
    tick = 0.35 * np.sin(2 * math.pi * 880 * t) * np.exp(-t * 48)
    save_wav(SFX_DIR / "tick.wav", tick)

    # 4. Scan / error chime
    t = np.linspace(0, 0.45, int(SAMPLE_RATE * 0.45), endpoint=False)
    scan = (
        0.25 * np.sin(2 * math.pi * 523.25 * t)
        + 0.18 * np.sin(2 * math.pi * 659.25 * t)
    ) * np.exp(-t * 6.5)
    save_wav(SFX_DIR / "scan.wav", scan)

    # 5. Bullseye chime (bright triad)
    t = np.linspace(0, 0.65, int(SAMPLE_RATE * 0.65), endpoint=False)
    bullseye = (
        0.24 * np.sin(2 * math.pi * 587.33 * t)
        + 0.22 * np.sin(2 * math.pi * 880.00 * t)
        + 0.20 * np.sin(2 * math.pi * 1174.66 * t)
    ) * np.exp(-t * 4.8)
    save_wav(SFX_DIR / "bullseye.wav", bullseye)

    # 6. Resolve chord (warm outro)
    t = np.linspace(0, 1.4, int(SAMPLE_RATE * 1.4), endpoint=False)
    resolve = (
        0.20 * np.sin(2 * math.pi * 261.63 * t)
        + 0.18 * np.sin(2 * math.pi * 329.63 * t)
        + 0.16 * np.sin(2 * math.pi * 392.00 * t)
        + 0.14 * np.sin(2 * math.pi * 493.88 * t)
    ) * np.minimum(1.0, t / 0.08) * np.exp(-t * 2.2)
    save_wav(SFX_DIR / "resolve.wav", resolve)


def synth_music_bed(total_duration: float) -> Path:
    """Synthesize a warm ambient electronic music bed matching total_duration."""
    n = int(SAMPLE_RATE * total_duration)
    t = np.linspace(0, total_duration, n, endpoint=False)
    bed = np.zeros(n, dtype=np.float64)

    # 4-chord progression (Am7 -> Fmaj7 -> Cmaj7 -> G6), 2.5s per chord = 10s loop
    chords = [
        [220.00, 261.63, 329.63, 392.00],  # Am7
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [130.81, 196.00, 246.94, 329.63],  # Cmaj7
        [196.00, 246.94, 293.66, 329.63],  # G6
    ]
    chord_dur = 2.5
    loop_dur = chord_dur * len(chords)

    # Warm pad + gentle pulse
    for idx in range(int(math.ceil(total_duration / chord_dur))):
        c_start = idx * chord_dur
        c_end = min(total_duration, (idx + 1) * chord_dur)
        i0 = int(c_start * SAMPLE_RATE)
        i1 = int(c_end * SAMPLE_RATE)
        if i1 <= i0:
            continue
        lt = t[i0:i1] - c_start
        dur = c_end - c_start
        env = np.minimum(1.0, lt / 0.25) * np.minimum(1.0, (dur - lt) / 0.25)
        freqs = chords[idx % len(chords)]

        pad = np.zeros_like(lt)
        for f in freqs:
            pad += 0.085 * np.sin(2 * math.pi * f * lt)
            pad += 0.025 * np.sin(2 * math.pi * (f * 2.0) * lt)
        # Subtle sub-bass pulse at 120 BPM (every 0.5s)
        pulse = 0.07 * np.sin(2 * math.pi * (freqs[0] * 0.5) * lt) * (
            0.5 + 0.5 * np.cos(2 * math.pi * 2.0 * lt)
        )
        # Soft high pluck every 0.5s
        pluck_phase = lt % 0.5
        arp_note = freqs[int((lt[0] * 2) % len(freqs))] * 2.0
        pluck = 0.05 * np.sin(2 * math.pi * arp_note * lt) * np.exp(-pluck_phase * 11.0)

        bed[i0:i1] += (pad + pulse + pluck) * env

    # Master fade in/out
    fade_in = int(SAMPLE_RATE * 0.8)
    fade_out = int(SAMPLE_RATE * 1.5)
    bed[:fade_in] *= np.linspace(0.0, 1.0, fade_in)
    bed[-fade_out:] *= np.linspace(1.0, 0.0, fade_out)

    out_path = AUDIO_DIR / "music_bed.wav"
    save_wav(out_path, bed * 0.65)
    return out_path


async def generate_vo() -> List[dict]:
    VO_DIR.mkdir(parents=True, exist_ok=True)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    timeline = []
    cursor = 0.35  # 0.35s lead-in before first word

    for sc in SCENES:
        mp3_path = VO_DIR / f"scene_{sc['id']:02d}_{sc['name']}.mp3"
        wav_path = VO_DIR / f"scene_{sc['id']:02d}_{sc['name']}.wav"
        comm = edge_tts.Communicate(sc["text"], VOICE, rate="+4%")
        await comm.save(str(mp3_path))
        subprocess.run(
            [ffmpeg, "-y", "-i", str(mp3_path), "-ar", str(SAMPLE_RATE), "-ac", "1", str(wav_path)],
            capture_output=True,
            check=True,
        )
        vo_dur = get_duration_sec(wav_path)
        scene_start = 0.0 if sc["id"] == 1 else cursor - 0.25
        vo_start = cursor
        scene_dur = (vo_start - scene_start) + vo_dur + sc["pad_after"]
        scene_end = scene_start + scene_dur
        timeline.append(
            {
                "id": sc["id"],
                "name": sc["name"],
                "text": sc["text"],
                "vo_wav": str(wav_path),
                "vo_start": round(vo_start, 3),
                "vo_dur": round(vo_dur, 3),
                "scene_start": round(scene_start, 3),
                "scene_end": round(scene_end, 3),
                "scene_dur": round(scene_dur, 3),
            }
        )
        cursor = scene_end + 0.25

    return timeline


def main() -> None:
    timeline = asyncio.run(generate_vo())
    total_dur = timeline[-1]["scene_end"]
    synth_sfx()
    music_path = synth_music_bed(total_dur)

    payload = {
        "total_duration": round(total_dur, 3),
        "music_wav": str(music_path),
        "scenes": timeline,
    }
    TIMING_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Generated audio timeline: total_duration={total_dur:.2f}s -> {TIMING_JSON}")
    for sc in timeline:
        print(f"  Scene {sc['id']} ({sc['name']}): {sc['scene_start']:.2f}s - {sc['scene_end']:.2f}s (VO {sc['vo_dur']:.2f}s)")


if __name__ == "__main__":
    main()
