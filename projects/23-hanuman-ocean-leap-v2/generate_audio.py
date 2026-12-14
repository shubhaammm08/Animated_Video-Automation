"""
Studio v2 Emotional Multi-Voice Audio + Actual Indian Epic Song for Project 23:
- Hanuman: The Forgotten Strength & Leap Across the Ocean (50-60s 5-beat retention script)
- Voices:
  * Narrator: hi-IN-MadhurNeural (-3% to -7% rate, -5Hz to -6Hz pitch)
  * Humble Hanuman: hi-IN-MadhurNeural (-6% rate, -2Hz pitch)
  * Wise Elder Jambavan: hi-IN-MadhurNeural (-9% rate, -9Hz pitch)
- Actual royalty-free Indian epic song (bgm_viral.mp3) ducked under stereo dialogue,
  with 0.38s pre-leap silence drop, mountain-launch boom, Shankh, and temple bell.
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
        "speaker": "narrator",
        "voice": "hi-IN-MadhurNeural",
        "rate": "-3%",
        "pitch": "-5Hz",
        "hi": "दुनिया का सबसे शक्तिशाली योद्धा... खुद अपनी ही ताकत भूल गया था!",
        "words": ["THE", "STRONGEST", "WARRIOR...", "FORGOT", "HIS", "POWER!"],
        "power": {"STRONGEST", "FORGOT", "POWER!"},
    },
    {
        "id": 2,
        "role": "ocean_despair",
        "speaker": "narrator",
        "voice": "hi-IN-MadhurNeural",
        "rate": "-4%",
        "pitch": "-5Hz",
        "hi": "समुद्र के किनारे पूरी वानर सेना हार मान चुकी थी... सौ योजन का महासागर कौन पार करेगा?!",
        "words": ["100", "YOJANAS", "OF", "OCEAN...", "NO", "ONE", "DARED", "CROSS!"],
        "power": {"100", "OCEAN...", "DARED"},
    },
    {
        "id": 3,
        "role": "hanuman_doubt",
        "speaker": "hanuman",
        "voice": "hi-IN-MadhurNeural",
        "rate": "-6%",
        "pitch": "-1Hz",
        "hi": "मैं तो बस एक साधारण वानर हूँ, जामवंत जी...",
        "words": ["I", "AM", "JUST", "AN", "ORDINARY", "VANARA..."],
        "power": {"ORDINARY", "VANARA..."},
    },
    {
        "id": 4,
        "role": "jambavan_awaken",
        "speaker": "jambavan",
        "voice": "hi-IN-MadhurNeural",
        "rate": "-9%",
        "pitch": "-9Hz",
        "hi": "हनुमान! बचपन में तुमने सूर्य को निगल लिया था! तुम पवनपुत्र हो—जागो!",
        "words": ["HANUMAN!", "YOU", "SWALLOWED", "THE", "SUN!", "AWAKEN", "NOW!"],
        "power": {"HANUMAN!", "SUN!", "AWAKEN"},
    },
    {
        "id": 5,
        "role": "virat_leap",
        "speaker": "narrator",
        "voice": "hi-IN-MadhurNeural",
        "rate": "+3%",
        "pitch": "-6Hz",
        "hi": "और तभी हनुमान ने विराट रूप धारण किया! पर्वत काँप उठा... और जय श्री राम के साथ भरी छलांग!",
        "words": ["HE", "GREW", "MOUNTAIN-HIGH...", "JAI", "SHRI", "RAM!", "LEAP!"],
        "power": {"MOUNTAIN-HIGH...", "RAM!", "LEAP!"},
    },
    {
        "id": 6,
        "role": "finale",
        "speaker": "narrator",
        "voice": "hi-IN-MadhurNeural",
        "rate": "-7%",
        "pitch": "-6Hz",
        "hi": "जब भी जीवन का समुद्र बड़ा लगे... याद रखना, असली शक्ति तुम्हारे भीतर ही सोई है! जय बजरंगबली!",
        "words": ["YOUR", "TRUE", "POWER", "SLEEPS", "WITHIN!", "JAI", "BAJRANGBALI!"],
        "power": {"POWER", "WITHIN!", "BAJRANGBALI!"},
    },
]


async def synth_all():
    os.makedirs(VO_DIR, exist_ok=True)
    af_master = (
        "highpass=f=80,"
        "equalizer=f=180:t=q:w=1.2:g=3.2,"
        "equalizer=f=3200:t=q:w=1.5:g=2.5,"
        "acompressor=threshold=-18dB:ratio=3:attack=10:release=120,"
        "aecho=0.8:0.88:35:0.15"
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


def add_whoosh(buf: np.ndarray, t0: float, dur: float = 0.35, amp: float = 0.24, seed: int = 1):
    rng = np.random.default_rng(seed)
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), int((t0 + dur) * SR))
    if i1 <= i0:
        return
    lt = np.linspace(0.0, 1.0, i1 - i0, dtype=np.float32)
    env = np.maximum(0.0, np.sin(np.pi * lt)) ** 1.5
    noise = np.convolve(rng.normal(0.0, 1.0, i1 - i0).astype(np.float32), np.ones(12) / 12.0, mode="same")
    buf[i0:i1] += amp * env * noise


def add_launch_boom(buf: np.ndarray, t0: float, amp: float = 0.55):
    rng = np.random.default_rng(909)
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(1.6 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    env = np.exp(-lt * 2.5)
    sub = np.sin(2 * np.pi * (102.0 * np.exp(-lt * 4.5) + 34.0) * lt)
    crack = np.convolve(rng.normal(0.0, 1.0, i1 - i0).astype(np.float32), np.ones(5) / 5.0, mode="same")
    buf[i0:i1] += amp * env * (0.65 * sub + 0.35 * crack)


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


def add_bell(buf: np.ndarray, t0: float, freq: float = 528.0, amp: float = 0.20):
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(2.4 * SR))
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
        lead = 0.25 if idx == 0 else (0.50 if idx == 4 else 0.22)
        tail = 1.60 if idx == len(LINES) - 1 else (0.65 if idx == 4 else 0.35)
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

    vo_left = np.zeros(n_total, dtype=np.float32)
    vo_right = np.zeros(n_total, dtype=np.float32)
    for sc in scenes:
        vo = read_wav_mono(sc["vo_wav"])
        i0 = int(round(sc["vo_start"] * SR))
        i1 = min(n_total, i0 + len(vo))
        seg = vo[: i1 - i0] * 1.18  # +1.5 to +2 dB dialogue boost
        pan = -0.14 if sc["speaker"] == "hanuman" else (0.14 if sc["speaker"] == "jambavan" else 0.0)
        gL = np.sqrt(0.5 * (1.0 - pan)) * 1.38
        gR = np.sqrt(0.5 * (1.0 + pan)) * 1.38
        vo_left[i0:i1] += seg * gL
        vo_right[i0:i1] += seg * gR
    vo_track = 0.5 * (vo_left + vo_right)

    leap_t = round(scenes[4]["scene_start"] + 0.08, 3)
    sil_start = round(leap_t - 0.38, 3)

    bgm_mp3 = os.path.join(AUDIO_DIR, "bgm_viral.mp3")
    if os.path.exists(bgm_mp3):
        bgm_wav = os.path.join(AUDIO_DIR, "_bgm_norm.wav")
        subprocess.run(
            ["ffmpeg", "-y", "-stream_loop", "-1", "-i", bgm_mp3, "-t", str(total_dur), "-ar", str(SR), "-ac", "1", bgm_wav],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        score = read_wav_mono(bgm_wav)[:n_total] * 0.18  # Very subtle music bed under crystal-clear dialogue
    else:
        t = np.arange(n_total, dtype=np.float32) / SR
        score = 0.05 * np.sin(2 * np.pi * 73.42 * t)

    score[int(max(0, sil_start) * SR) : int(leap_t * SR)] = 0.0

    for idx, sc in enumerate(scenes):
        if idx > 0:
            add_whoosh(score, sc["scene_start"], 0.32, amp=0.22, seed=idx + 10)
    add_bell(score, 0.04, freq=528.0, amp=0.18)
    add_launch_boom(score, leap_t, amp=0.55)
    add_shankh(score, leap_t + 0.14, dur=2.1, amp=0.18)
    add_bell(score, scenes[5]["scene_start"] + 0.12, freq=528.0, amp=0.22)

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
        if rms > 0.015:
            duck[s0:s1] = 0.14  # ~10-12% under speech
    duck = np.convolve(duck, np.ones(900, dtype=np.float32) / 900.0, mode="same")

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
            "leap_t": leap_t,
            "master_wav": MASTER_WAV,
            "scenes": scenes,
            "lip_sync_rms": lip_sync_rms,
        }, f, ensure_ascii=False, indent=2)

    print(f"Generated {MASTER_WAV} ({total_dur:.2f}s, leap_t={leap_t:.2f}s)")


if __name__ == "__main__":
    main()
