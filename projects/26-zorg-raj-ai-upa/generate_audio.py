"""
Studio v2 Script-Driven 3-Voice Audio + Clean Single Rap Instrumental for Project 26:
- Zorg-7 (Literal Polite Alien) & Raj (Over-Confident Bro-Podcast Local) + Female Narrator
- Clean Single-Song Mix: Voice + one pure Rap/Hip-Hop instrumental (~14% ducked)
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
    "zorg": (
        "highpass=f=120,"
        "equalizer=f=2400:t=q:w=1.4:g=3.5,"
        "acompressor=threshold=-18dB:ratio=3:attack=8:release=100,"
        "aecho=0.8:0.85:16:0.08"
    ),
    "raj": (
        "highpass=f=70,"
        "equalizer=f=145:t=q:w=1.1:g=4.2,"
        "equalizer=f=3400:t=q:w=1.4:g=1.8,"
        "acompressor=threshold=-17dB:ratio=3.5:attack=10:release=110,"
        "aecho=0.8:0.86:24:0.10"
    ),
}

VOICE_CAST = {
    "narrator": "hi-IN-SwaraNeural",
    "zorg": "hi-IN-MadhurNeural",
    "raj": "mr-IN-ManoharNeural",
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


def main() -> None:
    with open(SCRIPT_PATH, "r", encoding="utf-8") as f:
        script_data = json.load(f)
    lines = script_data["scenes"]
    climax_idx = script_data["climax_silence_drop_scene"] - 1

    asyncio.run(synth_all(lines))

    scenes = []
    cur = 0.0
    for idx, item in enumerate(lines):
        lead = 0.22 if idx == 0 else (0.38 if idx == climax_idx else 0.16)
        tail = 1.25 if idx == len(lines) - 1 else (0.40 if idx == climax_idx else 0.22)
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
        pan = -0.16 if sc["speaker"] == "zorg" else (0.16 if sc["speaker"] == "raj" else 0.0)
        gL = np.sqrt(0.5 * (1.0 - pan)) * 1.38
        gR = np.sqrt(0.5 * (1.0 + pan)) * 1.38
        vo_left[i0:i1] += seg[: i1 - i0] * gL
        vo_right[i0:i1] += seg[: i1 - i0] * gR
    vo_track = 0.5 * (vo_left + vo_right)

    reveal_t = round(scenes[climax_idx]["scene_start"] + 0.06, 3)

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
            duck[s0:s1] = 0.14  # ~14% subtle rap beat under dialogue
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
            "reveal_t": reveal_t,
            "master_wav": MASTER_WAV,
            "scenes": scenes,
            "lip_sync_rms": lip_sync_rms,
        }, f, ensure_ascii=False, indent=2)

    print(f"Generated {MASTER_WAV} ({total_dur:.2f}s, reveal_t={reveal_t:.2f}s)")


if __name__ == "__main__":
    main()
