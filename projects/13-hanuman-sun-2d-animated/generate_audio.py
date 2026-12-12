"""
Generate retention-paced Hindi narration (edge-tts) + psychology-engineered
soundtrack (hook impact, rising tabla/drone tension, 0.35s silence drop,
thunder/whoosh Foley, and RMS sidechain ducking) for Project 13:
Baal Hanuman & The Sun (Articulated 2D Animation).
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
        "text": "क्या आपने सुना? एक नन्हे वानर ने सूरज को ही आम समझकर निगल लिया!",
        "en": "Have you heard? A tiny monkey mistook the Sun for a mango—and swallowed it!",
    },
    {
        "id": 2,
        "text": "भूखे बाल हनुमान ने आसमान की ओर ऐसी छलांग लगाई कि बादल भी पीछे छूट गए!",
        "en": "Hungry Baal Hanuman leaped so high into the sky that even the clouds fell behind!",
    },
    {
        "id": 3,
        "text": "सूरज की तेज गर्मी से देवता घबरा गए, पर नन्हे हनुमान मुस्कुराते हुए आगे बढ़ते रहे!",
        "en": "The gods trembled at the Sun's heat, yet little Hanuman smiled and flew closer!",
    },
    {
        "id": 4,
        "text": "तभी इंद्रदेव ने अपना वज्र चलाया... और पूरे ब्रह्मांड में सन्नाटा छा गया!",
        "en": "Then Lord Indra hurled his thunderbolt... and silence fell across the universe!",
    },
    {
        "id": 5,
        "text": "पर पवनपुत्र की शक्ति देख देवताओं ने उन्हें अमर वरदान दिया! जय बजरंगबली!",
        "en": "Seeing his boundless power, the gods blessed him with immortality! Jai Bajrangbali!",
    },
]


async def synth_all():
    os.makedirs(VO_DIR, exist_ok=True)
    for item in LINES:
        mp3_path = os.path.join(VO_DIR, f"l{item['id']:02d}.mp3")
        wav_path = os.path.join(VO_DIR, f"l{item['id']:02d}.wav")
        comm = edge_tts.Communicate(item["text"], VOICE, rate="+6%", pitch="+2Hz")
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
    noise = rng.normal(0.0, 1.0, i1 - i0).astype(np.float32)
    # Simple moving-average lowpass sweep
    k = np.ones(18, dtype=np.float32) / 18.0
    smooth = np.convolve(noise, k, mode="same")
    sweep = np.sin(2 * np.pi * (180.0 + 620.0 * lt) * (lt * dur))
    buf[i0:i1] += amp * env * (0.65 * smooth + 0.35 * sweep)


def add_bell(buf: np.ndarray, t0: float, freq: float = 880.0, dur: float = 1.6, amp: float = 0.16):
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), int((t0 + dur) * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    env = np.exp(-lt * 2.6)
    tone = (
        0.65 * np.sin(2 * np.pi * freq * lt)
        + 0.25 * np.sin(2 * np.pi * (freq * 2.0) * lt)
        + 0.10 * np.sin(2 * np.pi * (freq * 2.76) * lt)
    )
    buf[i0:i1] += amp * env * tone


def add_thunder_crack(buf: np.ndarray, t0: float, amp: float = 0.50):
    rng = np.random.default_rng(999)
    dur = 1.15
    i0 = max(0, int(t0 * SR))
    i1 = min(len(buf), int((t0 + dur) * SR))
    if i1 <= i0:
        return
    lt = np.arange(i1 - i0, dtype=np.float32) / SR
    env = np.exp(-lt * 4.2)
    sub = np.sin(2 * np.pi * (85.0 * np.exp(-lt * 5.0) + 38.0) * lt)
    crack = np.convolve(rng.normal(0.0, 1.0, i1 - i0).astype(np.float32), np.ones(6) / 6.0, mode="same")
    buf[i0:i1] += amp * env * (0.65 * sub + 0.45 * crack)


def build_score_and_foley(total_dur: float, scenes: list) -> np.ndarray:
    n = int(round(total_dur * SR))
    t = np.arange(n, dtype=np.float32) / SR
    score = np.zeros(n, dtype=np.float32)

    # Silence drop window in Scene 4 right before Vajra impact
    s4_start = scenes[3]["scene_start"]
    s4_dur = scenes[3]["scene_dur"]
    silence_start = s4_start + s4_dur * 0.48
    vajra_hit = silence_start + 0.38

    # 1. Sub-bass tension drone + warm harmonic pad (C3 + G3 + C4)
    drone = (
        0.09 * np.sin(2 * np.pi * 130.81 * t)
        + 0.05 * np.sin(2 * np.pi * 196.00 * t)
        + 0.03 * np.sin(2 * np.pi * 261.63 * t)
    )
    # Mute drone during strategic silence drop
    sil_i0 = int(silence_start * SR)
    sil_i1 = int(vajra_hit * SR)
    drone_env = np.ones(n, dtype=np.float32)
    drone_env[sil_i0:sil_i1] = 0.0
    score += drone * drone_env

    # 2. Energetic dholak/tabla pulse (accelerates slightly in Scene 2-3, drops in Scene 4 silence)
    cur_t = 0.10
    while cur_t < total_dur - 0.5:
        if silence_start - 0.05 <= cur_t <= vajra_hit + 0.15:
            cur_t += 0.35
            continue
        i0 = int(cur_t * SR)
        i1 = min(n, i0 + int(0.16 * SR))
        lt = np.arange(i1 - i0, dtype=np.float32) / SR
        freq = 125.0 * np.exp(-lt * 14.0) + 58.0
        beat = 0.17 * np.sin(2 * np.pi * freq * lt) * np.exp(-lt * 16.0)
        score[i0:i1] += beat
        step = 0.36 if scenes[1]["scene_start"] <= cur_t <= scenes[3]["scene_start"] else 0.44
        cur_t += step

    # 3. Frame-accurate Foley cues
    add_bell(score, 0.02, freq=987.77, dur=1.4, amp=0.18)          # 0.0s Hook bell
    add_whoosh(score, 0.05, 0.45, amp=0.25, seed=11)               # 0.05s Hook whoosh
    add_whoosh(score, scenes[1]["scene_start"] + 0.1, 0.65, 0.28, seed=22)  # Leap up
    add_whoosh(score, scenes[2]["scene_start"] + 0.2, 0.55, 0.22, seed=33)  # Solar wind
    add_thunder_crack(score, vajra_hit, amp=0.55)                  # Vajra impact!
    add_bell(score, scenes[4]["scene_start"] + 0.15, freq=523.25, dur=2.2, amp=0.22)  # Divine blessing

    fade_out = int(0.6 * SR)
    score[-fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)
    return score, vajra_hit


def main() -> None:
    asyncio.run(synth_all())

    scenes = []
    cur = 0.0
    for idx, item in enumerate(LINES):
        vo = read_wav_mono(item["vo_wav"])
        vo_dur = len(vo) / SR
        lead = 0.25 if idx == 0 else 0.22
        tail = 0.90 if idx == len(LINES) - 1 else 0.45
        sc_start = round(cur, 3)
        vo_start = round(cur + lead, 3)
        sc_dur = round(lead + vo_dur + tail, 3)
        sc_end = round(sc_start + sc_dur, 3)
        scenes.append({
            "id": item["id"],
            "text": item["text"],
            "en": item["en"],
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

    vo_track = np.zeros(n_total, dtype=np.float32)
    for sc in scenes:
        vo = read_wav_mono(sc["vo_wav"])
        i0 = int(round(sc["vo_start"] * SR))
        i1 = min(n_total, i0 + len(vo))
        vo_track[i0:i1] += vo[: i1 - i0] * 0.95

    # Compute smooth sidechain ducking envelope from VO RMS
    win = int(SR / FPS)
    n_frames = int(round(total_dur * FPS))
    lip_sync_rms = []
    duck = np.ones(n_total, dtype=np.float32)
    for fidx in range(n_frames):
        s0 = int(fidx * win)
        s1 = min(n_total, s0 + win)
        if s1 > s0:
            rms = float(np.sqrt(np.mean(vo_track[s0:s1] ** 2)))
        else:
            rms = 0.0
        norm_rms = min(1.0, rms / 0.16)
        lip_sync_rms.append(round(norm_rms, 3))
        if norm_rms > 0.08:
            duck[s0:s1] = 0.38

    # Smooth ducking transitions
    duck = np.convolve(duck, np.ones(1200, dtype=np.float32) / 1200.0, mode="same")

    score, vajra_hit = build_score_and_foley(total_dur, scenes)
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
            "vajra_hit": round(vajra_hit, 3),
            "master_wav": MASTER_WAV,
            "scenes": scenes,
            "lip_sync_rms": lip_sync_rms,
        }, f, ensure_ascii=False, indent=2)

    print(f"Generated {MASTER_WAV} ({total_dur:.2f}s, {n_frames} frames, vajra_hit={vajra_hit:.2f}s)")


if __name__ == "__main__":
    main()
