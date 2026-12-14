"""
Studio-Mastered Audio for Project 20 (Narasimha Avatar):
- Warm Deep Male Narrator (hi-IN-MadhurNeural -5% rate, -5Hz pitch) mastered through
  FFmpeg highpass + warm 180Hz EQ + 3.2kHz presence + compressor + subtle hall reverb
- Multi-layered orchestral string pad, Taiko war-drums, Shankh conch, 0.38s silence drop,
  pillar-shatter impact, and temple bell overtones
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
        "hi": "न दिन में, न रात में... न घर के अंदर, न बाहर... फिर भी हिरण्यकशिपु का अंत कैसे हुआ?",
        "words": ["NOT", "DAY,", "NOT", "NIGHT...", "HOW", "DID", "THE", "DEMON", "KING", "DIE?"],
        "power": {"NOT", "HOW", "DIE?"},
    },
    {
        "id": 2,
        "hi": "अहंकार में डूबे असुरराज ने प्रह्लाद से पूछा—कहाँ है तेरा भगवान?",
        "words": ["BLINDED", "BY", "PRIDE,", "HE", "ROARED:", "WHERE", "IS", "YOUR", "GOD?"],
        "power": {"PRIDE,", "WHERE", "GOD?"},
    },
    {
        "id": 3,
        "hi": "प्रह्लाद ने कहा—हर कण में। तभी क्रोधित होकर उसने खंभे पर प्रहार किया...",
        "words": ["EVERYWHERE!", "FURIOUS,", "HE", "SMASHED", "THE", "PILLAR!"],
        "power": {"EVERYWHERE!", "SMASHED", "PILLAR!"},
    },
    {
        "id": 4,
        "hi": "और उसी क्षण गोधूलि बेला में, खंभे से प्रकट हुए स्वयं भगवान नरसिंह!",
        "words": ["AT", "TWILIGHT...", "LORD", "NARASIMHA", "BURST", "FROM", "THE", "STONE!"],
        "power": {"NARASIMHA", "BURST"},
    },
    {
        "id": 5,
        "hi": "अहंकार कितना भी बड़ा क्यों न हो, धर्म के आगे हर वरदान छोटा पड़ जाता है।",
        "words": ["NO", "EGO", "SURVIVES", "DHARMA.", "JAI", "SHRI", "NARASIMHA!"],
        "power": {"DHARMA.", "NARASIMHA!"},
    },
]


async def synth_all():
    os.makedirs(VO_DIR, exist_ok=True)
    af_master = (
        "highpass=f=80,"
        "equalizer=f=180:t=q:w=1.2:g=3.2,"
        "equalizer=f=3200:t=q:w=1.5:g=2.4,"
        "acompressor=threshold=-18dB:ratio=3:attack=10:release=120,"
        "aecho=0.8:0.88:35:0.16"
    )
    for item in LINES:
        mp3_path = os.path.join(VO_DIR, f"l{item['id']:02d}.mp3")
        wav_path = os.path.join(VO_DIR, f"l{item['id']:02d}.wav")
        comm = edge_tts.Communicate(item["hi"], VOICE, rate="-5%", pitch="-5Hz")
        await comm.save(mp3_path)
        subprocess.run(
            ["ffmpeg", "-y", "-i", mp3_path, "-af", af_master, "-ar", str(SR), "-ac", "1", wav_path],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        item["vo_wav"] = wav_path


def read_wav_mono(path: str) -> np.ndarray:
    with wave.open(path, "rb") as wf:
        frames = wf.readframes(wf.getnframes())
    return np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0


def add_taiko(buf: np.ndarray, t0: float, freq: float = 92.0, amp: float = 0.30):
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(0.36 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    f = freq * np.exp(-lt * 8.5) + 40.0
    buf[i0:i1] += amp * np.sin(2 * np.pi * f * lt) * np.exp(-lt * 7.5)


def add_whoosh(buf: np.ndarray, t0: float, dur: float = 0.45, amp: float = 0.25, seed: int = 1):
    rng = np.random.default_rng(seed)
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), int((t0 + dur) * SR))
    if i1 <= i0:
        return
    lt = np.linspace(0.0, 1.0, i1 - i0, dtype=np.float32)
    env = np.maximum(0.0, np.sin(np.pi * lt)) ** 1.5
    noise = np.convolve(rng.normal(0.0, 1.0, i1 - i0).astype(np.float32), np.ones(14) / 14.0, mode="same")
    buf[i0:i1] += amp * env * noise


def add_shankh(buf: np.ndarray, t0: float, dur: float = 2.0, amp: float = 0.17):
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), int((t0 + dur) * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    env = np.maximum(0.0, np.sin(np.pi * lt / dur)) ** 0.8
    vib = 1.0 + 0.012 * np.sin(2 * np.pi * 5.2 * lt)
    tone = (
        0.55 * np.sin(2 * np.pi * 293.66 * vib * lt)
        + 0.30 * np.sin(2 * np.pi * 587.33 * vib * lt)
        + 0.15 * np.sin(2 * np.pi * 880.00 * vib * lt)
    )
    buf[i0:i1] += amp * env * tone


def add_shatter_impact(buf: np.ndarray, t0: float, amp: float = 0.65):
    rng = np.random.default_rng(909)
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(1.7 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    env = np.exp(-lt * 2.8)
    sub = np.sin(2 * np.pi * (96.0 * np.exp(-lt * 4.5) + 34.0) * lt)
    crack = np.convolve(rng.normal(0.0, 1.0, i1 - i0).astype(np.float32), np.ones(5) / 5.0, mode="same")
    buf[i0:i1] += amp * env * (0.65 * sub + 0.45 * crack)


def add_bell(buf: np.ndarray, t0: float, freq: float = 528.0, amp: float = 0.22):
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(2.6 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    env = np.exp(-lt * 1.5)
    buf[i0:i1] += amp * env * (
        0.60 * np.sin(2 * np.pi * freq * lt)
        + 0.28 * np.sin(2 * np.pi * (freq * 2.0) * lt)
        + 0.12 * np.sin(2 * np.pi * (freq * 2.76) * lt)
    )


def main() -> None:
    asyncio.run(synth_all())

    scenes = []
    cur = 0.0
    for idx, item in enumerate(LINES):
        vo = read_wav_mono(item["vo_wav"])
        vo_dur = len(vo) / SR
        lead = 0.30 if idx == 0 else (0.50 if idx == 3 else 0.30)
        tail = 1.20 if idx == len(LINES) - 1 else 0.45
        sc_start = round(cur, 3)
        vo_start = round(cur + lead, 3)
        sc_dur = round(lead + vo_dur + tail, 3)
        sc_end = round(sc_start + sc_dur, 3)

        words = item["words"]
        step = vo_dur / max(1, len(words))
        timed_words = [
            {
                "word": wtxt,
                "is_power": wtxt in item["power"],
                "start": round(vo_start + wi * step, 3),
                "end": round(vo_start + (wi + 1) * step, 3),
            }
            for wi, wtxt in enumerate(words)
        ]

        scenes.append({
            "id": item["id"],
            "hi": item["hi"],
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

    sil_start = scenes[3]["scene_start"] - 0.38
    impact_t = scenes[3]["scene_start"] + 0.05

    # Detuned orchestral string/cello pad (D2, A2, D3, F3)
    score = (
        0.10 * np.sin(2 * np.pi * 73.42 * t)
        + 0.07 * np.sin(2 * np.pi * 110.00 * t)
        + 0.05 * np.sin(2 * np.pi * 146.83 * t)
        + 0.03 * np.sin(2 * np.pi * 174.61 * t)
    ) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.28 * t))
    score[int(max(0, sil_start) * SR) : int(impact_t * SR)] = 0.0

    ct = 0.05
    while ct < total_dur - 0.8:
        if sil_start - 0.05 <= ct <= impact_t + 0.15:
            ct += 0.35
            continue
        add_taiko(score, ct, freq=92.0 if ct < impact_t else 108.0, amp=0.26)
        ct += 0.65 if ct < scenes[2]["scene_start"] else 0.48

    add_whoosh(score, 0.02, 0.45, amp=0.26, seed=1)
    add_bell(score, 0.04, freq=528.0, amp=0.18)
    add_whoosh(score, scenes[1]["scene_start"], 0.40, amp=0.22, seed=2)
    add_taiko(score, scenes[2]["scene_end"] - 0.55, freq=122.0, amp=0.38)
    add_shatter_impact(score, impact_t, amp=0.65)
    add_shankh(score, impact_t + 0.12, dur=2.1, amp=0.18)
    add_bell(score, scenes[4]["scene_start"] + 0.12, freq=528.0, amp=0.24)

    fade_out = int(0.8 * SR)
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
            duck[s0:s1] = 0.34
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
            "lip_sync_rms": lip_sync_rms,
        }, f, ensure_ascii=False, indent=2)

    print(f"Generated {MASTER_WAV} ({total_dur:.2f}s, impact_t={impact_t:.2f}s)")


if __name__ == "__main__":
    main()
