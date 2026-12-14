"""
Studio v2 Emotional Multi-Voice Audio for Project 22 (How AI Diffusion Works):
- Interactive Teacher (hi-IN-MadhurNeural) + Curious Student (hi-IN-SwaraNeural)
- 45-55s 5-beat retention script (Paradox Hook -> Marble Metaphor -> Forward Diffusion
  -> Reverse Time Twist -> Live Denoising Payoff -> Loopable Sculptor Takeaway)
- FFmpeg mastering chain + 0.35s pre-twist silence drop + static hiss, chisel, whoosh, chime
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

SR = 44100
FPS = 30

LINES = [
    {
        "id": 1,
        "role": "hook",
        "speaker": "teacher",
        "voice": "hi-IN-MadhurNeural",
        "rate": "-2%",
        "pitch": "-4Hz",
        "hi": "AI कोई तस्वीर बनाता नहीं... वो सिर्फ़ शोर को मिटाता है!",
        "words": ["AI", "DOESN'T", "PAINT...", "IT", "ERASES", "NOISE!"],
        "power": {"DOESN'T", "ERASES", "NOISE!"},
    },
    {
        "id": 2,
        "role": "student_question",
        "speaker": "student",
        "voice": "hi-IN-SwaraNeural",
        "rate": "+2%",
        "pitch": "+4Hz",
        "hi": "पर सर, टीवी के स्टैटिक जैसे शोर से असली चेहरा कैसे बन जाता है?!",
        "words": ["HOW", "DOES", "PURE", "STATIC", "BECOME", "REAL", "ART?!"],
        "power": {"STATIC", "ART?!"},
    },
    {
        "id": 3,
        "role": "marble_metaphor",
        "speaker": "teacher",
        "voice": "hi-IN-MadhurNeural",
        "rate": "-4%",
        "pitch": "-5Hz",
        "hi": "सोचो—एक संगमरमर के पत्थर के अंदर पहले से एक मूर्ति छिपी है।",
        "words": ["IMAGINE", "A", "STATUE", "HIDING", "INSIDE", "MARBLE."],
        "power": {"STATUE", "MARBLE."},
    },
    {
        "id": 4,
        "role": "forward_diffusion",
        "speaker": "teacher",
        "voice": "hi-IN-MadhurNeural",
        "rate": "+0%",
        "pitch": "-4Hz",
        "hi": "पहले AI लाखों तस्वीरों में धीरे-धीरे शोर मिलाना सीखता है—इसे Forward Diffusion कहते हैं।",
        "words": ["FIRST,", "IT", "LEARNS", "TO", "ADD", "NOISE...", "FORWARD", "DIFFUSION."],
        "power": {"ADD", "NOISE...", "DIFFUSION."},
    },
    {
        "id": 5,
        "role": "reverse_twist",
        "speaker": "teacher",
        "voice": "hi-IN-MadhurNeural",
        "rate": "-5%",
        "pitch": "-6Hz",
        "hi": "अब जादू देखो! जब तुम 'शेर' लिखते हो, तो AI समय को उल्टा चला देता है!",
        "words": ["NOW", "THE", "TWIST...", "IT", "REVERSES", "TIME!"],
        "power": {"TWIST...", "REVERSES", "TIME!"},
    },
    {
        "id": 6,
        "role": "denoising_demo",
        "speaker": "student",
        "voice": "hi-IN-SwaraNeural",
        "rate": "+3%",
        "pitch": "+5Hz",
        "hi": "वाह! हर स्टेप में थोड़ा-थोड़ा शोर हटता है, और तस्वीर साफ़ होती जाती है!",
        "words": ["EVERY", "STEP", "CLEARS", "NOISE...", "PURE", "MAGIC!"],
        "power": {"CLEARS", "MAGIC!"},
    },
    {
        "id": 7,
        "role": "finale",
        "speaker": "teacher",
        "voice": "hi-IN-MadhurNeural",
        "rate": "-6%",
        "pitch": "-6Hz",
        "hi": "बिलकुल! AI कोई पेंटर नहीं, एक डिजिटल मूर्तिकार है—जो शोर से कला तराशता है!",
        "words": ["NOT", "A", "PAINTER...", "A", "DIGITAL", "SCULPTOR!"],
        "power": {"DIGITAL", "SCULPTOR!"},
    },
]


async def synth_all():
    os.makedirs(VO_DIR, exist_ok=True)
    af_master = (
        "highpass=f=80,"
        "equalizer=f=180:t=q:w=1.2:g=3.0,"
        "equalizer=f=3200:t=q:w=1.5:g=2.5,"
        "acompressor=threshold=-18dB:ratio=3:attack=10:release=120,"
        "aecho=0.8:0.88:32:0.14"
    )
    for item in LINES:
        mp3_path = os.path.join(VO_DIR, f"l{item['id']:02d}.mp3")
        wav_path = os.path.join(VO_DIR, f"l{item['id']:02d}.wav")
        comm = edge_tts.Communicate(
            item["hi"],
            item["voice"],
            rate=item["rate"],
            pitch=item["pitch"],
        )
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


def add_pulse(buf: np.ndarray, t0: float, freq: float = 110.0, amp: float = 0.20):
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(0.28 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    f = freq * np.exp(-lt * 6.0) + 52.0
    buf[i0:i1] += amp * np.sin(2 * np.pi * f * lt) * np.exp(-lt * 8.0)


def add_whoosh(buf: np.ndarray, t0: float, dur: float = 0.30, amp: float = 0.24, seed: int = 1):
    rng = np.random.default_rng(seed)
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), int((t0 + dur) * SR))
    if i1 <= i0:
        return
    lt = np.linspace(0.0, 1.0, i1 - i0, dtype=np.float32)
    env = np.maximum(0.0, np.sin(np.pi * lt)) ** 1.5
    noise = np.convolve(rng.normal(0.0, 1.0, i1 - i0).astype(np.float32), np.ones(12) / 12.0, mode="same")
    buf[i0:i1] += amp * env * noise


def add_static_burst(buf: np.ndarray, t0: float, dur: float = 0.65, amp: float = 0.14):
    rng = np.random.default_rng(77)
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), int((t0 + dur) * SR))
    if i1 <= i0:
        return
    lt = np.linspace(0.0, 1.0, i1 - i0, dtype=np.float32)
    env = np.sin(np.pi * lt) * 0.85
    buf[i0:i1] += amp * env * rng.normal(0.0, 1.0, i1 - i0).astype(np.float32)


def add_chime(buf: np.ndarray, t0: float, freq: float = 659.25, amp: float = 0.22):
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(1.8 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    env = np.exp(-lt * 2.1)
    buf[i0:i1] += amp * env * (
        0.65 * np.sin(2 * np.pi * freq * lt)
        + 0.25 * np.sin(2 * np.pi * (freq * 1.5) * lt)
        + 0.10 * np.sin(2 * np.pi * (freq * 2.0) * lt)
    )


def main() -> None:
    asyncio.run(synth_all())

    scenes = []
    cur = 0.0
    for idx, item in enumerate(LINES):
        vo = read_wav_mono(item["vo_wav"])
        vo_dur = len(vo) / SR
        lead = 0.20 if idx == 0 else (0.45 if idx == 4 else 0.16)
        tail = 1.25 if idx == len(LINES) - 1 else (0.35 if idx in (3, 5) else 0.20)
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
            "role": item["role"],
            "speaker": item["speaker"],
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

    twist_t = round(scenes[4]["scene_start"] + 0.05, 3)
    sil_start = round(twist_t - 0.36, 3)
    reveal_t = round(scenes[5]["scene_end"] - 0.15, 3)

    # Synthwave / Curiosity Pad (A2, E3, A3, C4)
    score = (
        0.09 * np.sin(2 * np.pi * 110.00 * t)
        + 0.06 * np.sin(2 * np.pi * 164.81 * t)
        + 0.04 * np.sin(2 * np.pi * 220.00 * t)
        + 0.03 * np.sin(2 * np.pi * 261.63 * t)
    ) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.4 * t))
    score[int(max(0, sil_start) * SR) : int(twist_t * SR)] = 0.0

    ct = 0.05
    while ct < total_dur - 0.8:
        if sil_start - 0.05 <= ct <= twist_t + 0.12:
            ct += 0.35
            continue
        add_pulse(score, ct, freq=112.0 if ct < twist_t else 128.0, amp=0.18)
        ct += 0.50 if ct < twist_t else 0.42

    for idx, sc in enumerate(scenes):
        if idx > 0:
            add_whoosh(score, sc["scene_start"], 0.28, amp=0.22, seed=idx + 10)
    add_static_burst(score, scenes[3]["scene_start"] + 0.25, dur=0.70, amp=0.13)
    add_chime(score, twist_t, freq=587.33, amp=0.22)
    add_chime(score, reveal_t, freq=783.99, amp=0.25)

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
            "twist_t": twist_t,
            "reveal_t": reveal_t,
            "master_wav": MASTER_WAV,
            "scenes": scenes,
            "lip_sync_rms": lip_sync_rms,
        }, f, ensure_ascii=False, indent=2)

    print(f"Generated {MASTER_WAV} ({total_dur:.2f}s, twist_t={twist_t:.2f}s, reveal_t={reveal_t:.2f}s)")


if __name__ == "__main__":
    main()
