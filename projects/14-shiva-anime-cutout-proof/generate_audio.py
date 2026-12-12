"""
Synthesize intense 18s Hindi narration with exact WordBoundary timestamps
(edge-tts) + psychoacoustic soundtrack (0s hook, rising damaru/sub-bass,
0.35s silence drop, thunder/shankh conch impact, and RMS sidechain ducking)
for Project 14: Rudra Awakening (Proof Clip).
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

VOICE = "hi-IN-MadhurNeural"
SR = 44100
FPS = 30

# Short, punchy 3-beat 18s script with English word-synced captions
LINES = [
    {
        "id": 1,
        "hi": "जब अधर्म सीमा पार कर जाए...",
        "en_words": ["WHEN", "EVIL", "CROSSES", "EVERY", "LIMIT..."],
    },
    {
        "id": 2,
        "hi": "तब मौन टूटता है... और महादेव का तीसरा नेत्र खुलता है!",
        "en_words": ["SILENCE", "SHATTERS...", "AND", "SHIVA'S", "THIRD", "EYE", "AWAKENS!"],
    },
    {
        "id": 3,
        "hi": "प्रलय नहीं, यह धर्म का पुनर्जन्म है। हर हर महादेव!",
        "en_words": ["NOT", "DESTRUCTION—", "DHARMA", "IS", "REBORN!", "HAR", "HAR", "MAHADEV!"],
    },
]


async def synth_all():
    os.makedirs(VO_DIR, exist_ok=True)
    for item in LINES:
        mp3_path = os.path.join(VO_DIR, f"l{item['id']:02d}.mp3")
        wav_path = os.path.join(VO_DIR, f"l{item['id']:02d}.wav")
        comm = edge_tts.Communicate(item["hi"], VOICE, rate="+4%", pitch="-4Hz")
        word_bounds = []
        audio_bytes = bytearray()
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                audio_bytes.extend(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                word_bounds.append({
                    "offset": chunk["offset"] / 1e7,
                    "duration": chunk["duration"] / 1e7,
                    "text": chunk["text"],
                })
        with open(mp3_path, "wb") as f:
            f.write(audio_bytes)
        subprocess.run(
            ["ffmpeg", "-y", "-i", mp3_path, "-ar", str(SR), "-ac", "1", wav_path],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        item["vo_wav"] = wav_path
        item["hi_words"] = word_bounds


def read_wav_mono(path: str) -> np.ndarray:
    with wave.open(path, "rb") as wf:
        frames = wf.readframes(wf.getnframes())
    return np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0


def add_damaru_hit(buf: np.ndarray, t0: float, freq: float = 155.0, amp: float = 0.22):
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(0.14 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    f = freq * np.exp(-lt * 12.0) + 62.0
    buf[i0:i1] += amp * np.sin(2 * np.pi * f * lt) * np.exp(-lt * 18.0)


def add_thunder_impact(buf: np.ndarray, t0: float, amp: float = 0.58):
    rng = np.random.default_rng(777)
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(1.25 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    env = np.exp(-lt * 3.8)
    sub = np.sin(2 * np.pi * (95.0 * np.exp(-lt * 5.0) + 36.0) * lt)
    crack = np.convolve(rng.normal(0.0, 1.0, i1 - i0).astype(np.float32), np.ones(6) / 6.0, mode="same")
    buf[i0:i1] += amp * env * (0.68 * sub + 0.42 * crack)


def add_bell(buf: np.ndarray, t0: float, freq: float = 528.0, amp: float = 0.20):
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(2.2 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    env = np.exp(-lt * 1.9)
    buf[i0:i1] += amp * env * (
        0.65 * np.sin(2 * np.pi * freq * lt)
        + 0.25 * np.sin(2 * np.pi * (freq * 2.0) * lt)
    )


def main() -> None:
    asyncio.run(synth_all())

    scenes = []
    cur = 0.0
    for idx, item in enumerate(LINES):
        vo = read_wav_mono(item["vo_wav"])
        vo_dur = len(vo) / SR
        lead = 0.20 if idx == 0 else (0.55 if idx == 1 else 0.35)
        tail = 1.10 if idx == len(LINES) - 1 else 0.45
        sc_start = round(cur, 3)
        vo_start = round(cur + lead, 3)
        sc_dur = round(lead + vo_dur + tail, 3)
        sc_end = round(sc_start + sc_dur, 3)

        # Map English words evenly across the actual VO speech window for crisp karaoke pop
        en_w = item["en_words"]
        n_w = len(en_w)
        step = vo_dur / max(1, n_w)
        timed_words = []
        for wi, wtxt in enumerate(en_w):
            timed_words.append({
                "word": wtxt,
                "start": round(vo_start + wi * step, 3),
                "end": round(vo_start + (wi + 1) * step, 3),
            })

        scenes.append({
            "id": item["id"],
            "hi": item["hi"],
            "en_words": timed_words,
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

    # Silence drop right before Scene 2's VO ("Silence shatters...") -> impact on Scene 2 start!
    sil_start = scenes[1]["scene_start"] - 0.35
    impact_t = scenes[1]["scene_start"] + 0.05

    # Sub-bass + om drone (G2 + D3)
    score = 0.11 * np.sin(2 * np.pi * 98.0 * t) + 0.06 * np.sin(2 * np.pi * 146.83 * t)
    score[int(max(0, sil_start) * SR) : int(impact_t * SR)] = 0.0

    # Damaru rhythm
    ct = 0.05
    while ct < total_dur - 0.6:
        if sil_start - 0.05 <= ct <= impact_t + 0.12:
            ct += 0.32
            continue
        add_damaru_hit(score, ct, freq=155.0 if ct < impact_t else 185.0, amp=0.20)
        ct += 0.36 if ct >= impact_t else 0.44

    add_bell(score, 0.02, freq=659.25, amp=0.18)
    add_thunder_impact(score, impact_t, amp=0.55)
    add_bell(score, scenes[2]["scene_start"] + 0.10, freq=528.0, amp=0.22)

    fade_out = int(0.6 * SR)
    score[-fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)

    # RMS sidechain ducking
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
    duck = np.convolve(duck, np.ones(1000, dtype=np.float32) / 1000.0, mode="same")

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
            "impact_t": round(impact_t, 3),
            "master_wav": MASTER_WAV,
            "scenes": scenes,
        }, f, ensure_ascii=False, indent=2)

    print(f"Generated {MASTER_WAV} ({total_dur:.2f}s, impact_t={impact_t:.2f}s)")


if __name__ == "__main__":
    main()
