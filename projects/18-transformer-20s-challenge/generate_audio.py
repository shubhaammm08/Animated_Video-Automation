"""
Upgraded 20.00s High-Retention Audio for Full Transformer Pipeline:
- Instant 0.0s hook boom + whoosh
- Curiosity-gap VO (en-US-AndrewNeural +12%)
- Rising synth arpeggio + 0.28s strategic silence drop before "BLUE" slams at 84%
- Accelerating heartbeat ticks in final 3s + RMS sidechain ducking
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
        "text": "ChatGPT predicts your next word in milliseconds—here is how in 20 seconds!",
        "words": ["CHATGPT", "PREDICTS", "YOUR", "NEXT", "WORD", "IN", "MILLISECONDS—", "WATCH!"],
    },
    {
        "id": 2,
        "text": "First, text shatters into numbered tokens, then morphs into meaning vectors.",
        "words": ["1.", "TEXT", "SHATTERS", "INTO", "TOKENS", "->", "MEANING", "VECTORS."],
    },
    {
        "id": 3,
        "text": "Next, Query times Key fires attention beams across every word at once!",
        "words": ["2.", "Q·K^T", "FIRES", "ATTENTION", "BEAMS", "ACROSS", "EVERY", "WORD!"],
    },
    {
        "id": 4,
        "text": "Finally, Softmax scores the universe—and \"BLUE\" wins at 84 percent!",
        "words": ["3.", "SOFTMAX", "SCORES", "ALL—", "\"BLUE\"", "WINS", "84%!"],
    },
]


async def synth_all():
    os.makedirs(VO_DIR, exist_ok=True)
    for item in LINES:
        mp3_path = os.path.join(VO_DIR, f"l{item['id']:02d}.mp3")
        wav_path = os.path.join(VO_DIR, f"l{item['id']:02d}.wav")
        comm = edge_tts.Communicate(item["text"], VOICE, rate="+12%", pitch="+1Hz")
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
    i1 = min(len(buf), i0 + int(0.65 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    f = 95.0 * np.exp(-lt * 6.5) + 36.0
    buf[i0:i1] += amp * np.sin(2 * np.pi * f * lt) * np.exp(-lt * 4.5)


def add_whoosh(buf: np.ndarray, t0: float, dur: float = 0.35, amp: float = 0.24, seed: int = 1):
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
    i1 = min(len(buf), i0 + int(0.04 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    f = 1550.0 if accent else 1020.0
    buf[i0:i1] += (0.16 if accent else 0.08) * np.sin(2 * np.pi * f * lt) * np.exp(-lt * 70.0)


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
        lead = 0.12 if idx == 0 else (0.38 if idx == 3 else 0.18)
        tail = 0.25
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

    total_dur = max(20.0, round(cur + 0.5, 3))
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

    # Strategic 0.28s silence drop right before Stage 4 winner
    sil_start = scenes[3]["scene_start"] - 0.28
    hit4_t = scenes[3]["scene_start"] + 0.04

    # Driving tech synth arpeggio + sub-bass
    score = 0.08 * np.sin(2 * np.pi * 110.0 * t)
    arp = [220.0, 277.18, 329.63, 440.0]
    ct = 0.0
    ai = 0
    while ct < total_dur - 0.4:
        if sil_start <= ct <= hit4_t:
            ct += 0.18
            continue
        i0 = int(ct * SR)
        i1 = min(n_total, i0 + int(0.14 * SR))
        lt = np.arange(i1 - i0, dtype=np.float32) / SR
        score[i0:i1] += 0.11 * np.sin(2 * np.pi * arp[ai % len(arp)] * lt) * np.exp(-lt * 14.0)
        ai += 1
        ct += 0.22

    score[int(max(0, sil_start) * SR) : int(hit4_t * SR)] = 0.0

    # Instant 0s hook boom + stage whooshes + silence drop slam + final chime
    add_boom(score, 0.01, amp=0.45)
    add_whoosh(score, 0.02, 0.35, amp=0.25, seed=1)
    for sc in scenes[1:3]:
        add_whoosh(score, sc["scene_start"], 0.32, amp=0.22, seed=sc["id"])
        add_boom(score, sc["scene_start"] + 0.02, amp=0.30)
    add_boom(score, hit4_t, amp=0.52)
    add_chime(score, max(0.0, total_dur - 1.1), freq=880.0, amp=0.24)

    for sec in range(int(total_dur)):
        add_tick(score, float(sec), accent=(sec >= int(total_dur) - 3))
        if sec >= int(total_dur) - 3:
            add_tick(score, sec + 0.5, accent=True)

    fade_out = int(0.35 * SR)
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
            "hit4_t": round(hit4_t, 3),
            "master_wav": MASTER_WAV,
            "scenes": scenes,
        }, f, ensure_ascii=False, indent=2)

    print(f"Generated {MASTER_WAV} ({total_dur:.2f}s, {n_frames} frames)")


if __name__ == "__main__":
    main()
