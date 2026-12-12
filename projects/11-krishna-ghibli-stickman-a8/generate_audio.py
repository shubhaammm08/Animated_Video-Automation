"""
Generate serene Hindi narration (edge-tts) + gentle bansuri flute / tanpura / river
ambience for Project 11: Young Krishna & The Yamuna Flute (A8 Studio Ghibli Stickman).
"""
import asyncio
import json
import math
import os
import subprocess
import wave
import numpy as np
import edge_tts

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(BASE_DIR, "assets", "audio")
VO_DIR = os.path.join(AUDIO_DIR, "vo")
TIMING_PATH = os.path.join(AUDIO_DIR, "timing.json")
MASTER_WAV = os.path.join(AUDIO_DIR, "master_mix.wav")

VOICE = "hi-IN-SwaraNeural"
SR = 44100

LINES = [
    {
        "id": 1,
        "text": "चाँदनी रात में यमुना के किनारे, जब शांत हवा चलने लगी...",
        "en": "On a moonlit night by the Yamuna, as a gentle breeze began to blow...",
    },
    {
        "id": 2,
        "text": "तब कान्हा की मधुर बाँसुरी से पूरा वृंदावन गूँज उठा।",
        "en": "All of Vrindavan echoed with Krishna's sweet bamboo flute.",
    },
    {
        "id": 3,
        "text": "उनकी तान सुनकर वन के हिरण और बछड़े भी पास आ बैठे।",
        "en": "Hearing the melody, the forest deer and calves gathered close.",
    },
    {
        "id": 4,
        "text": "यमुना की लहरों पर झिलमिलाते दीये प्रेम का संदेश बन गए।",
        "en": "Glowing diyas on the Yamuna waves became a message of love.",
    },
    {
        "id": 5,
        "text": "जहाँ भक्ति और शांति है, वहीं कान्हा का वास है। राधे राधे!",
        "en": "Where there is devotion and peace, there dwells Krishna. Radhe Radhe!",
    },
]


async def synth_all():
    os.makedirs(VO_DIR, exist_ok=True)
    for item in LINES:
        mp3_path = os.path.join(VO_DIR, f"l{item['id']:02d}.mp3")
        wav_path = os.path.join(VO_DIR, f"l{item['id']:02d}.wav")
        comm = edge_tts.Communicate(item["text"], VOICE, rate="-6%", pitch="+0Hz")
        await comm.save(mp3_path)
        subprocess.run(
            ["ffmpeg", "-y", "-i", mp3_path, "-ar", str(SR), "-ac", "1", wav_path],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        item["vo_wav"] = wav_path


def read_wav_mono(path: str) -> np.ndarray:
    with wave.open(path, "rb") as wf:
        frames = wf.readframes(wf.getnframes())
    return np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0


def synth_ambience(total_dur: float) -> np.ndarray:
    n = int(round(total_dur * SR))
    t = np.arange(n, dtype=np.float32) / SR

    # Warm C4/G4 tanpura drone + soft bansuri-like harmonic swells
    drone = (
        0.10 * np.sin(2 * np.pi * 130.81 * t)
        + 0.06 * np.sin(2 * np.pi * 196.00 * t)
        + 0.04 * np.sin(2 * np.pi * 261.63 * t)
    )
    drone *= (0.85 + 0.15 * np.sin(2 * np.pi * 0.18 * t))

    # Gentle bansuri pentatonic notes (C5, D5, E5, G5, A5)
    notes = [
        (0.4, 2.8, 523.25),
        (3.4, 2.6, 587.33),
        (6.5, 3.2, 659.25),
        (10.0, 2.8, 783.99),
        (13.2, 3.0, 659.25),
        (16.8, 3.0, 587.33),
        (20.2, 3.2, 523.25),
        (23.8, 3.2, 880.00),
        (27.2, 3.5, 783.99),
        (30.8, 3.8, 523.25),
    ]
    flute = np.zeros(n, dtype=np.float32)
    for start, dur, freq in notes:
        if start >= total_dur:
            break
        i0 = int(start * SR)
        i1 = min(n, int((start + dur) * SR))
        lt = np.arange(i1 - i0, dtype=np.float32) / SR
        env = np.sin(np.pi * lt / max(0.1, dur)) ** 1.4
        vib = 1.0 + 0.004 * np.sin(2 * np.pi * 5.2 * lt)
        tone = (
            0.09 * np.sin(2 * np.pi * freq * vib * lt)
            + 0.02 * np.sin(2 * np.pi * 2.0 * freq * vib * lt)
        ) * env
        flute[i0:i1] += tone

    # Soft filtered river breeze noise
    rng = np.random.default_rng(108)
    noise = rng.normal(0.0, 0.015, n).astype(np.float32)
    kernel = np.ones(45, dtype=np.float32) / 45.0
    river = np.convolve(noise, kernel, mode="same")

    mix = drone + flute + river
    # Fade in/out
    fade_n = int(1.0 * SR)
    mix[:fade_n] *= np.linspace(0.0, 1.0, fade_n, dtype=np.float32)
    mix[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)
    return mix


def main() -> None:
    asyncio.run(synth_all())

    scenes = []
    cur = 0.0
    for idx, item in enumerate(LINES):
        vo = read_wav_mono(item["vo_wav"])
        vo_dur = len(vo) / SR
        lead = 0.65 if idx == 0 else 0.45
        tail = 1.45 if idx == len(LINES) - 1 else 0.85
        sc_start = round(cur, 3)
        vo_start = round(cur + lead, 3)
        sc_dur = round(lead + vo_dur + tail, 3)
        sc_end = round(sc_start + sc_dur, 3)
        scenes.append({
            "id": item["id"],
            "text": item["text"],
            "en": item["en"],
            "vo_wav": item["vo_wav"],
            "vo_start": vo_start,
            "vo_dur": round(vo_dur, 3),
            "scene_start": sc_start,
            "scene_end": sc_end,
            "scene_dur": sc_dur,
        })
        cur = sc_end

    total_dur = round(cur, 3)
    n_total = int(round(total_dur * SR))
    amb = synth_ambience(total_dur)

    # Duck ambience slightly during voiceover
    duck = np.ones(n_total, dtype=np.float32)
    vo_track = np.zeros(n_total, dtype=np.float32)
    for sc in scenes:
        vo = read_wav_mono(sc["vo_wav"])
        i0 = int(round(sc["vo_start"] * SR))
        i1 = min(n_total, i0 + len(vo))
        vo_track[i0:i1] += vo[: i1 - i0] * 0.92
        duck[max(0, i0 - 4000) : min(n_total, i1 + 4000)] = 0.45

    master = np.clip(vo_track + amb * duck, -0.95, 0.95)
    pcm = (master * 32767.0).astype(np.int16)
    with wave.open(MASTER_WAV, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    with open(TIMING_PATH, "w", encoding="utf-8") as f:
        json.dump({"total_duration": total_dur, "master_wav": MASTER_WAV, "scenes": scenes}, f, ensure_ascii=False, indent=2)

    print(f"Generated {MASTER_WAV} ({total_dur:.2f}s across {len(scenes)} scenes)")


if __name__ == "__main__":
    main()
