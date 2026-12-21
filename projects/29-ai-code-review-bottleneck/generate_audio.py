"""
Project 29: The AI Code Review Bottleneck — Audio Pipeline
- 3 distinct English edge-tts voices for vibe_coder, senior_dev, and ai_agent
- Subtle upbeat lo-fi / quirky suspense BGM (~14% vol), cut dead at 0:09, swell at 0:55, cut dead at 1:12
- 5 synthesized SFX:
  1) Vine Boom / Record Scratch at ~0:09
  2) Windows Error Ding at ~0:36
  3) Crickets at ~0:47
  4) Notification spam at ~0:58
  5) Emergency Siren cut off abruptly at 1:12
- Exports assets/audio/master_mix.wav (75.0s, -14 LUFS) and assets/audio/timing.json (words, scenes, 30fps lip_sync_rms)
"""

import asyncio
import json
import os
import re
import subprocess
import wave
import numpy as np
import edge_tts

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCRIPT_PATH = os.path.join(BASE_DIR, "script.json")
AUDIO_DIR = os.path.join(BASE_DIR, "assets", "audio")
VO_DIR = os.path.join(AUDIO_DIR, "vo")
SFX_DIR = os.path.join(AUDIO_DIR, "sfx")
RAW_WAV = os.path.join(AUDIO_DIR, "master_mix_raw.wav")
MASTER_WAV = os.path.join(AUDIO_DIR, "master_mix.wav")
TIMING_PATH = os.path.join(AUDIO_DIR, "timing.json")

SR = 44100
FPS = 30

SPEAKER_VOICES = {
    "vibe_coder": "en-US-RogerNeural",       # Lively, upbeat male
    "senior_dev": "en-US-ChristopherNeural", # Deep, tired, deadpan authority male
    "ai_agent": "en-US-EmmaNeural",          # Cheerful, bright female
}


def read_wav_mono(path: str) -> np.ndarray:
    with wave.open(path, "rb") as wf:
        frames = wf.readframes(wf.getnframes())
    return np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0


def write_wav_mono(path: str, buf: np.ndarray, sr: int = SR) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pcm = (np.clip(buf, -0.99, 0.99) * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


async def synth_phrases(script: dict) -> list[dict]:
    os.makedirs(VO_DIR, exist_ok=True)
    tasks = []
    phrase_records = []

    for sc in script["scenes"]:
        speaker = sc["speaker"]
        voice = SPEAKER_VOICES[speaker]
        for p_idx, ph in enumerate(sc["phrases"]):
            pid = f"s{sc['id']:02d}_p{p_idx+1:02d}_{speaker}"
            mp3_path = os.path.join(VO_DIR, f"{pid}.mp3")
            wav_path = os.path.join(VO_DIR, f"{pid}.wav")
            rate = ph.get("rate", "+0%")
            pitch = ph.get("pitch", "+0Hz")
            rec = {
                "pid": pid,
                "scene_id": sc["id"],
                "speaker": speaker,
                "voice": voice,
                "text": ph["text"],
                "words": ph["words"],
                "caption_chunks": ph.get("caption_chunks", []),
                "power": ph.get("power", []),
                "target_start": float(ph["start_sec"]),
                "target_end": float(ph["end_sec"]),
                "gain": float(ph.get("gain", 1.1)),
                "mp3_path": mp3_path,
                "wav_path": wav_path,
            }
            phrase_records.append(rec)
            comm = edge_tts.Communicate(ph["text"], voice, rate=rate, pitch=pitch)
            tasks.append(comm.save(mp3_path))

    await asyncio.gather(*tasks)

    # Convert to 44.1kHz mono WAV and fit within target slot if needed
    for rec in phrase_records:
        tmp_wav = rec["wav_path"].replace(".wav", "_tmp.wav")
        subprocess.run(
            ["ffmpeg", "-y", "-i", rec["mp3_path"], "-ar", str(SR), "-ac", "1", tmp_wav],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        # Trim leading/trailing silence slightly
        raw = read_wav_mono(tmp_wav)
        nz = np.where(np.abs(raw) > 0.008)[0]
        if len(nz) > 0:
            i0 = max(0, int(nz[0]) - int(0.03 * SR))
            i1 = min(len(raw), int(nz[-1]) + int(0.05 * SR))
            raw = raw[i0:i1]
        write_wav_mono(tmp_wav, raw)

        actual_dur = len(raw) / SR
        max_dur = max(0.5, rec["target_end"] - rec["target_start"])
        if actual_dur > max_dur:
            tempo = min(1.35, actual_dur / max_dur)
            subprocess.run(
                [
                    "ffmpeg", "-y", "-i", tmp_wav,
                    "-filter:a", f"atempo={tempo:.4f}",
                    "-ar", str(SR), "-ac", "1", rec["wav_path"],
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            os.remove(tmp_wav)
        else:
            os.replace(tmp_wav, rec["wav_path"])

        final_vo = read_wav_mono(rec["wav_path"])
        rec["vo_dur"] = round(len(final_vo) / SR, 3)

    return phrase_records


# --- Procedural SFX Synthesizers ---

def synth_vine_boom_record_scratch() -> np.ndarray:
    """0:09 - Quick vinyl record scratch into heavy sub-bass Vine Boom."""
    dur = 1.15
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    out = np.zeros(n, dtype=np.float32)

    # Record scratch (0.00 - 0.16s)
    sc_n = int(0.16 * SR)
    tsc = np.arange(sc_n, dtype=np.float32) / SR
    scratch_freq = 1350.0 * np.exp(-tsc * 14.0) + 180.0 * np.sin(2 * np.pi * 45.0 * tsc)
    phase = 2 * np.pi * np.cumsum(scratch_freq) / SR
    scratch = 0.38 * np.sin(phase) * np.exp(-tsc * 10.0)
    rng = np.random.default_rng(42)
    scratch += 0.12 * rng.normal(0.0, 1.0, sc_n).astype(np.float32) * np.exp(-tsc * 16.0)
    out[:sc_n] += scratch

    # Vine Boom (starts at 0.08s)
    b0 = int(0.08 * SR)
    tb = np.arange(n - b0, dtype=np.float32) / SR
    f_boom = 115.0 * np.exp(-tb * 7.5) + 36.0
    p_boom = 2 * np.pi * np.cumsum(f_boom) / SR
    boom = np.tanh(1.6 * np.sin(p_boom)) * np.exp(-tb * 3.4)
    # Initial transient thump
    thump = 0.45 * np.sin(2 * np.pi * 160.0 * tb) * np.exp(-tb * 38.0)
    out[b0:] += 0.72 * boom + thump
    return np.clip(out, -0.95, 0.95)


def synth_windows_error_ding() -> np.ndarray:
    """0:36 - Classic crisp Windows-style two-tone error ding."""
    dur = 0.75
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    out = np.zeros(n, dtype=np.float32)

    # First low-mid alert tone (0.00 - 0.11s)
    n1 = int(0.11 * SR)
    t1 = np.arange(n1, dtype=np.float32) / SR
    tone1 = (
        0.55 * np.sin(2 * np.pi * 440.0 * t1)
        + 0.30 * np.sin(2 * np.pi * 622.25 * t1)  # tritone tension
        + 0.15 * np.sin(2 * np.pi * 880.0 * t1)
    ) * np.exp(-t1 * 18.0)
    out[:n1] += 0.55 * tone1

    # Second bright bell ding (0.09s - end)
    i2 = int(0.09 * SR)
    t2 = np.arange(n - i2, dtype=np.float32) / SR
    tone2 = (
        0.60 * np.sin(2 * np.pi * 783.99 * t2)
        + 0.28 * np.sin(2 * np.pi * 1567.98 * t2)
        + 0.12 * np.sin(2 * np.pi * 2351.97 * t2)
    ) * np.exp(-t2 * 5.8)
    out[i2:] += 0.62 * tone2
    return np.clip(out, -0.95, 0.95)


def synth_crickets() -> np.ndarray:
    """0:47 - Comedic cricket chirps during Senior Dev deadpan stare."""
    dur = 2.40
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    out = np.zeros(n, dtype=np.float32)

    # Two bursts of 4 pulses each
    burst_starts = [0.05, 0.95, 1.80]
    for bs in burst_starts:
        for k in range(4):
            p_start = bs + k * 0.055
            p_dur = 0.032
            i0 = int(p_start * SR)
            i1 = min(n, i0 + int(p_dur * SR))
            if i1 <= i0:
                continue
            lt = np.arange(i1 - i0, dtype=np.float32) / SR
            win = np.sin(np.pi * lt / p_dur) ** 1.2
            chirp = (
                0.70 * np.sin(2 * np.pi * 4250.0 * lt)
                + 0.30 * np.sin(2 * np.pi * 8500.0 * lt)
            ) * win
            out[i0:i1] += 0.32 * chirp

    return np.clip(out, -0.95, 0.95)


def synth_notification_spam() -> np.ndarray:
    """0:58 - Rapid-fire Slack/CI notification spam on 19 failing checks."""
    dur = 1.95
    n = int(dur * SR)
    out = np.zeros(n, dtype=np.float32)

    # 11 rapid overlapping notification pings
    ping_times = [0.00, 0.14, 0.27, 0.38, 0.48, 0.57, 0.65, 0.74, 0.85, 0.98, 1.15]
    freqs = [880.0, 1046.5, 1174.7, 987.8, 1318.5, 1568.0, 1174.7, 1396.9, 1568.0, 1760.0, 1046.5]
    for idx, (pt, f) in enumerate(zip(ping_times, freqs)):
        i0 = int(pt * SR)
        pdur = 0.28
        i1 = min(n, i0 + int(pdur * SR))
        if i1 <= i0:
            continue
        lt = np.arange(i1 - i0, dtype=np.float32) / SR
        ping = (
            0.65 * np.sin(2 * np.pi * f * lt)
            + 0.35 * np.sin(2 * np.pi * (f * 1.5) * lt)
        ) * np.exp(-lt * 14.0)
        # Slight pitch-up pop at start
        pop = 0.25 * np.sin(2 * np.pi * (f * 0.6) * lt) * np.exp(-lt * 45.0)
        out[i0:i1] += 0.36 * (ping + pop)

    return np.clip(out, -0.95, 0.95)


def synth_emergency_siren_cutoff() -> np.ndarray:
    """~1:12 - Loud emergency klaxon/siren that cuts off dead abruptly at 72.0s."""
    dur = 1.60  # Placed at 70.40s -> cuts off dead at 72.00s!
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR

    # Classic sweeping klaxon siren (520Hz <-> 940Hz)
    sweep = 730.0 + 210.0 * np.sin(2 * np.pi * 2.6 * t - np.pi / 2)
    phase = 2 * np.pi * np.cumsum(sweep) / SR
    # Rich odd harmonics for urgent alarm character
    siren = (
        0.65 * np.sin(phase)
        + 0.25 * np.sin(2 * phase)
        + 0.15 * np.sin(3 * phase)
    )
    # Quick ramp-in over 0.12s, then HARD abrupt cutoff at the end!
    env = np.minimum(1.0, t / 0.12)
    out = 0.55 * siren * env
    # Hard 2ms micro-declick at exact end so there's no speaker pop, still feels abruptly cut off
    fade_end = int(0.002 * SR)
    out[-fade_end:] *= np.linspace(1.0, 0.0, fade_end, dtype=np.float32)
    return np.clip(out, -0.95, 0.95)


# --- Subtle Upbeat Lo-Fi / Quirky Suspense BGM ---

def synth_bgm(total_dur: float) -> np.ndarray:
    """
    Generate 75s subtle upbeat lo-fi / quirky suspense BGM:
    - 0.00s - 9.00s: ~14% volume
    - 9.00s - 55.00s: CUT DEAD (0.0) for comedic contrast
    - 55.00s - 72.00s: Swell slightly (~18% volume) for CI meltdown
    - 72.00s - 75.00s: CUT DEAD (0.0) with emergency siren cutoff
    """
    n = int(round(total_dur * SR))
    t = np.arange(n, dtype=np.float32) / SR
    bgm = np.zeros(n, dtype=np.float32)

    # 96 BPM -> 1 beat = 0.625s, 1 bar (4 beats) = 2.50s
    beat = 0.625
    # Quirky lo-fi minor/suspense progression (Am9 -> Fmaj7 -> Dm9 -> E7sus4)
    chords = [
        [220.00, 261.63, 329.63, 392.00, 493.88],  # Am9
        [174.61, 220.00, 261.63, 329.63],          # Fmaj7
        [146.83, 220.00, 261.63, 329.63],          # Dm9
        [164.81, 220.00, 246.94, 293.66],          # E7sus4
    ]
    bass_notes = [110.00, 87.31, 73.42, 82.41]

    bar_dur = 4 * beat
    n_bars = int(np.ceil(total_dur / bar_dur))
    rng = np.random.default_rng(7)

    for b in range(n_bars):
        b_start = b * bar_dur
        chord = chords[b % len(chords)]
        bass_f = bass_notes[b % len(bass_notes)]

        # Soft Rhodes chord pad (hit on beat 1 and syncopated beat 2.5)
        for offset, vel in [(0.0, 1.0), (1.5 * beat, 0.72)]:
            i0 = int((b_start + offset) * SR)
            c_dur = 1.45 * beat
            i1 = min(n, i0 + int(c_dur * SR))
            if i1 <= i0:
                continue
            lt = np.arange(i1 - i0, dtype=np.float32) / SR
            env = np.minimum(1.0, lt / 0.025) * np.exp(-lt * 1.8)
            pad = np.zeros(i1 - i0, dtype=np.float32)
            for freq in chord:
                pad += np.sin(2 * np.pi * freq * lt) + 0.15 * np.sin(4 * np.pi * freq * lt)
            bgm[i0:i1] += vel * 0.095 * (pad / len(chord)) * env

        # Quirky plucked marimba/pizzicato arpeggio on 8th notes
        for step in range(8):
            st = b_start + step * (beat * 0.5)
            i0 = int(st * SR)
            i1 = min(n, i0 + int(0.18 * SR))
            if i1 <= i0:
                continue
            lt = np.arange(i1 - i0, dtype=np.float32) / SR
            f = chord[step % len(chord)] * (2.0 if step % 3 == 0 else 1.0)
            pluck = np.sin(2 * np.pi * f * lt) * np.exp(-lt * 16.0)
            bgm[i0:i1] += 0.045 * pluck

        # Warm sub-bass + soft lo-fi kick/hat groove
        for step in range(4):
            bt = b_start + step * beat
            i0 = int(bt * SR)
            # Soft kick on 1 and 3
            if step in (0, 2):
                ik1 = min(n, i0 + int(0.16 * SR))
                if ik1 > i0:
                    lt = np.arange(ik1 - i0, dtype=np.float32) / SR
                    kf = 95.0 * np.exp(-lt * 22.0) + 45.0
                    bgm[i0:ik1] += 0.14 * np.sin(2 * np.pi * kf * lt) * np.exp(-lt * 14.0)
            # Soft lo-fi snare/rim on 2 and 4
            else:
                is1 = min(n, i0 + int(0.08 * SR))
                if is1 > i0:
                    lt = np.arange(is1 - i0, dtype=np.float32) / SR
                    rim = 0.05 * np.sin(2 * np.pi * 420.0 * lt) * np.exp(-lt * 35.0)
                    hiss = 0.03 * rng.normal(0.0, 1.0, is1 - i0).astype(np.float32) * np.exp(-lt * 40.0)
                    bgm[i0:is1] += rim + hiss

            # Bass note on 1 and 3
            if step in (0, 2):
                ib1 = min(n, i0 + int(0.55 * SR))
                if ib1 > i0:
                    lt = np.arange(ib1 - i0, dtype=np.float32) / SR
                    bgm[i0:ib1] += 0.11 * np.sin(2 * np.pi * bass_f * lt) * np.exp(-lt * 3.5)

    # Apply BGM envelope cues:
    # 0.00 - 9.00s: ~0.14
    # 9.00 - 55.00s: 0.0 (dead cut at 0:09 PR stats reveal)
    # 55.00 - 72.00s: swell to ~0.18
    # 72.00 - 75.00s: 0.0 (abrupt cutoff)
    env = np.zeros(n, dtype=np.float32)
    i_9 = int(9.00 * SR)
    i_55 = int(55.00 * SR)
    i_55_swell = int(55.80 * SR)
    i_72 = int(72.00 * SR)

    env[:i_9] = 0.55  # scaled so peak RMS ~14% of VO
    env[i_9:i_55] = 0.0
    env[i_55:i_55_swell] = np.linspace(0.0, 0.72, i_55_swell - i_55, dtype=np.float32)
    env[i_55_swell:i_72] = 0.72
    env[i_72:] = 0.0

    return bgm * env


def place_sfx(track: np.ndarray, sfx: np.ndarray, t_sec: float, gain: float = 1.0) -> None:
    i0 = max(0, int(round(t_sec * SR)))
    i1 = min(len(track), i0 + len(sfx))
    if i1 > i0:
        track[i0:i1] += gain * sfx[: i1 - i0]


def main() -> None:
    with open(SCRIPT_PATH, "r", encoding="utf-8") as f:
        script = json.load(f)

    os.makedirs(AUDIO_DIR, exist_ok=True)
    os.makedirs(SFX_DIR, exist_ok=True)

    phrase_records = asyncio.run(synth_phrases(script))

    total_dur = float(script.get("target_duration_sec", 75.0))
    n_total = int(round(total_dur * SR))

    vo_track = np.zeros(n_total, dtype=np.float32)
    # Also track per-phrase word timings and scene structure for timing.json
    phrases_by_scene: dict[int, list[dict]] = {}

    for rec in phrase_records:
        vo = read_wav_mono(rec["wav_path"])
        vo_start = rec["target_start"]
        i0 = int(round(vo_start * SR))
        i1 = min(n_total, i0 + len(vo))
        if i1 > i0:
            vo_track[i0:i1] += vo[: i1 - i0] * rec["gain"]

        words = rec["words"]
        vo_dur = len(vo) / SR
        step = vo_dur / max(1, len(words))
        timed_words = [
            {
                "word": w,
                "start": round(vo_start + wi * step, 3),
                "end": round(vo_start + (wi + 1) * step, 3),
            }
            for wi, w in enumerate(words)
        ]
        phrases_by_scene.setdefault(rec["scene_id"], []).append({
            "speaker": rec["speaker"],
            "text": rec["text"],
            "vo_wav": rec["wav_path"],
            "vo_start": round(vo_start, 3),
            "vo_dur": round(vo_dur, 3),
            "words": timed_words,
            "caption_chunks": rec["caption_chunks"],
            "power": rec["power"],
        })

    scenes_out = []
    for sc in script["scenes"]:
        sid = sc["id"]
        sc_phrases = phrases_by_scene.get(sid, [])
        all_words = []
        for p in sc_phrases:
            all_words.extend(p["words"])
        scenes_out.append({
            "id": sid,
            "role": sc["role"],
            "speaker": sc["speaker"],
            "emotion": sc["emotion"],
            "scene_start": float(sc["start_sec"]),
            "scene_end": float(sc["end_sec"]),
            "scene_dur": round(float(sc["end_sec"]) - float(sc["start_sec"]), 3),
            "phrases": sc_phrases,
            "words": all_words,
            "sfx": sc.get("sfx"),
            "sfx_time_sec": sc.get("sfx_time_sec"),
        })

    # Generate & save SFX files
    sfx_vine = synth_vine_boom_record_scratch()
    sfx_win = synth_windows_error_ding()
    sfx_crickets = synth_crickets()
    sfx_notif = synth_notification_spam()
    sfx_siren = synth_emergency_siren_cutoff()

    write_wav_mono(os.path.join(SFX_DIR, "01_vine_boom_record_scratch.wav"), sfx_vine)
    write_wav_mono(os.path.join(SFX_DIR, "02_windows_error_ding.wav"), sfx_win)
    write_wav_mono(os.path.join(SFX_DIR, "03_crickets.wav"), sfx_crickets)
    write_wav_mono(os.path.join(SFX_DIR, "04_notification_spam.wav"), sfx_notif)
    write_wav_mono(os.path.join(SFX_DIR, "05_emergency_siren_cutoff.wav"), sfx_siren)

    sfx_track = np.zeros(n_total, dtype=np.float32)
    place_sfx(sfx_track, sfx_vine, 9.00, gain=0.88)
    place_sfx(sfx_track, sfx_win, 36.00, gain=0.82)
    place_sfx(sfx_track, sfx_crickets, 47.00, gain=0.78)
    place_sfx(sfx_track, sfx_notif, 58.00, gain=0.85)
    # Siren plays 70.40s -> 72.00s and cuts off abruptly at 1:12 (72.00s)
    place_sfx(sfx_track, sfx_siren, 70.40, gain=0.85)

    # Generate BGM and duck gently under dialogue
    bgm_track = synth_bgm(total_dur)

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
            duck[s0:s1] = 0.55

    duck = np.convolve(duck, np.ones(1200, dtype=np.float32) / 1200.0, mode="same")
    master_raw = np.clip(vo_track + bgm_track * duck + sfx_track, -0.98, 0.98)
    write_wav_mono(RAW_WAV, master_raw)

    # Two-pass ffmpeg loudnorm to -14 LUFS, -1.5 dBTP
    pass1 = subprocess.run(
        [
            "ffmpeg", "-y", "-i", RAW_WAV,
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
            "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", pass1.stderr, re.DOTALL)
    if m:
        stats = json.loads(m.group(0))
        af_str = (
            f"loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:"
            f"measured_I={stats['input_i']}:"
            f"measured_TP={stats['input_tp']}:"
            f"measured_LRA={stats['input_lra']}:"
            f"measured_thresh={stats['input_thresh']}:"
            f"offset={stats['target_offset']}"
        )
    else:
        af_str = "loudnorm=I=-14:TP=-1.5:LRA=11"

    subprocess.run(
        ["ffmpeg", "-y", "-i", RAW_WAV, "-af", af_str, "-ar", str(SR), "-ac", "1", MASTER_WAV],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    if os.path.exists(RAW_WAV):
        os.remove(RAW_WAV)

    timing_data = {
        "total_duration": total_dur,
        "fps": FPS,
        "sample_rate": SR,
        "master_wav": MASTER_WAV,
        "voices": SPEAKER_VOICES,
        "bgm_cues": script.get("bgm_cues", []),
        "sfx_cues": script.get("sfx_cues", []),
        "scenes": scenes_out,
        "lip_sync_rms": lip_sync_rms,
    }
    with open(TIMING_PATH, "w", encoding="utf-8") as f:
        json.dump(timing_data, f, ensure_ascii=False, indent=2)

    print(f"Generated {MASTER_WAV} ({total_dur:.2f}s, {n_frames} frames) and {TIMING_PATH}")


if __name__ == "__main__":
    main()
