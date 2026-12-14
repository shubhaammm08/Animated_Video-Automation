"""
Generate emotional Hindi narration + WordBoundary timing + traditional Indian
devotional soundtrack (tanpura drone, mridangam pulse, 0.36s silence drop,
tusk-snap + divine bell Foley, and RMS ducking) for Project 19:
Lord Ganesha Writing the Mahabharata (Tholu Bommalata Leather Puppetry).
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
        "hi": "जब महर्षि वेदव्यास ने महाभारत रचा, तो उन्हें ऐसा लेखक चाहिए था जो कभी न रुके।",
        "en_words": ["VED", "VYASA", "NEEDED", "A", "SCRIBE", "WHO", "WOULD", "NEVER", "STOP."],
    },
    {
        "id": 2,
        "hi": "भगवान गणेश मान गए—पर लिखते-लिखते अचानक उनकी कलम टूट गई!",
        "en_words": ["LORD", "GANESHA", "AGREED—", "THEN", "SUDDENLY", "HIS", "STYLUS", "SNAPPED!"],
    },
    {
        "id": 3,
        "hi": "ज्ञान की धारा न रुके... इसलिए गजानन ने अपना एक दाँत तोड़कर कलम बना लिया!",
        "en_words": ["SO", "WISDOM", "WOULD", "NOT", "STOP...", "HE", "BROKE", "HIS", "OWN", "TUSK!"],
    },
    {
        "id": 4,
        "hi": "सच्चा समर्पण बहाने नहीं, रास्ता खोजता है। गणपति बप्पा मोरया!",
        "en_words": ["TRUE", "DEVOTION", "FINDS", "A", "WAY.", "GANPATI", "BAPPA", "MORYA!"],
    },
]


async def synth_all():
    os.makedirs(VO_DIR, exist_ok=True)
    for item in LINES:
        mp3_path = os.path.join(VO_DIR, f"l{item['id']:02d}.mp3")
        wav_path = os.path.join(VO_DIR, f"l{item['id']:02d}.wav")
        comm = edge_tts.Communicate(item["hi"], VOICE, rate="+3%", pitch="-2Hz")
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


def add_mridangam(buf: np.ndarray, t0: float, freq: float = 135.0, amp: float = 0.18):
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(0.16 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    f = freq * np.exp(-lt * 11.0) + 58.0
    buf[i0:i1] += amp * np.sin(2 * np.pi * f * lt) * np.exp(-lt * 15.0)


def add_snap(buf: np.ndarray, t0: float, amp: float = 0.42):
    rng = np.random.default_rng(404)
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(0.18 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    env = np.exp(-lt * 26.0)
    crack = rng.normal(0.0, 1.0, i1 - i0).astype(np.float32)
    buf[i0:i1] += amp * env * (0.6 * crack + 0.4 * np.sin(2 * np.pi * 160.0 * lt))


def add_bell(buf: np.ndarray, t0: float, freq: float = 528.0, amp: float = 0.22):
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
        lead = 0.25 if idx == 0 else (0.50 if idx == 2 else 0.30)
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

    # Strategic 0.36s silence drop right before Ganesha breaks his tusk (Scene 3)
    sil_start = scenes[2]["scene_start"] - 0.36
    snap_t = scenes[2]["scene_start"] + 0.05

    # Warm Tanpura drone (C3 + G3 + C4)
    score = (
        0.09 * np.sin(2 * np.pi * 130.81 * t)
        + 0.05 * np.sin(2 * np.pi * 196.00 * t)
        + 0.03 * np.sin(2 * np.pi * 261.63 * t)
    )
    score[int(max(0, sil_start) * SR) : int(snap_t * SR)] = 0.0

    ct = 0.08
    while ct < total_dur - 0.6:
        if sil_start - 0.04 <= ct <= snap_t + 0.12:
            ct += 0.34
            continue
        add_mridangam(score, ct, freq=135.0, amp=0.17)
        ct += 0.44

    add_bell(score, 0.02, freq=659.25, amp=0.18)
    add_snap(score, scenes[1]["scene_start"] + scenes[1]["scene_dur"] * 0.65, amp=0.36)  # Stylus snap
    add_snap(score, snap_t, amp=0.44)  # Tusk break!
    add_bell(score, scenes[3]["scene_start"] + 0.10, freq=528.0, amp=0.24)

    fade_out = int(0.6 * SR)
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
            "snap_t": round(snap_t, 3),
            "master_wav": MASTER_WAV,
            "scenes": scenes,
            "lip_sync_rms": lip_sync_rms,
        }, f, ensure_ascii=False, indent=2)

    print(f"Generated {MASTER_WAV} ({total_dur:.2f}s, snap_t={snap_t:.2f}s)")


if __name__ == "__main__":
    main()
