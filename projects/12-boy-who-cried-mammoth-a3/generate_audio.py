"""
Generate dry deadpan English narration (edge-tts en-GB-RyanNeural) + primitive
tribal percussion & campfire ambience for Project 12: The Boy Who Cried Mammoth (A3).
"""
import asyncio
import json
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

VOICE = "en-GB-RyanNeural"
SR = 44100

LINES = [
    {
        "id": 1,
        "text": "Every village needs a lookout. Unfortunately, ours hired Pip — who was deeply bored.",
    },
    {
        "id": 2,
        "text": "\"MAMMOTH!\" he screamed. The tribe sprinted uphill with clubs, only to find Pip laughing.",
    },
    {
        "id": 3,
        "text": "The next day: \"MAMMOTH!\" Again, everyone ran. Again, zero mammoths. Just pure disappointment.",
    },
    {
        "id": 4,
        "text": "On day three, a real ten-ton mammoth showed up. Pip blew his horn as hard as he could.",
    },
    {
        "id": 5,
        "text": "The tribe didn't even blink. Moral of the story: nobody believes a liar — even when he's lunch.",
    },
]


async def synth_all():
    os.makedirs(VO_DIR, exist_ok=True)
    for item in LINES:
        mp3_path = os.path.join(VO_DIR, f"l{item['id']:02d}.mp3")
        wav_path = os.path.join(VO_DIR, f"l{item['id']:02d}.wav")
        comm = edge_tts.Communicate(item["text"], VOICE, rate="+2%", pitch="-4Hz")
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


def synth_percussion(total_dur: float, scene_starts: list) -> np.ndarray:
    n = int(round(total_dur * SR))
    rng = np.random.default_rng(303)
    mix = np.zeros(n, dtype=np.float32)

    # Low primitive frame-drum pulse every 0.65s (stops briefly at comedic beat in scene 5)
    t = 0.2
    while t < total_dur - 1.2:
        # Pause drum for deadpan beat at start of scene 5
        if scene_starts[4] <= t <= scene_starts[4] + 1.4:
            t += 0.65
            continue
        i0 = int(t * SR)
        dur = 0.22
        i1 = min(n, i0 + int(dur * SR))
        lt = np.arange(i1 - i0, dtype=np.float32) / SR
        freq = 92.0 * np.exp(-lt * 10.0) + 46.0
        hit = 0.16 * np.sin(2 * np.pi * freq * lt) * np.exp(-lt * 14.0)
        mix[i0:i1] += hit
        # Light wood-clack on off-beat
        t2 = t + 0.325
        j0 = int(t2 * SR)
        j1 = min(n, j0 + int(0.06 * SR))
        if j1 > j0:
            lt2 = np.arange(j1 - j0, dtype=np.float32) / SR
            clack = 0.05 * np.sin(2 * np.pi * 640.0 * lt2) * np.exp(-lt2 * 60.0)
            mix[j0:j1] += clack
        t += 0.65

    # Subtle warm wind / campfire crackle bed
    noise = rng.normal(0.0, 0.012, n).astype(np.float32)
    kernel = np.ones(35, dtype=np.float32) / 35.0
    mix += np.convolve(noise, kernel, mode="same")

    fade_n = int(0.5 * SR)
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
        lead = 0.45 if idx == 0 else 0.35
        tail = 1.25 if idx == len(LINES) - 1 else 0.70
        sc_start = round(cur, 3)
        vo_start = round(cur + lead, 3)
        sc_dur = round(lead + vo_dur + tail, 3)
        sc_end = round(sc_start + sc_dur, 3)
        scenes.append({
            "id": item["id"],
            "text": item["text"],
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
    amb = synth_percussion(total_dur, [s["scene_start"] for s in scenes])

    duck = np.ones(n_total, dtype=np.float32)
    vo_track = np.zeros(n_total, dtype=np.float32)
    for sc in scenes:
        vo = read_wav_mono(sc["vo_wav"])
        i0 = int(round(sc["vo_start"] * SR))
        i1 = min(n_total, i0 + len(vo))
        vo_track[i0:i1] += vo[: i1 - i0] * 0.94
        duck[max(0, i0 - 3000) : min(n_total, i1 + 3000)] = 0.48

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
