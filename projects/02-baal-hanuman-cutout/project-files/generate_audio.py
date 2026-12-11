"""Generate Hindi neural VO with WordBoundary timestamps, cinematic drone/music bed, and SFX."""
from __future__ import annotations

import asyncio
import json
import math
import subprocess
import wave
from pathlib import Path
from typing import List

import edge_tts
import imageio_ffmpeg
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
AUDIO_DIR = ROOT / "assets" / "audio"
VO_DIR = AUDIO_DIR / "vo"
SFX_DIR = AUDIO_DIR / "sfx"
TIMING_JSON = AUDIO_DIR / "timing.json"

SAMPLE_RATE = 44100
VOICE = "hi-IN-MadhurNeural"

SCENES = [
    {
        "id": 1,
        "name": "hook",
        "tts_text": "एक दिन सुबह, जब बाल हनुमान को ज़ोरदार भूख लगी...",
        "hinglish": "Ek din subah, jab Baal Hanuman ko zordaar bhookh lagi...",
        "pad_after": 0.65,
    },
    {
        "id": 2,
        "name": "sun_fruit",
        "tts_text": "तो उन्होंने आसमान में चमकते हुए सूरज को एक मीठा फल समझ लिया!",
        "hinglish": "toh unhone aasmaan mein chamakte hue Suraj ko ek meetha phal samajh liya!",
        "pad_after": 0.6,
    },
    {
        "id": 3,
        "name": "leap",
        "tts_text": "और बिना सोचे, वो सीधे आसमान की तरफ़ छलांग लगाकर उड़ चले!",
        "hinglish": "Aur bina soche, woh seedhe aasmaan ki taraf chhalaang laga kar ud chale!",
        "pad_after": 0.6,
    },
    {
        "id": 4,
        "name": "darkness",
        "tts_text": "जैसे ही उन्होंने सूरज को अपने मुँह में रखा, पूरी दुनिया में घना अंधेरा छा गया!",
        "hinglish": "Jaise hi unhone Suraj ko apne munh mein rakha, poori duniya mein ghana andhera chha gaya!",
        "pad_after": 0.65,
    },
    {
        "id": 5,
        "name": "cta",
        "tts_text": "इसलिए कहते हैं, सच्ची शक्ति और मासूमियत का कोई मुक़ाबला नहीं! ऐसी कहानियों के लिए फॉलो करें!",
        "hinglish": "Isliye kehte hain, sachchi shakti aur masoomiyat ka koi muqabla nahi! Aisi kahaniyon ke liye follow karein!",
        "pad_after": 1.2,
    },
]


def get_duration_sec(path: Path) -> float:
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    res = subprocess.run([ffmpeg, "-i", str(path)], capture_output=True, text=True, check=False)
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

    # Temple bell chime
    t = np.linspace(0, 1.4, int(SAMPLE_RATE * 1.4), endpoint=False)
    bell = (
        0.26 * np.sin(2 * math.pi * 528.0 * t) * np.exp(-t * 2.8)
        + 0.14 * np.sin(2 * math.pi * 1056.0 * t) * np.exp(-t * 4.5)
        + 0.08 * np.sin(2 * math.pi * 1584.0 * t) * np.exp(-t * 6.5)
    )
    save_wav(SFX_DIR / "bell.wav", bell)

    # Whoosh (leap into sky)
    dur = 0.55
    t = np.linspace(0, dur, int(SAMPLE_RATE * dur), endpoint=False)
    rng = np.random.default_rng(7)
    noise = rng.normal(0, 1, len(t))
    smooth = np.convolve(noise, np.ones(24) / 24.0, mode="same")
    whoosh = 0.5 * smooth * (np.sin(math.pi * t / dur) ** 1.3)
    save_wav(SFX_DIR / "whoosh.wav", whoosh)

    # Deep rumble / eclipse boom
    dur = 0.9
    t = np.linspace(0, dur, int(SAMPLE_RATE * dur), endpoint=False)
    boom = (0.45 * np.sin(2 * math.pi * (95 - 50 * t / dur) * t)) * np.exp(-t * 3.8)
    save_wav(SFX_DIR / "boom.wav", boom)

    # Sparkle / shimmer
    t = np.linspace(0, 0.6, int(SAMPLE_RATE * 0.6), endpoint=False)
    sparkle = (
        0.20 * np.sin(2 * math.pi * 784.0 * t)
        + 0.18 * np.sin(2 * math.pi * 1174.66 * t)
        + 0.15 * np.sin(2 * math.pi * 1567.98 * t)
    ) * np.exp(-t * 5.0)
    save_wav(SFX_DIR / "sparkle.wav", sparkle)


def synth_music_bed(total_duration: float) -> Path:
    """Synthesize a mystical Indian-inspired tanpura drone + soft rhythmic pulse."""
    n = int(SAMPLE_RATE * total_duration)
    t = np.linspace(0, total_duration, n, endpoint=False)
    # Tanpura-like Sa-Pa-Sa drone in D (D2=73.42, A2=110.0, D3=146.83, F#3=185.0, A3=220.0)
    drone = (
        0.11 * np.sin(2 * math.pi * 73.42 * t)
        + 0.08 * np.sin(2 * math.pi * 110.00 * t)
        + 0.07 * np.sin(2 * math.pi * 146.83 * t)
        + 0.04 * np.sin(2 * math.pi * 220.00 * t)
    )
    # Slow breathing shimmer
    shimmer = 0.75 + 0.25 * np.sin(2 * math.pi * 0.25 * t)
    # Soft rhythmic pulse (every 0.5s)
    beat_phase = t % 0.5
    pulse = 0.10 * np.sin(2 * math.pi * 73.42 * t) * np.exp(-beat_phase * 8.0)

    bed = drone * shimmer + pulse
    fi = int(SAMPLE_RATE * 0.8)
    fo = int(SAMPLE_RATE * 1.4)
    bed[:fi] *= np.linspace(0.0, 1.0, fi)
    bed[-fo:] *= np.linspace(1.0, 0.0, fo)

    out_path = AUDIO_DIR / "music_bed.wav"
    save_wav(out_path, bed * 0.6)
    return out_path


async def generate_vo() -> List[dict]:
    VO_DIR.mkdir(parents=True, exist_ok=True)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    timeline = []
    cursor = 0.3

    for sc in SCENES:
        mp3_path = VO_DIR / f"scene_{sc['id']:02d}_{sc['name']}.mp3"
        wav_path = VO_DIR / f"scene_{sc['id']:02d}_{sc['name']}.wav"

        comm = edge_tts.Communicate(sc["tts_text"], VOICE, rate="+6%")
        word_events = []
        with open(mp3_path, "wb") as f:
            async for chunk in comm.stream():
                if chunk["type"] == "audio":
                    f.write(chunk["data"])
                elif chunk["type"] == "WordBoundary":
                    # offset/duration in 100-nanosecond ticks
                    word_events.append(
                        {
                            "start": chunk["offset"] / 1e7,
                            "dur": chunk["duration"] / 1e7,
                            "text": chunk["text"],
                        }
                    )

        subprocess.run(
            [ffmpeg, "-y", "-i", str(mp3_path), "-ar", str(SAMPLE_RATE), "-ac", "1", str(wav_path)],
            capture_output=True,
            check=True,
        )
        vo_dur = get_duration_sec(wav_path)
        scene_start = 0.0 if sc["id"] == 1 else cursor - 0.2
        vo_start = cursor
        scene_dur = (vo_start - scene_start) + vo_dur + sc["pad_after"]
        scene_end = scene_start + scene_dur

        # Map Hinglish display words evenly/proportionally across VO duration
        h_words = sc["hinglish"].split()
        mapped_words = []
        if word_events and len(word_events) >= 2:
            t_min = word_events[0]["start"]
            t_max = max(vo_dur, word_events[-1]["start"] + word_events[-1]["dur"])
        else:
            t_min, t_max = 0.05, vo_dur - 0.05

        for wi, w in enumerate(h_words):
            w_s = vo_start + t_min + (wi / max(1, len(h_words))) * (t_max - t_min)
            w_e = vo_start + t_min + ((wi + 1) / max(1, len(h_words))) * (t_max - t_min)
            mapped_words.append({"word": w, "start": round(w_s, 3), "end": round(w_e, 3)})

        timeline.append(
            {
                "id": sc["id"],
                "name": sc["name"],
                "hinglish": sc["hinglish"],
                "words": mapped_words,
                "vo_wav": str(wav_path),
                "vo_start": round(vo_start, 3),
                "vo_dur": round(vo_dur, 3),
                "scene_start": round(scene_start, 3),
                "scene_end": round(scene_end, 3),
                "scene_dur": round(scene_dur, 3),
            }
        )
        cursor = scene_end + 0.2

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
    print(f"Generated mythology audio timeline: total_duration={total_dur:.2f}s")
    for sc in timeline:
        print(f"  Scene {sc['id']} ({sc['name']}): {sc['scene_start']:.2f}s - {sc['scene_end']:.2f}s ({len(sc['words'])} words)")


if __name__ == "__main__":
    main()
