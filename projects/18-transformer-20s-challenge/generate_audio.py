"""
Upgraded ~29s Interactive Teacher Audio for Full Transformer Pipeline:
- Energetic Teacher VO (en-US-AndrewNeural) + 3-second Viewer Quiz ("Guess A, B, or C!")
- Sub-bass booms, whooshes, 3..2..1 quiz ticks, 0.28s silence drop before reveal
- Exports 30fps lip_sync_rms so the on-screen Teacher lip-syncs to every word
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
        "text": "ChatGPT predicts your next word in milliseconds! Let's trace how—stay sharp!",
        "words": ["CHATGPT", "PREDICTS", "YOUR", "NEXT", "WORD", "IN", "MILLISECONDS!", "WATCH!"],
    },
    {
        "id": 2,
        "text": "Step one: text shatters into numbered tokens, then morphs into meaning vectors.",
        "words": ["STEP", "1:", "TEXT", "SPLITS", "INTO", "TOKENS", "->", "VECTORS."],
    },
    {
        "id": 3,
        "text": "Step two: Query times Key fires attention beams across every word at once!",
        "words": ["STEP", "2:", "Q·K^T", "FIRES", "ATTENTION", "BEAMS", "EVERYWHERE!"],
    },
    {
        "id": 4,
        "text": "Now YOUR turn! The sky is... what? Comment A, B, or C in three, two, one!",
        "words": ["YOUR", "TURN!", "COMMENT", "A,", "B,", "OR", "C", "IN", "3...", "2...", "1!"],
    },
    {
        "id": 5,
        "text": "Time's up! Softmax scores the universe—and A, \"BLUE\", wins at 84 percent!",
        "words": ["TIME'S", "UP!", "SOFTMAX", "PICKS", "A:", "\"BLUE\"", "AT", "84%!"],
    },
]


async def synth_all():
    os.makedirs(VO_DIR, exist_ok=True)
    for item in LINES:
        mp3_path = os.path.join(VO_DIR, f"l{item['id']:02d}.mp3")
        wav_path = os.path.join(VO_DIR, f"l{item['id']:02d}.wav")
        comm = edge_tts.Communicate(item["text"], VOICE, rate="+8%", pitch="+1Hz")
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


def add_boom(buf: np.ndarray, t0: float, amp: float = 0.45):
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(0.60 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    f = 95.0 * np.exp(-lt * 6.5) + 36.0
    buf[i0:i1] += amp * np.sin(2 * np.pi * f * lt) * np.exp(-lt * 4.5)


def add_whoosh(buf: np.ndarray, t0: float, dur: float = 0.35, amp: float = 0.22, seed: int = 1):
    rng = np.random.default_rng(seed)
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), int((t0 + dur) * SR))
    if i1 <= i0:
        return
    lt = np.linspace(0.0, 1.0, i1 - i0, dtype=np.float32)
    env = np.maximum(0.0, np.sin(np.pi * lt)) ** 1.6
    noise = np.convolve(rng.normal(0.0, 1.0, i1 - i0).astype(np.float32), np.ones(12) / 12.0, mode="same")
    buf[i0:i1] += amp * env * noise


def add_tick(buf: np.ndarray, t0: float, accent: bool = False):
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(0.05 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    f = 1600.0 if accent else 1020.0
    buf[i0:i1] += (0.20 if accent else 0.08) * np.sin(2 * np.pi * f * lt) * np.exp(-lt * 65.0)


def add_chime(buf: np.ndarray, t0: float, freq: float = 880.0, amp: float = 0.24):
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(1.1 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    buf[i0:i1] += amp * np.exp(-lt * 3.2) * (
        0.7 * np.sin(2 * np.pi * freq * lt) + 0.3 * np.sin(2 * np.pi * freq * 1.5 * lt)
    )


def main() -> None:
    asyncio.run(synth_all())

    scenes = []
    cur = 0.0
    for idx, item in enumerate(LINES):
        vo = read_wav_mono(item["vo_wav"])
        vo_dur = len(vo) / SR
        lead = 0.14 if idx == 0 else (0.38 if idx == 4 else 0.20)
        # Extra 1.4s pause at end of Scene 4 so viewers have time to think in 3..2..1!
        tail = 1.40 if idx == 3 else (0.90 if idx == 4 else 0.30)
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

    total_dur = round(cur, 3)
    n_total = int(round(total_dur * SR))
    t = np.arange(n_total, dtype=np.float32) / SR

    vo_track = np.zeros(n_total, dtype=np.float32)
    for sc in scenes:
        vo = read_wav_mono(sc["vo_wav"])
        i0 = int(round(sc["vo_start"] * SR))
        i1 = min(n_total, i0 + len(vo))
        vo_track[i0:i1] += vo[: i1 - i0] * 0.96

    sil_start = scenes[4]["scene_start"] - 0.30
    hit5_t = scenes[4]["scene_start"] + 0.04

    score = 0.08 * np.sin(2 * np.pi * 110.0 * t)
    arp = [220.0, 277.18, 329.63, 440.0]
    ct = 0.0
    ai = 0
    while ct < total_dur - 0.4:
        if sil_start <= ct <= hit5_t:
            ct += 0.18
            continue
        i0 = int(ct * SR)
        i1 = min(n_total, i0 + int(0.14 * SR))
        lt = np.arange(i1 - i0, dtype=np.float32) / SR
        score[i0:i1] += 0.11 * np.sin(2 * np.pi * arp[ai % len(arp)] * lt) * np.exp(-lt * 14.0)
        ai += 1
        ct += 0.22

    score[int(max(0, sil_start) * SR) : int(hit5_t * SR)] = 0.0

    add_boom(score, 0.01, amp=0.45)
    add_whoosh(score, 0.02, 0.35, amp=0.25, seed=1)
    for sc in scenes[1:4]:
        add_whoosh(score, sc["scene_start"], 0.32, amp=0.22, seed=sc["id"])
        add_boom(score, sc["scene_start"] + 0.02, amp=0.28)
    add_boom(score, hit5_t, amp=0.52)
    add_chime(score, hit5_t + 0.08, freq=880.0, amp=0.24)

    # 3..2..1 Quiz Ticks during Scene 4!
    s4_end = scenes[3]["scene_end"]
    for k in range(3):
        add_tick(score, s4_end - 3.0 + k, accent=True)

    fade_out = int(0.4 * SR)
    score[-fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)

    win = int(SR / FPS)
    n_frames = int(round(total_dur * FPS))
    lip_sync_rms = []
    duck = np.ones(n_total, dtype=np.float32)
    for fidx in range(n_frames):
        s0 = int(fidx * win)
        s1 = min(n_total, s0 + win)
        rms = float(np.sqrt(np.mean(vo_track[s0:s1] ** 2))) if s1 > s0 else 0.0
        lip_sync_rms.append(round(min(1.0, rms / 0.16), 3))
        if rms > 0.02:
            duck[s0:s1] = 0.36
    duck = np.convolve(duck, np.ones(700, dtype=np.float32) / 700.0, mode="same")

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
            "hit5_t": round(hit5_t, 3),
            "master_wav": MASTER_WAV,
            "scenes": scenes,
            "lip_sync_rms": lip_sync_rms,
        }, f, ensure_ascii=False, indent=2)

    print(f"Generated {MASTER_WAV} ({total_dur:.2f}s, {n_frames} frames)")


if __name__ == "__main__":
    main()
