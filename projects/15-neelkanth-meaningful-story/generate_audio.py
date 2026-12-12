"""
Synthesize meaningful Hindi narration (Samudra Manthan - Neelkanth) + psychology
soundtrack (0s hook bell/wave, rising damaru + tension drone, 0.38s silence drop,
cosmic impact, warm sunrise chord, and RMS sidechain ducking) for Project 15.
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

LINES = [
    {
        "id": 1,
        "hi": "जब समुद्र मंथन हुआ, तो अमृत के लिए सब दौड़े...",
        "en_words": ["WHEN", "THE", "OCEAN", "WAS", "CHURNED,", "EVERYONE", "CHASED", "THE", "NECTAR..."],
    },
    {
        "id": 2,
        "hi": "पर सबसे पहले निकला हलाहल विष—जिससे पूरी सृष्टि जलने लगी!",
        "en_words": ["BUT", "DEADLY", "POISON", "EMERGED", "FIRST—", "BURNING", "THE", "UNIVERSE!"],
    },
    {
        "id": 3,
        "hi": "जब सब भाग गए... तब महादेव ने संसार को बचाने के लिए वह विष खुद पी लिया!",
        "en_words": ["WHEN", "EVERYONE", "FLED...", "MAHADEV", "DRANK", "THE", "POISON", "HIMSELF!"],
    },
    {
        "id": 4,
        "hi": "विष से उनका कंठ नीला हो गया—और वे कहलाए नीलकंठ!",
        "en_words": ["HIS", "THROAT", "TURNED", "BLUE—", "AND", "HE", "BECAME", "NEELKANTH!"],
    },
    {
        "id": 5,
        "hi": "सच्चा महान वही है, जो दूसरों के लिए दर्द पीकर भी शांत रहे। हर हर महादेव!",
        "en_words": ["TRUE", "GREATNESS", "IS", "ABSORBING", "PAIN", "FOR", "OTHERS.", "HAR", "HAR", "MAHADEV!"],
    },
]


async def synth_all():
    os.makedirs(VO_DIR, exist_ok=True)
    for item in LINES:
        mp3_path = os.path.join(VO_DIR, f"l{item['id']:02d}.mp3")
        wav_path = os.path.join(VO_DIR, f"l{item['id']:02d}.wav")
        comm = edge_tts.Communicate(item["hi"], VOICE, rate="+3%", pitch="-3Hz")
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


def add_whoosh(buf: np.ndarray, t0: float, dur: float, amp: float = 0.22, seed: int = 1):
    rng = np.random.default_rng(seed)
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), int((t0 + dur) * SR))
    if i1 <= i0:
        return
    lt = np.linspace(0.0, 1.0, i1 - i0, dtype=np.float32)
    env = np.maximum(0.0, np.sin(np.pi * lt)) ** 1.6
    noise = np.convolve(rng.normal(0.0, 1.0, i1 - i0).astype(np.float32), np.ones(16) / 16.0, mode="same")
    sweep = np.sin(2 * np.pi * (160.0 + 520.0 * lt) * (lt * dur))
    buf[i0:i1] += amp * env * (0.65 * noise + 0.35 * sweep)


def add_damaru(buf: np.ndarray, t0: float, freq: float = 150.0, amp: float = 0.20):
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(0.14 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    f = freq * np.exp(-lt * 12.0) + 60.0
    buf[i0:i1] += amp * np.sin(2 * np.pi * f * lt) * np.exp(-lt * 17.0)


def add_thunder(buf: np.ndarray, t0: float, amp: float = 0.56):
    rng = np.random.default_rng(505)
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(1.3 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    env = np.exp(-lt * 3.6)
    sub = np.sin(2 * np.pi * (90.0 * np.exp(-lt * 5.0) + 36.0) * lt)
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
        lead = 0.22 if idx == 0 else (0.55 if idx == 2 else 0.30)
        tail = 1.15 if idx == len(LINES) - 1 else 0.45
        sc_start = round(cur, 3)
        vo_start = round(cur + lead, 3)
        sc_dur = round(lead + vo_dur + tail, 3)
        sc_end = round(sc_start + sc_dur, 3)

        en_w = item["en_words"]
        step = vo_dur / max(1, len(en_w))
        timed_words = [
            {
                "word": wtxt,
                "start": round(vo_start + wi * step, 3),
                "end": round(vo_start + (wi + 1) * step, 3),
            }
            for wi, wtxt in enumerate(en_w)
        ]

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

    # Strategic 0.38s silence drop right before Scene 3 (Mahadev steps forward)
    sil_start = scenes[2]["scene_start"] - 0.38
    impact_t = scenes[2]["scene_start"] + 0.04

    # Sub-bass + harmonic pad (G2 + D3 + G3)
    score = 0.10 * np.sin(2 * np.pi * 98.0 * t) + 0.05 * np.sin(2 * np.pi * 146.83 * t)
    score[int(max(0, sil_start) * SR) : int(impact_t * SR)] = 0.0

    # Damaru rhythm
    ct = 0.05
    while ct < total_dur - 0.6:
        if sil_start - 0.05 <= ct <= impact_t + 0.12:
            ct += 0.34
            continue
        add_damaru(score, ct, freq=145.0 if ct < impact_t else 170.0, amp=0.19)
        ct += 0.38 if scenes[1]["scene_start"] <= ct <= scenes[3]["scene_start"] else 0.46

    add_bell(score, 0.02, freq=659.25, amp=0.17)
    add_whoosh(score, 0.04, 0.50, amp=0.22, seed=11)
    add_whoosh(score, scenes[1]["scene_start"] + 0.05, 0.55, amp=0.24, seed=22)
    add_thunder(score, impact_t, amp=0.56)
    add_bell(score, scenes[3]["scene_start"] + 0.10, freq=528.0, amp=0.20)
    add_bell(score, scenes[4]["scene_start"] + 0.12, freq=587.33, amp=0.22)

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
                duck[s0:s1] = 0.38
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
