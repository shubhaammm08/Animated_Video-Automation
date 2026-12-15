"""
Studio v2 Script-Driven 3-Voice Audio + Indian Lo-Fi Song for Project 25:
- Reads scenes, phrases, and Hinglish caption words directly from script.json
- Cast:
  * narrator: hi-IN-SwaraNeural (Warm Storyteller)
  * student: hi-IN-SwaraNeural (+6Hz bright curious student, +16% R)
  * teacher: hi-IN-MadhurNeural (Warm deep mentor, -16% L)
- Ducks actual Indian Lo-Fi song (bgm_viral.mp3) under stereo dialogue, with
  0.36s silence drop before Temperature twist, whooshes, and UI chimes.
"""
import asyncio
import json
import os
import subprocess
import wave
import numpy as np
import edge_tts

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCRIPT_PATH = os.path.join(BASE_DIR, "script.json")
AUDIO_DIR = os.path.join(BASE_DIR, "assets", "audio")
VO_DIR = os.path.join(AUDIO_DIR, "vo")
TIMING_PATH = os.path.join(AUDIO_DIR, "timing.json")
MASTER_WAV = os.path.join(AUDIO_DIR, "master_mix.wav")

SR = 44100
FPS = 30

EQ_PROFILES = {
    "narrator": (
        "highpass=f=80,"
        "equalizer=f=220:t=q:w=1.2:g=3.5,"
        "equalizer=f=3200:t=q:w=1.4:g=2.2,"
        "acompressor=threshold=-18dB:ratio=3:attack=10:release=120,"
        "aecho=0.8:0.88:36:0.15"
    ),
    "student": (
        "highpass=f=110,"
        "equalizer=f=3000:t=q:w=1.4:g=3.2,"
        "acompressor=threshold=-18dB:ratio=3:attack=8:release=100,"
        "aecho=0.8:0.85:18:0.08"
    ),
    "teacher": (
        "highpass=f=75,"
        "equalizer=f=170:t=q:w=1.2:g=3.6,"
        "equalizer=f=2900:t=q:w=1.4:g=2.4,"
        "acompressor=threshold=-18dB:ratio=3:attack=10:release=120,"
        "aecho=0.8:0.86:26:0.12"
    ),
}

VOICE_CAST = {
    "narrator": "hi-IN-SwaraNeural",
    "student": "hi-IN-SwaraNeural",
    "teacher": "hi-IN-MadhurNeural",
}


def read_wav_mono(path: str) -> np.ndarray:
    with wave.open(path, "rb") as wf:
        frames = wf.readframes(wf.getnframes())
    return np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0


async def synth_all(lines):
    os.makedirs(VO_DIR, exist_ok=True)
    for item in lines:
        af = EQ_PROFILES[item["speaker"]]
        voice = VOICE_CAST[item["speaker"]]
        for pidx, ph in enumerate(item["phrases"]):
            mp3_p = os.path.join(VO_DIR, f"l{item['id']:02d}_p{pidx}.mp3")
            wav_p = os.path.join(VO_DIR, f"l{item['id']:02d}_p{pidx}.wav")
            comm = edge_tts.Communicate(ph["text"], voice, rate=ph["rate"], pitch=ph["pitch"])
            await comm.save(mp3_p)
            subprocess.run(
                ["ffmpeg", "-y", "-i", mp3_p, "-af", af, "-ar", str(SR), "-ac", "1", wav_p],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            seg = read_wav_mono(wav_p) * ph["gain"]
            nz = np.where(np.abs(seg) > 0.015)[0]
            if len(nz) > 0:
                seg = seg[max(0, nz[0] - 800) : min(len(seg), nz[-1] + 1200)]
            ph["seg"] = seg


def add_whoosh(buf: np.ndarray, t0: float, dur: float = 0.30, amp: float = 0.20, seed: int = 1):
    rng = np.random.default_rng(seed)
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), int((t0 + dur) * SR))
    if i1 <= i0:
        return
    lt = np.linspace(0.0, 1.0, i1 - i0, dtype=np.float32)
    env = np.maximum(0.0, np.sin(np.pi * lt)) ** 1.5
    noise = np.convolve(rng.normal(0.0, 1.0, i1 - i0).astype(np.float32), np.ones(12) / 12.0, mode="same")
    buf[i0:i1] += amp * env * noise


def add_pop_boom(buf: np.ndarray, t0: float, amp: float = 0.32):
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(0.45 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    sub = np.sin(2 * np.pi * (120.0 * np.exp(-lt * 6.0) + 45.0) * lt)
    buf[i0:i1] += amp * sub * np.exp(-lt * 5.0)


def add_chime(buf: np.ndarray, t0: float, freq: float = 659.25, amp: float = 0.20):
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), i0 + int(1.6 * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    env = np.exp(-lt * 2.2)
    buf[i0:i1] += amp * env * (
        0.65 * np.sin(2 * np.pi * freq * lt)
        + 0.25 * np.sin(2 * np.pi * (freq * 1.5) * lt)
        + 0.10 * np.sin(2 * np.pi * (freq * 2.0) * lt)
    )


def main() -> None:
    with open(SCRIPT_PATH, "r", encoding="utf-8") as f:
        script_data = json.load(f)
    lines = script_data["scenes"]
    climax_idx = script_data["climax_silence_drop_scene"] - 1

    asyncio.run(synth_all(lines))

    scenes = []
    cur = 0.0
    for idx, item in enumerate(lines):
        lead = 0.22 if idx == 0 else (0.44 if idx == climax_idx else 0.16)
        tail = 1.25 if idx == len(lines) - 1 else (0.45 if idx == climax_idx else 0.24)
        sc_start = round(cur, 3)
        vo_cursor = cur + lead

        timed_words = []
        phrase_parts = []
        for ph in item["phrases"]:
            seg = ph["seg"]
            seg_dur = len(seg) / SR
            words = ph["words"]
            pw = set(ph.get("power", []))
            step = seg_dur / max(1, len(words))
            for wi, wtxt in enumerate(words):
                timed_words.append({
                    "word": wtxt,
                    "is_power": wtxt in pw,
                    "start": round(vo_cursor + wi * step, 3),
                    "end": round(vo_cursor + (wi + 1) * step, 3),
                })
            phrase_parts.append(seg)
            if ph["gap"] > 0:
                phrase_parts.append(np.zeros(int(ph["gap"] * SR), dtype=np.float32))
            vo_cursor += seg_dur + ph["gap"]

        vo_arr = np.concatenate(phrase_parts)
        vo_dur = len(vo_arr) / SR
        sc_dur = round(lead + vo_dur + tail, 3)
        sc_end = round(sc_start + sc_dur, 3)

        scenes.append({
            "id": item["id"],
            "role": item["role"],
            "speaker": item["speaker"],
            "words": timed_words,
            "vo_arr": vo_arr,
            "vo_start": round(sc_start + lead, 3),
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
        seg = sc.pop("vo_arr") * 1.15
        i0 = int(round(sc["vo_start"] * SR))
        i1 = min(n_total, i0 + len(seg))
        pan = -0.16 if sc["speaker"] == "teacher" else (0.16 if sc["speaker"] == "student" else 0.0)
        gL = np.sqrt(0.5 * (1.0 - pan)) * 1.38
        gR = np.sqrt(0.5 * (1.0 + pan)) * 1.38
        vo_left[i0:i1] += seg[: i1 - i0] * gL
        vo_right[i0:i1] += seg[: i1 - i0] * gR
    vo_track = 0.5 * (vo_left + vo_right)

    temp_t = round(scenes[climax_idx]["scene_start"] + 0.06, 3)
    sil_start = round(temp_t - 0.36, 3)

    bgm_mp3 = os.path.join(AUDIO_DIR, "bgm_viral.mp3")
    if os.path.exists(bgm_mp3):
        bgm_wav = os.path.join(AUDIO_DIR, "_bgm_norm.wav")
        subprocess.run(
            ["ffmpeg", "-y", "-stream_loop", "-1", "-i", bgm_mp3, "-t", str(total_dur), "-ar", str(SR), "-ac", "1", bgm_wav],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        raw = read_wav_mono(bgm_wav)[:n_total]
        score = np.zeros(n_total, dtype=np.float32)
        score[: len(raw)] = raw * 0.25
    else:
        t = np.arange(n_total, dtype=np.float32) / SR
        score = 0.04 * np.sin(2 * np.pi * 110.0 * t)

    score[int(max(0, sil_start) * SR) : int(temp_t * SR)] = 0.0

    for idx, sc in enumerate(scenes):
        if idx > 0:
            add_whoosh(score, sc["scene_start"], 0.28, amp=0.18, seed=idx + 10)
    add_chime(score, 0.04, freq=587.33, amp=0.14)
    add_pop_boom(score, temp_t, amp=0.32)
    add_chime(score, temp_t + 0.08, freq=783.99, amp=0.20)
    add_chime(score, scenes[-1]["scene_start"] + 0.12, freq=659.25, amp=0.16)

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
            duck[s0:s1] = 0.12  # ~12% under dialogue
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
            "temp_t": temp_t,
            "master_wav": MASTER_WAV,
            "scenes": scenes,
            "lip_sync_rms": lip_sync_rms,
        }, f, ensure_ascii=False, indent=2)

    print(f"Generated {MASTER_WAV} ({total_dur:.2f}s, temp_t={temp_t:.2f}s)")


if __name__ == "__main__":
    main()
