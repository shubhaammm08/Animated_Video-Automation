"""
Generate energetic Hindi narration + WordBoundary timing + psychology soundtrack
for Project 17: Self-Attention in Transformers Explained Simply.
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
        "hi": "चैटजीपीटी का सबसे मुश्किल टॉपिक है सेल्फ-अटेंशन—पर इसे 30 सेकंड में समझो!",
        "en_words": ["SELF-ATTENTION", "SOUNDS", "HARD—", "LEARN", "IT", "IN", "30", "SECONDS!"],
    },
    {
        "id": 2,
        "hi": "ये वाक्य पढ़ो: कुत्ते ने गेंद का पीछा किया क्योंकि वह तेज़ थी।",
        "en_words": ["READ", "THIS:", "\"THE", "DOG", "CHASED", "THE", "BALL", "BECAUSE", "IT", "WAS", "FAST.\""],
    },
    {
        "id": 3,
        "hi": "यहाँ 'वह' का मतलब क्या है? एआई हर शब्द को जोड़कर देखता है—और 'कुत्ते' पर 90% ध्यान देता है!",
        "en_words": ["WHAT", "IS", "\"IT\"?", "AI", "LINKS", "WORDS—", "90%", "ATTENTION", "ON", "\"DOG\"!"],
    },
    {
        "id": 4,
        "hi": "अब आखिरी शब्द बदलो... 'तेज़' की जगह 'गोल' रखो!",
        "en_words": ["NOW", "FLIP", "ONE", "WORD...", "CHANGE", "\"FAST\"", "TO", "\"ROUND\"!"],
    },
    {
        "id": 5,
        "hi": "अचानक 'वह' का ध्यान कुत्ते से हटकर 'गेंद' पर चला गया! यही है सेल्फ-अटेंशन!",
        "en_words": ["BOOM!", "ATTENTION", "SNAPS", "TO", "\"BALL\"!", "THAT'S", "SELF-ATTENTION!"],
    },
]


async def synth_all():
    os.makedirs(VO_DIR, exist_ok=True)
    for item in LINES:
        mp3_path = os.path.join(VO_DIR, f"l{item['id']:02d}.mp3")
        wav_path = os.path.join(VO_DIR, f"l{item['id']:02d}.wav")
        comm = edge_tts.Communicate(item["hi"], VOICE, rate="+6%", pitch="+0Hz")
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


def add_pop(buf: np.ndarray, t0: float, freq: float = 540.0, amp: float = 0.22):
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(0.09 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    f = freq * (1.0 + 1.2 * lt * 10.0)
    buf[i0:i1] += amp * np.sin(2 * np.pi * f * lt) * np.exp(-lt * 32.0)


def add_whoosh(buf: np.ndarray, t0: float, dur: float, amp: float = 0.20, seed: int = 1):
    rng = np.random.default_rng(seed)
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), int((t0 + dur) * SR))
    if i1 <= i0:
        return
    lt = np.linspace(0.0, 1.0, i1 - i0, dtype=np.float32)
    env = np.maximum(0.0, np.sin(np.pi * lt)) ** 1.6
    noise = np.convolve(rng.normal(0.0, 1.0, i1 - i0).astype(np.float32), np.ones(14) / 14.0, mode="same")
    buf[i0:i1] += amp * env * noise


def add_chime(buf: np.ndarray, t0: float, freq: float = 659.25, amp: float = 0.20):
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(1.4 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    buf[i0:i1] += amp * np.exp(-lt * 3.0) * (
        0.7 * np.sin(2 * np.pi * freq * lt) + 0.3 * np.sin(2 * np.pi * freq * 1.5 * lt)
    )


def main() -> None:
    asyncio.run(synth_all())

    scenes = []
    cur = 0.0
    for idx, item in enumerate(LINES):
        vo = read_wav_mono(item["vo_wav"])
        vo_dur = len(vo) / SR
        lead = 0.20 if idx == 0 else (0.48 if idx == 4 else 0.28)
        tail = 1.00 if idx == len(LINES) - 1 else 0.40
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

    # Silence drop right before Scene 5 ("BOOM! Attention snaps to BALL!")
    sil_start = scenes[4]["scene_start"] - 0.36
    snap_t = scenes[4]["scene_start"] + 0.04

    # Upbeat lo-fi synth pluck pulse
    score = 0.07 * np.sin(2 * np.pi * 130.81 * t) + 0.04 * np.sin(2 * np.pi * 196.00 * t)
    score[int(max(0, sil_start) * SR) : int(snap_t * SR)] = 0.0

    ct = 0.08
    notes = [261.63, 329.63, 392.00, 329.63]
    ni = 0
    while ct < total_dur - 0.5:
        if sil_start - 0.04 <= ct <= snap_t + 0.08:
            ct += 0.32
            continue
        i0 = int(ct * SR)
        i1 = min(n_total, i0 + int(0.18 * SR))
        lt = np.arange(i1 - i0, dtype=np.float32) / SR
        f = notes[ni % len(notes)]
        score[i0:i1] += 0.11 * np.sin(2 * np.pi * f * lt) * np.exp(-lt * 11.0)
        ni += 1
        ct += 0.42

    add_whoosh(score, 0.02, 0.45, amp=0.22, seed=7)
    add_pop(score, scenes[2]["scene_start"] + 0.25, freq=480.0, amp=0.24)
    add_pop(score, scenes[3]["scene_start"] + 0.20, freq=520.0, amp=0.24)
    add_pop(score, snap_t, freq=660.0, amp=0.34)
    add_chime(score, snap_t + 0.05, freq=659.25, amp=0.22)

    fade_out = int(0.5 * SR)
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
            duck[s0:s1] = 0.38
    duck = np.convolve(duck, np.ones(900, dtype=np.float32) / 900.0, mode="same")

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
            "snap_t": round(snap_t, 3),
            "master_wav": MASTER_WAV,
            "scenes": scenes,
            "lip_sync_rms": lip_sync_rms,
        }, f, ensure_ascii=False, indent=2)

    print(f"Generated {MASTER_WAV} ({total_dur:.2f}s, snap_t={snap_t:.2f}s)")


if __name__ == "__main__":
    main()
