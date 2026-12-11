"""Generate smooth, cinematic Hindi VO with WordBoundary timestamps, drone music, and SFX."""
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
        "name": "awakening",
        "tts_text": "सुबह की पहली किरण के साथ, जब बाल हनुमान की आँख खुली... तो उन्हें एक अजीब सी भूख महसूस हुई।",
        "hinglish": "Subah ki pehli kiran ke saath, jab Baal Hanuman ki aankh khuli... toh unhe ek ajeeb si bhookh mehsoos hui.",
        "pad_after": 1.15,
    },
    {
        "id": 2,
        "name": "sun_fruit",
        "tts_text": "उनकी नज़र आसमान में चमकते सूरज पर पड़ी... और उन्हें लगा, यह कोई बड़ा सा मीठा फल है!",
        "hinglish": "Unki nazar aasmaan mein chamakte Suraj par padi... aur unhe laga, yeh koi bada sa meetha phal hai!",
        "pad_after": 1.10,
    },
    {
        "id": 3,
        "name": "leap",
        "tts_text": "फिर क्या था... बिना एक पल सोचे, पवनपुत्र ने सीधा आसमान की तरफ़ छलांग लगा दी!",
        "hinglish": "Phir kya tha... bina ek pal soche, Pawanputra ne seedha aasmaan ki taraf chhalaang laga di!",
        "pad_after": 1.05,
    },
    {
        "id": 4,
        "name": "swallow",
        "tts_text": "पलक झपकते ही, उन्होंने चमकते सूरज को एक फल की तरह अपने मुँह में रख लिया...",
        "hinglish": "Palak jhapakte hi, unhone chamakte Suraj ko ek phal ki tarah apne munh mein rakh liya...",
        "pad_after": 1.00,
    },
    {
        "id": 5,
        "name": "darkness",
        "tts_text": "और देखते ही देखते, पूरी दुनिया में घना अंधेरा छा गया!",
        "hinglish": "...aur dekhte hi dekhte, poori duniya mein ghana andhera chha gaya!",
        "pad_after": 1.25,
    },
    {
        "id": 6,
        "name": "finale",
        "tts_text": "यह कहानी याद दिलाती है कि सच्ची शक्ति और मासूमियत का कोई मुक़ाबला नहीं। ऐसी कहानियों के लिए फॉलो करें!",
        "hinglish": "Yeh kahani yaad dilati hai ki sachchi shakti aur masoomiyat ka koi muqabla nahi. Aisi kahaniyon ke liye follow karein!",
        "pad_after": 1.60,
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
    return 5.0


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
    # Temple bell
    t = np.linspace(0, 1.8, int(SAMPLE_RATE * 1.8), endpoint=False)
    bell = (
        0.24 * np.sin(2 * math.pi * 528.0 * t) * np.exp(-t * 2.3)
        + 0.14 * np.sin(2 * math.pi * 1056.0 * t) * np.exp(-t * 3.8)
    )
    save_wav(SFX_DIR / "bell.wav", bell)

    # Cinematic whoosh
    dur = 0.75
    t = np.linspace(0, dur, int(SAMPLE_RATE * dur), endpoint=False)
    rng = np.random.default_rng(19)
    smooth = np.convolve(rng.normal(0, 1, len(t)), np.ones(30) / 30.0, mode="same")
    save_wav(SFX_DIR / "whoosh.wav", 0.52 * smooth * (np.sin(math.pi * t / dur) ** 1.3))

    # Deep cinematic boom
    dur = 1.2
    t = np.linspace(0, dur, int(SAMPLE_RATE * dur), endpoint=False)
    boom = 0.48 * np.sin(2 * math.pi * (88 - 44 * t / dur) * t) * np.exp(-t * 3.2)
    save_wav(SFX_DIR / "boom.wav", boom)


def synth_music_bed(total_duration: float) -> Path:
    n = int(SAMPLE_RATE * total_duration)
    t = np.linspace(0, total_duration, n, endpoint=False)
    # Rich cinematic D-minor / D-major tanpura + warm orchestral pad
    drone = (
        0.10 * np.sin(2 * math.pi * 73.42 * t)
        + 0.08 * np.sin(2 * math.pi * 110.00 * t)
        + 0.07 * np.sin(2 * math.pi * 146.83 * t)
        + 0.04 * np.sin(2 * math.pi * 220.00 * t)
    )
    shimmer = 0.72 + 0.28 * np.sin(2 * math.pi * 0.18 * t)
    beat = 0.09 * np.sin(2 * math.pi * 73.42 * t) * np.exp(-(t % 0.65) * 7.0)
    bed = drone * shimmer + beat
    fi = int(SAMPLE_RATE * 1.0)
    fo = int(SAMPLE_RATE * 1.8)
    bed[:fi] *= np.linspace(0.0, 1.0, fi)
    bed[-fo:] *= np.linspace(1.0, 0.0, fo)
    out = AUDIO_DIR / "music_bed.wav"
    save_wav(out, bed * 0.6)
    return out


async def generate_vo() -> List[dict]:
    VO_DIR.mkdir(parents=True, exist_ok=True)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    timeline = []
    cursor = 0.55  # Smooth 0.55s cinematic opening before first word

    for sc in SCENES:
        mp3_path = VO_DIR / f"scene_{sc['id']:02d}_{sc['name']}.mp3"
        wav_path = VO_DIR / f"scene_{sc['id']:02d}_{sc['name']}.wav"

        comm = edge_tts.Communicate(sc["tts_text"], VOICE, rate="+0%")
        word_events = []
        with open(mp3_path, "wb") as f:
            async for chunk in comm.stream():
                if chunk["type"] == "audio":
                    f.write(chunk["data"])
                elif chunk["type"] == "WordBoundary":
                    word_events.append({"start": chunk["offset"] / 1e7, "dur": chunk["duration"] / 1e7})

        subprocess.run(
            [ffmpeg, "-y", "-i", str(mp3_path), "-ar", str(SAMPLE_RATE), "-ac", "1", str(wav_path)],
            capture_output=True,
            check=True,
        )
        vo_dur = get_duration_sec(wav_path)
        scene_start = 0.0 if sc["id"] == 1 else cursor - 0.35
        vo_start = cursor
        scene_dur = (vo_start - scene_start) + vo_dur + sc["pad_after"]
        scene_end = scene_start + scene_dur

        h_words = sc["hinglish"].split()
        t_min = word_events[0]["start"] if word_events else 0.05
        t_max = max(vo_dur, word_events[-1]["start"] + word_events[-1]["dur"]) if word_events else vo_dur - 0.05

        mapped_words = []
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
        cursor = scene_end + 0.35

    return timeline


def main() -> None:
    timeline = asyncio.run(generate_vo())
    total_dur = timeline[-1]["scene_end"]
    synth_sfx()
    music_path = synth_music_bed(total_dur)
    payload = {"total_duration": round(total_dur, 3), "music_wav": str(music_path), "scenes": timeline}
    TIMING_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Generated 3D cinematic audio timeline: total_duration={total_dur:.2f}s")
    for sc in timeline:
        print(f"  Scene {sc['id']} ({sc['name']}): {sc['scene_start']:.2f}s - {sc['scene_end']:.2f}s")


if __name__ == "__main__":
    main()
