"""
Generate solemn, reverent Hindi narration (hi-IN-MadhurNeural) + dramatic
somber soundtrack (cello/tanpura pad, 0.38s silence drop, pillar-shatter impact,
and RMS sidechain ducking) + .srt sidecar for Project 20:
Narasimha Avatar (@MythologyRetold-x8r Faceted Vector Style).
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
SRT_PATH = os.path.join(AUDIO_DIR, "captions_hi.srt")
MASTER_WAV = os.path.join(AUDIO_DIR, "master_mix.wav")

VOICE = "hi-IN-MadhurNeural"
SR = 44100
FPS = 30

LINES = [
    {
        "id": 1,
        "hi": "न दिन में, न रात में... न घर के अंदर, न बाहर... फिर भी हिरण्यकशिपु का अंत कैसे हुआ?",
    },
    {
        "id": 2,
        "hi": "अहंकार में डूबे असुरराज ने प्रह्लाद से पूछा—कहाँ है तेरा भगवान?",
    },
    {
        "id": 3,
        "hi": "प्रह्लाद ने कहा—हर कण में। तभी क्रोधित होकर उसने खंभे पर प्रहार किया...",
    },
    {
        "id": 4,
        "hi": "और उसी क्षण गोधूलि बेला में, खंभे से प्रकट हुए स्वयं भगवान नरसिंह!",
    },
    {
        "id": 5,
        "hi": "अहंकार कितना भी बड़ा क्यों न हो, धर्म के आगे हर वरदान छोटा पड़ जाता है।",
    },
]


async def synth_all():
    os.makedirs(VO_DIR, exist_ok=True)
    for item in LINES:
        mp3_path = os.path.join(VO_DIR, f"l{item['id']:02d}.mp3")
        wav_path = os.path.join(VO_DIR, f"l{item['id']:02d}.wav")
        comm = edge_tts.Communicate(item["hi"], VOICE, rate="-3%", pitch="-3Hz")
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


def srt_time(sec: float) -> str:
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    ms = int(round((sec - int(sec)) * 1000))
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def add_shatter_impact(buf: np.ndarray, t0: float, amp: float = 0.56):
    rng = np.random.default_rng(808)
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(1.35 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    env = np.exp(-lt * 3.5)
    sub = np.sin(2 * np.pi * (88.0 * np.exp(-lt * 5.0) + 34.0) * lt)
    crack = np.convolve(rng.normal(0.0, 1.0, i1 - i0).astype(np.float32), np.ones(6) / 6.0, mode="same")
    buf[i0:i1] += amp * env * (0.65 * sub + 0.45 * crack)


def add_bell(buf: np.ndarray, t0: float, freq: float = 528.0, amp: float = 0.18):
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(2.4 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    env = np.exp(-lt * 1.7)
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
        lead = 0.35 if idx == 0 else (0.50 if idx == 3 else 0.32)
        tail = 1.25 if idx == len(LINES) - 1 else 0.50
        sc_start = round(cur, 3)
        vo_start = round(cur + lead, 3)
        sc_dur = round(lead + vo_dur + tail, 3)
        sc_end = round(sc_start + sc_dur, 3)
        scenes.append({
            "id": item["id"],
            "hi": item["hi"],
            "vo_wav": item["vo_wav"],
            "vo_start": vo_start,
            "vo_dur": round(vo_dur, 3),
            "scene_start": sc_start,
            "scene_end": sc_end,
            "scene_dur": sc_dur,
        })
        cur = sc_end

    # Export clean .srt sidecar for YouTube CC
    with open(SRT_PATH, "w", encoding="utf-8") as sf:
        for sc in scenes:
            sf.write(f"{sc['id']}\n{srt_time(sc['vo_start'])} --> {srt_time(sc['vo_start'] + sc['vo_dur'])}\n{sc['hi']}\n\n")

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

    # Somber cello/tanpura pad (D2 + A2 + F3)
    score = (
        0.10 * np.sin(2 * np.pi * 73.42 * t)
        + 0.07 * np.sin(2 * np.pi * 110.00 * t)
        + 0.04 * np.sin(2 * np.pi * 174.61 * t)
    ) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.22 * t))
    score[int(max(0, sil_start) * SR) : int(impact_t * SR)] = 0.0

    add_bell(score, 0.04, freq=440.0, amp=0.16)
    add_shatter_impact(score, impact_t, amp=0.56)
    add_bell(score, scenes[4]["scene_start"] + 0.12, freq=528.0, amp=0.20)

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
            duck[s0:s1] = 0.36
    duck = np.convolve(duck, np.ones(1100, dtype=np.float32) / 1100.0, mode="same")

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
            "srt_path": SRT_PATH,
            "scenes": scenes,
            "lip_sync_rms": lip_sync_rms,
        }, f, ensure_ascii=False, indent=2)

    print(f"Generated {MASTER_WAV} ({total_dur:.2f}s, impact_t={impact_t:.2f}s)")


if __name__ == "__main__":
    main()
