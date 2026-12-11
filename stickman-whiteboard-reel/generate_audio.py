"""Generate B9 Whiteboard English VO (en-US-BrianNeural), light pizzicato bed, and soft tap SFX."""
from __future__ import annotations

import asyncio
import json
import math
import subprocess
import wave
from pathlib import Path

import edge_tts
import imageio_ffmpeg
import numpy as np

ROOT = Path(__file__).resolve().parent
AUDIO_DIR = ROOT / "assets" / "audio"
VO_DIR = AUDIO_DIR / "vo"
SFX_DIR = AUDIO_DIR / "sfx"
TIMING_JSON = AUDIO_DIR / "timing.json"

SAMPLE_RATE = 44100
VOICE = "en-US-BrianNeural"

SCENES = [
    {
        "id": 1,
        "name": "hook",
        "text": "Ever stare at a big task... and suddenly clean your entire room instead?",
        "captions": [
            (0.0, 0.48, "Ever stare at a big task..."),
            (0.48, 1.0, "and suddenly clean your entire room instead?"),
        ],
        "pad_after": 0.7,
    },
    {
        "id": 2,
        "name": "why",
        "text": "Your brain isn't lazy. It just sees that giant task as a threat, and hits the panic button.",
        "captions": [
            (0.0, 0.38, "Your brain isn't lazy."),
            (0.38, 1.0, "It sees that giant task as a threat."),
        ],
        "pad_after": 0.7,
    },
    {
        "id": 3,
        "name": "fix_drag",
        "text": "The fix? Shrink it down. Take just the first two-minute step, and drag it right onto your desk.",
        "captions": [
            (0.0, 0.35, "The fix? Shrink it down."),
            (0.35, 1.0, "Drag just the first two-minute step to your desk."),
        ],
        "pad_after": 0.8,
    },
    {
        "id": 4,
        "name": "payoff",
        "text": "Once you start, momentum takes over. Two minutes beats zero every single time.",
        "captions": [
            (0.0, 0.5, "Once you start, momentum takes over."),
            (0.5, 1.0, "Two minutes beats zero every time."),
        ],
        "pad_after": 1.1,
    },
]


def get_dur(path: Path) -> float:
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    res = subprocess.run([ff, "-i", str(path)], capture_output=True, text=True, check=False)
    for line in res.stderr.splitlines():
        if "Duration:" in line:
            part = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = part.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 4.5


def save_wav(path: Path, samples: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = (np.clip(samples, -0.98, 0.98) * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm.tobytes())


def synth_sfx_and_music(total_dur: float) -> Path:
    SFX_DIR.mkdir(parents=True, exist_ok=True)
    # Soft tap
    t = np.linspace(0, 0.06, int(SAMPLE_RATE * 0.06), endpoint=False)
    save_wav(SFX_DIR / "tap.wav", 0.30 * np.sin(2 * math.pi * 620 * t) * np.exp(-t * 65))
    # Soft pop (drag release / check)
    t = np.linspace(0, 0.12, int(SAMPLE_RATE * 0.12), endpoint=False)
    save_wav(SFX_DIR / "pop.wav", 0.35 * np.sin(2 * math.pi * (400 + 380 * t / 0.12) * t) * np.exp(-t * 24))

    # Light playful marimba/pizzicato bed
    n = int(SAMPLE_RATE * total_dur)
    t = np.linspace(0, total_dur, n, endpoint=False)
    notes = [261.63, 329.63, 392.00, 329.63, 293.66, 349.23, 440.00, 349.23]
    bed = np.zeros(n, dtype=np.float64)
    step = 0.375
    for idx in range(int(total_dur / step)):
        i0 = int(idx * step * SAMPLE_RATE)
        i1 = min(n, i0 + int(0.32 * SAMPLE_RATE))
        lt = np.linspace(0, (i1 - i0) / SAMPLE_RATE, i1 - i0, endpoint=False)
        f = notes[idx % len(notes)]
        bed[i0:i1] += 0.14 * np.sin(2 * math.pi * f * lt) * np.exp(-lt * 10.0)
        if idx % 4 == 0:
            bed[i0:i1] += 0.09 * np.sin(2 * math.pi * (f * 0.5) * lt) * np.exp(-lt * 7.0)
    fi, fo = int(SAMPLE_RATE * 0.5), int(SAMPLE_RATE * 1.0)
    bed[:fi] *= np.linspace(0, 1, fi)
    bed[-fo:] *= np.linspace(1, 0, fo)
    mpath = AUDIO_DIR / "music_bed.wav"
    save_wav(mpath, bed)
    return mpath


async def run() -> None:
    VO_DIR.mkdir(parents=True, exist_ok=True)
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    timeline = []
    cursor = 0.35
    for sc in SCENES:
        mp3 = VO_DIR / f"s{sc['id']:02d}.mp3"
        wav = VO_DIR / f"s{sc['id']:02d}.wav"
        await edge_tts.Communicate(sc["text"], VOICE, rate="+2%").save(str(mp3))
        subprocess.run([ff, "-y", "-i", str(mp3), "-ar", str(SAMPLE_RATE), "-ac", "1", str(wav)], capture_output=True, check=True)
        vd = get_dur(wav)
        s_start = 0.0 if sc["id"] == 1 else cursor - 0.2
        v_start = cursor
        s_dur = (v_start - s_start) + vd + sc["pad_after"]
        s_end = s_start + s_dur
        caps = [
            {
                "start": round(v_start + f0 * vd, 3),
                "end": round(v_start + f1 * vd + 0.15, 3),
                "text": txt,
            }
            for f0, f1, txt in sc["captions"]
        ]
        timeline.append(
            {
                "id": sc["id"],
                "name": sc["name"],
                "vo_wav": str(wav),
                "vo_start": round(v_start, 3),
                "vo_dur": round(vd, 3),
                "scene_start": round(s_start, 3),
                "scene_end": round(s_end, 3),
                "scene_dur": round(s_dur, 3),
                "captions": caps,
            }
        )
        cursor = s_end + 0.2

    total = round(timeline[-1]["scene_end"], 3)
    mpath = synth_sfx_and_music(total)
    TIMING_JSON.write_text(json.dumps({"total_duration": total, "music_wav": str(mpath), "scenes": timeline}, indent=2), encoding="utf-8")
    print(f"Generated B9 audio timeline: {total}s")


if __name__ == "__main__":
    asyncio.run(run())
