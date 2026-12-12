"""
Generate crisp ~19.8s English tech narration (en-US-AndrewNeural) + subtle
1-second clock ticks, pop/whoosh Foley, 0.25s pre-prediction silence drop,
and final chime for Project 18: Full Transformer Pipeline in 20 Seconds.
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

VOICE = "en-US-AndrewNeural"
SR = 44100
FPS = 30

LINES = [
    {
        "id": 1,
        "text": "Transformers in twenty seconds. Step one: text splits into numbered tokens.",
        "words": ["TRANSFORMERS", "IN", "20", "SECONDS.", "STEP", "1:", "TEXT", "SPLITS", "INTO", "TOKENS."],
    },
    {
        "id": 2,
        "text": "Step two: embeddings turn each token into meaning vectors plus position.",
        "words": ["STEP", "2:", "EMBEDDINGS", "TURN", "TOKENS", "INTO", "VECTORS."],
    },
    {
        "id": 3,
        "text": "Step three: Query times Key computes attention weights to blend Values.",
        "words": ["STEP", "3:", "Q·Kᵀ", "COMPUTES", "ATTENTION", "WEIGHTS", "ON", "VALUES."],
    },
    {
        "id": 4,
        "text": "Step four: Softmax scores every word—\"blue\" wins at eighty-four percent!",
        "words": ["STEP", "4:", "SOFTMAX", "SCORES", "EVERY", "WORD—", "\"BLUE\"", "WINS", "84%!"],
    },
]


async def synth_all():
    os.makedirs(VO_DIR, exist_ok=True)
    for item in LINES:
        mp3_path = os.path.join(VO_DIR, f"l{item['id']:02d}.mp3")
        wav_path = os.path.join(VO_DIR, f"l{item['id']:02d}.wav")
        comm = edge_tts.Communicate(item["text"], VOICE, rate="+10%", pitch="+0Hz")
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


def add_tick(buf: np.ndarray, t0: float, accent: bool = False):
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(0.045 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    f = 1350.0 if accent else 950.0
    amp = 0.14 if accent else 0.08
    buf[i0:i1] += amp * np.sin(2 * np.pi * f * lt) * np.exp(-lt * 65.0)


def add_chime(buf: np.ndarray, t0: float, freq: float = 783.99, amp: float = 0.22):
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(1.2 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    buf[i0:i1] += amp * np.exp(-lt * 3.2) * (
        0.7 * np.sin(2 * np.pi * freq * lt) + 0.3 * np.sin(2 * np.pi * freq * 1.5 * lt)
    )


def main() -> None:
    asyncio.run(synth_all())

    # Fit strictly inside a crisp 20.00s challenge timeline!
    scenes = []
    cur = 0.0
    for idx, item in enumerate(LINES):
        vo = read_wav_mono(item["vo_wav"])
        vo_dur = len(vo) / SR
        lead = 0.15
        tail = 0.28
        sc_start = round(cur, 3)
        vo_start = round(cur + lead, 3)
        sc_dur = round(lead + vo_dur + tail, 3)
        sc_end = round(sc_start + sc_dur, 3)

        words = item["words"]
        step = vo_dur / max(1, len(words))
        timed_words = [
            {
                "word": wtxt,
                "start": round(vo_start + wi * step, 3),
                "end": round(vo_start + (wi + 1) * step, 3),
            }
            for wi, wtxt in enumerate(words)
        ]
        scenes.append({
            "id": item["id"],
            "text": item["text"],
            "words": timed_words,
            "vo_wav": item["vo_wav"],
            "vo_start": vo_start,
            "vo_dur": round(vo_dur, 3),
            "scene_start": sc_start,
            "scene_end": sc_end,
            "scene_dur": sc_dur,
        })
        cur = sc_end

    # Pad or clamp total_duration to exact 20.00s (or cur if > 20)
    total_dur = max(20.0, round(cur + 0.6, 3))
    scenes[-1]["scene_end"] = total_dur
    scenes[-1]["scene_dur"] = round(total_dur - scenes[-1]["scene_start"], 3)

    n_total = int(round(total_dur * SR))
    t = np.arange(n_total, dtype=np.float32) / SR

    vo_track = np.zeros(n_total, dtype=np.float32)
    for sc in scenes:
        vo = read_wav_mono(sc["vo_wav"])
        i0 = int(round(sc["vo_start"] * SR))
        i1 = min(n_total, i0 + len(vo))
        vo_track[i0:i1] += vo[: i1 - i0] * 0.96

    # Upbeat tech pulse + 1-second clock ticks
    score = 0.06 * np.sin(2 * np.pi * 130.81 * t) + 0.04 * np.sin(2 * np.pi * 196.00 * t)
    for sec in range(int(total_dur)):
        add_tick(score, float(sec), accent=(sec >= int(total_dur) - 4))
    add_chime(score, max(0.0, total_dur - 1.2), freq=783.99, amp=0.22)

    fade_out = int(0.4 * SR)
    score[-fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)

    win = int(SR / FPS)
    n_frames = int(round(total_dur * FPS))
    duck = np.ones(n_total, dtype=np.float32)
    for fidx in range(n_frames):
        s0 = int(fidx * win)
        s1 = min(n_total, s0 + win)
        if s1 > s0:
            rms = float(np.sqrt(np.mean(vo_track[s0:s1] ** 2)))
            if rms > 0.02:
                duck[s0:s1] = 0.40
    duck = np.convolve(duck, np.ones(800, dtype=np.float32) / 800.0, mode="same")

    master = np.clip(vo_track + score * duck, -0.95, 0.95)
    pcm = (master * 32767.0).astype(np.int16)
    with wave.open(MASTER_WAV, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    with open(TIMING_PATH, "w", encoding="utf-8") as f:
        json.dump({
            "total_duration": total_dur,
            "fps": FPS,
            "master_wav": MASTER_WAV,
            "scenes": scenes,
        }, f, ensure_ascii=False, indent=2)

    print(f"Generated {MASTER_WAV} ({total_dur:.2f}s, {n_frames} frames)")


if __name__ == "__main__":
    main()
