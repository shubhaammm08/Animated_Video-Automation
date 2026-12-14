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
STEM_WAV = os.path.join(AUDIO_DIR, "voice_sfx_stem.wav")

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


def add_pluck(buf: np.ndarray, t0: float, freq: float, dur: float = 0.70, amp: float = 0.13, seed: int = 1):
    """Organic Karplus-Strong plucked string (replaces repetitive sine-pulse thump)."""
    rng = np.random.default_rng(seed)
    i0 = max(0, int(t0 * SR))
    n_len = min(len(buf) - i0, int(dur * SR))
    if n_len <= 10:
        return
    delay = max(16, int(round(SR / freq)))
    ring = rng.uniform(-0.6, 0.6, delay).astype(np.float32)
    out = np.zeros(n_len, dtype=np.float32)
    for k in range(n_len):
        idx = k % delay
        nxt = (idx + 1) % delay
        out[k] = ring[idx]
        ring[idx] = 0.992 * 0.5 * (ring[idx] + ring[nxt])
    env = np.exp(-np.arange(n_len, dtype=np.float32) / (SR * 0.45))
    buf[i0 : i0 + n_len] += amp * out * env


def add_hat(buf: np.ndarray, t0: float, amp: float = 0.055, open_hat: bool = False, seed: int = 1):
    rng = np.random.default_rng(seed)
    dur = 0.14 if open_hat else 0.045
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(dur * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    noise = rng.normal(0.0, 1.0, i1 - i0).astype(np.float32)
    # High-pass feel via first-order difference
    hp = np.diff(noise, prepend=0.0)
    env = np.exp(-lt * (22.0 if open_hat else 75.0))
    buf[i0:i1] += amp * hp * env


def add_snare(buf: np.ndarray, t0: float, amp: float = 0.13, seed: int = 2):
    rng = np.random.default_rng(seed)
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(0.18 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    body = np.sin(2 * np.pi * (195.0 * np.exp(-lt * 18.0) + 120.0) * lt) * np.exp(-lt * 22.0)
    snap = np.diff(rng.normal(0.0, 1.0, i1 - i0).astype(np.float32), prepend=0.0) * np.exp(-lt * 28.0)
    buf[i0:i1] += amp * (0.55 * body + 0.45 * snap)


def add_impact_boom(buf: np.ndarray, t0: float, freq: float = 96.0, amp: float = 0.24):
    """Reserved strictly for 1-2 climax/twist beats."""
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(0.42 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    f = freq * np.exp(-lt * 6.5) + 42.0
    buf[i0:i1] += amp * np.sin(2 * np.pi * f * lt) * np.exp(-lt * 6.0)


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

    vo_left = np.zeros(n_total, dtype=np.float32)
    vo_right = np.zeros(n_total, dtype=np.float32)
    for sc in scenes:
        vo = read_wav_mono(sc["vo_wav"])
        i0 = int(round(sc["vo_start"] * SR))
        i1 = min(n_total, i0 + len(vo))
        seg = vo[: i1 - i0] * 0.96
        # Subtle stereo dialogue separation: Teacher -15% L, Student +15% R
        pan = -0.15 if sc["speaker"] == "teacher" else 0.15
        gL = np.sqrt(0.5 * (1.0 - pan)) * 1.38
        gR = np.sqrt(0.5 * (1.0 + pan)) * 1.38
        vo_left[i0:i1] += seg * gL
        vo_right[i0:i1] += seg * gR
    vo_track = 0.5 * (vo_left + vo_right)

    twist_t = round(scenes[4]["scene_start"] + 0.05, 3)
    sil_start = round(twist_t - 0.36, 3)
    reveal_t = round(scenes[5]["scene_end"] - 0.15, 3)

    # Check for user-supplied trending track (assets/audio/bgm_viral.mp3 or .wav)
    custom_bgm = None
    for ext in ("bgm_viral.mp3", "bgm_viral.wav"):
        cand = os.path.join(AUDIO_DIR, ext)
        if os.path.exists(cand):
            custom_bgm = cand
            break

    if custom_bgm:
        bgm_wav = os.path.join(AUDIO_DIR, "_bgm_norm.wav")
        subprocess.run(
            ["ffmpeg", "-y", "-stream_loop", "-1", "-i", custom_bgm, "-t", str(total_dur), "-ar", str(SR), "-ac", "1", bgm_wav],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        score = read_wav_mono(bgm_wav)[:n_total] * 0.55
    else:
        # Built-in Insta-Style 108 BPM Synthwave / Lo-Fi Trap Beat (copyright-free)
        score = (
            0.040 * np.sin(2 * np.pi * 110.00 * t)
            + 0.028 * np.sin(2 * np.pi * 164.81 * t)
            + 0.020 * np.sin(2 * np.pi * 220.00 * t)
        ) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.25 * t))

        arp_chords = [
            [220.00, 261.63, 329.63, 392.00],
            [174.61, 220.00, 261.63, 329.63],
            [146.83, 174.61, 220.00, 261.63],
            [164.81, 196.00, 246.94, 329.63],
        ]
        beat_step = 60.0 / 108.0 / 2.0  # 8th-note grid @ 108 BPM (~0.278s)
        ct = 0.05
        step_idx = 0
        while ct < total_dur - 0.8:
            if sil_start - 0.04 <= ct <= twist_t + 0.08:
                ct += beat_step
                step_idx += 1
                continue
            chord = arp_chords[(step_idx // 8) % len(arp_chords)]
            add_pluck(score, ct, freq=chord[step_idx % 4], dur=0.65, amp=0.11, seed=step_idx + 1)
            # Crisp 8th-note hats + snare on beats 2 & 4 after twist or hook
            add_hat(score, ct, amp=0.050, open_hat=(step_idx % 8 == 6), seed=step_idx + 100)
            if step_idx % 4 == 2:
                add_snare(score, ct, amp=0.11, seed=step_idx + 200)
            if step_idx % 8 == 0 and ct >= twist_t:
                add_impact_boom(score, ct, freq=82.0, amp=0.18)
            ct += beat_step
            step_idx += 1

    score[int(max(0, sil_start) * SR) : int(twist_t * SR)] = 0.0

    for idx, sc in enumerate(scenes):
        if idx > 0:
            add_whoosh(score, sc["scene_start"], 0.28, amp=0.19, seed=idx + 10)
    add_static_burst(score, scenes[3]["scene_start"] + 0.25, dur=0.65, amp=0.11)
    add_impact_boom(score, twist_t, freq=98.0, amp=0.22)
    add_chime(score, twist_t, freq=587.33, amp=0.20)
    add_impact_boom(score, reveal_t, freq=108.0, amp=0.24)
    add_chime(score, reveal_t, freq=783.99, amp=0.22)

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

    # Export clean Voice + Foley/SFX stem (zero BGM) for native Instagram Reels trending songs
    sfx_only = np.zeros(n_total, dtype=np.float32)
    for idx, sc in enumerate(scenes):
        if idx > 0:
            add_whoosh(sfx_only, sc["scene_start"], 0.28, amp=0.19, seed=idx + 10)
    add_static_burst(sfx_only, scenes[3]["scene_start"] + 0.25, dur=0.65, amp=0.11)
    add_impact_boom(sfx_only, twist_t, freq=98.0, amp=0.22)
    add_chime(sfx_only, twist_t, freq=587.33, amp=0.20)
    add_impact_boom(sfx_only, reveal_t, freq=108.0, amp=0.24)
    add_chime(sfx_only, reveal_t, freq=783.99, amp=0.22)

    stem_L = np.clip(vo_left + sfx_only, -0.95, 0.95)
    stem_R = np.clip(vo_right + sfx_only, -0.95, 0.95)
    stem_st = np.empty((n_total, 2), dtype=np.int16)
    stem_st[:, 0] = (stem_L * 32767.0).astype(np.int16)
    stem_st[:, 1] = (stem_R * 32767.0).astype(np.int16)
    with wave.open(STEM_WAV, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(stem_st.tobytes())

    master_L = np.clip(vo_left + score * duck, -0.95, 0.95)
    master_R = np.clip(vo_right + score * duck, -0.95, 0.95)
    stereo = np.empty((n_total, 2), dtype=np.int16)
    stereo[:, 0] = (master_L * 32767.0).astype(np.int16)
    stereo[:, 1] = (master_R * 32767.0).astype(np.int16)
    with wave.open(MASTER_WAV, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(stereo.tobytes())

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
