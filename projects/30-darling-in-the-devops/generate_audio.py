"""
Project 30: Darling in the DevOps — Audio Pipeline
- 3 distinct English edge-tts voices:
  - zero_two: playful young female (en-US-JennyNeural, ~0.95x relaxed smug)
  - hiro: tired deadpan male (en-US-ChristopherNeural, slow/heavy)
  - strelizia: cheerful fast female/assistant (en-US-AnaNeural, ~1.1x + FFmpeg aecho robotic/chorus filter)
- BGM:
  - 0:00 - 0:08: upbeat anime-funk / lo-fi synth at ~15% volume
  - 0:08: cut completely dead
  - 0:56 - 1:06: slow dramatic anime piano swell at ~12% volume
  - 1:06 - 1:15: cut clean
- 5 synthesized SFX:
  1) Vine Boom / Record Scratch at 0:08 (8.00s)
  2) Windows Error Ding + sparkle chime at 0:29 (29.00s)
  3) Crickets at 0:45 (45.00s)
  4) Notification spam at 0:55 (55.00s)
  5) Red Alert Klaxon/Siren at 1:09-1:15 (69.00s-75.00s), cut off abruptly on the exact last frame
- Exports assets/audio/master_mix.wav (75.0s, -14 LUFS) and assets/audio/timing.json (fps=60, lip_sync_rms at 60fps)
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
FPS = 60

SPEAKER_VOICES = {
    "zero_two": "en-US-JennyNeural",       # Playful young female (~0.95x relaxed smug)
    "hiro": "en-US-ChristopherNeural",     # Tired deadpan male (slow/heavy)
    "strelizia": "en-US-AnaNeural",        # Cheerful fast female/assistant (+ aecho robotic/chorus)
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
                "gain": float(ph.get("gain", 1.12)),
                "mp3_path": mp3_path,
                "wav_path": wav_path,
            }
            phrase_records.append(rec)
            comm = edge_tts.Communicate(ph["text"], voice, rate=rate, pitch=pitch)
            tasks.append(comm.save(mp3_path))

    await asyncio.gather(*tasks)

    # Convert to 44.1kHz mono WAV, fit within target slot, and apply Strelizia robotic/chorus filter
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
        filters = []
        if actual_dur > max_dur:
            tempo = min(1.35, actual_dur / max_dur)
            filters.append(f"atempo={tempo:.4f}")
        if rec["speaker"] == "strelizia":
            # Subtle robotic/chorus assistant sheen
            filters.append("aecho=0.8:0.88:12:0.35")

        if filters:
            subprocess.run(
                [
                    "ffmpeg", "-y", "-i", tmp_wav,
                    "-filter:a", ",".join(filters),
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
    """0:08 - Quick vinyl record scratch into heavy sub-bass Vine Boom."""
    dur = 1.15
    n = int(dur * SR)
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
    thump = 0.45 * np.sin(2 * np.pi * 160.0 * tb) * np.exp(-tb * 38.0)
    out[b0:] += 0.72 * boom + thump
    return np.clip(out, -0.95, 0.95)


def synth_windows_error_ding_sparkle() -> np.ndarray:
    """0:29 - Windows Error Ding + bright anime sparkle chime on Strelizia entrance."""
    dur = 1.05
    n = int(dur * SR)
    out = np.zeros(n, dtype=np.float32)

    # First low-mid alert tone (0.00 - 0.11s)
    n1 = int(0.11 * SR)
    t1 = np.arange(n1, dtype=np.float32) / SR
    tone1 = (
        0.55 * np.sin(2 * np.pi * 440.0 * t1)
        + 0.30 * np.sin(2 * np.pi * 622.25 * t1)
        + 0.15 * np.sin(2 * np.pi * 880.0 * t1)
    ) * np.exp(-t1 * 18.0)
    out[:n1] += 0.52 * tone1

    # Second bright bell ding (0.09s - 0.65s)
    i2 = int(0.09 * SR)
    t2 = np.arange(n - i2, dtype=np.float32) / SR
    tone2 = (
        0.60 * np.sin(2 * np.pi * 783.99 * t2)
        + 0.28 * np.sin(2 * np.pi * 1567.98 * t2)
        + 0.12 * np.sin(2 * np.pi * 2351.97 * t2)
    ) * np.exp(-t2 * 6.2)
    out[i2:] += 0.58 * tone2

    # Ascending anime sparkle chime (0.20s - 1.05s)
    sparkle_notes = [
        (0.20, 1567.98),  # G6
        (0.27, 2093.00),  # C7
        (0.34, 2637.02),  # E7
        (0.41, 3135.96),  # G7
    ]
    for st, freq in sparkle_notes:
        si0 = int(st * SR)
        si1 = min(n, si0 + int(0.55 * SR))
        if si1 <= si0:
            continue
        lt = np.arange(si1 - si0, dtype=np.float32) / SR
        chime = (
            0.70 * np.sin(2 * np.pi * freq * lt)
            + 0.30 * np.sin(2 * np.pi * (freq * 2.0) * lt)
        ) * np.minimum(1.0, lt / 0.005) * np.exp(-lt * 8.5)
        out[si0:si1] += 0.24 * chime

    return np.clip(out, -0.95, 0.95)


def synth_crickets() -> np.ndarray:
    """0:45 - Comedic cricket chirps during Zero Two blank stare."""
    dur = 1.65
    n = int(dur * SR)
    out = np.zeros(n, dtype=np.float32)

    burst_starts = [0.05, 0.72, 1.28]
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
            out[i0:i1] += 0.34 * chirp

    return np.clip(out, -0.95, 0.95)


def synth_notification_spam() -> np.ndarray:
    """0:55 - Rapid-fire Slack/CI notification spam on 19 failing checks."""
    dur = 1.75
    n = int(dur * SR)
    out = np.zeros(n, dtype=np.float32)

    ping_times = [0.00, 0.12, 0.23, 0.33, 0.42, 0.50, 0.58, 0.67, 0.77, 0.89, 1.04]
    freqs = [880.0, 1046.5, 1174.7, 987.8, 1318.5, 1568.0, 1174.7, 1396.9, 1568.0, 1760.0, 1046.5]
    for pt, f in zip(ping_times, freqs):
        i0 = int(pt * SR)
        pdur = 0.26
        i1 = min(n, i0 + int(pdur * SR))
        if i1 <= i0:
            continue
        lt = np.arange(i1 - i0, dtype=np.float32) / SR
        ping = (
            0.65 * np.sin(2 * np.pi * f * lt)
            + 0.35 * np.sin(2 * np.pi * (f * 1.5) * lt)
        ) * np.exp(-lt * 14.0)
        pop = 0.25 * np.sin(2 * np.pi * (f * 0.6) * lt) * np.exp(-lt * 45.0)
        out[i0:i1] += 0.36 * (ping + pop)

    return np.clip(out, -0.95, 0.95)


def synth_red_alert_klaxon_cutoff() -> np.ndarray:
    """1:09-1:15 (69.00s - 75.00s) - Red Alert Klaxon/Siren cut off abruptly on exact last frame."""
    dur = 6.00
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR

    # Sweeping klaxon siren (500Hz <-> 960Hz at 2.2 Hz cycle)
    sweep = 730.0 + 230.0 * np.sin(2 * np.pi * 2.2 * t - np.pi / 2)
    phase = 2 * np.pi * np.cumsum(sweep) / SR
    siren = (
        0.65 * np.sin(phase)
        + 0.25 * np.sin(2 * phase)
        + 0.15 * np.sin(3 * phase)
    )
    # Pulse modulation so it sits behind Strelizia's dialogue then rises at the end
    pulse = 0.55 + 0.45 * (0.5 + 0.5 * np.sin(2 * np.pi * 2.2 * t))
    ramp_in = np.minimum(1.0, t / 0.12)
    # Slight swell toward 74.5-75.0s before hard cut
    end_swell = 0.65 + 0.35 * np.clip((t - 4.5) / 1.5, 0.0, 1.0)
    out = 0.36 * siren * pulse * ramp_in * end_swell

    # Hard 1.5ms micro-declick on exact last sample for clean abrupt cutoff
    fade_end = int(0.0015 * SR)
    out[-fade_end:] *= np.linspace(1.0, 0.0, fade_end, dtype=np.float32)
    return np.clip(out, -0.95, 0.95)


# --- BGM Synthesizer (Anime-Funk/Lo-Fi 0:00-0:08 + Slow Dramatic Anime Piano 0:56-1:06) ---

def synth_bgm(total_dur: float) -> np.ndarray:
    """
    Generate 75s BGM:
    - 0.00s - 8.00s: upbeat anime-funk / lo-fi synth at ~15% volume
    - 8.00s - 56.00s: CUT COMPLETELY DEAD (0.0)
    - 56.00s - 66.00s: slow dramatic anime piano swell at ~12% volume
    - 66.00s - 75.00s: CUT CLEAN (0.0)
    """
    n = int(round(total_dur * SR))
    bgm = np.zeros(n, dtype=np.float32)
    rng = np.random.default_rng(7)

    # 1) 0:00 - 8:00 Upbeat Anime-Funk / Lo-Fi Synth (112 BPM -> beat = 0.5357s)
    beat = 60.0 / 112.0
    bar_dur = 4 * beat
    funk_end = 8.00
    n_funk_bars = int(np.ceil(funk_end / bar_dur))
    funk_chords = [
        [261.63, 329.63, 392.00, 493.88],  # Cmaj7
        [220.00, 261.63, 329.63, 392.00],  # Am7
        [174.61, 220.00, 261.63, 349.23],  # Fmaj7
        [196.00, 246.94, 293.66, 392.00],  # G6
    ]
    funk_bass = [130.81, 110.00, 87.31, 98.00]

    for b in range(n_funk_bars):
        b_start = b * bar_dur
        chord = funk_chords[b % len(funk_chords)]
        bass_f = funk_bass[b % len(funk_bass)]

        # Bright funky synth chord stabs
        for offset, vel in [(0.0, 1.0), (0.75 * beat, 0.75), (2.0 * beat, 0.9), (3.5 * beat, 0.7)]:
            st = b_start + offset
            if st >= funk_end:
                continue
            i0 = int(st * SR)
            i1 = min(int(funk_end * SR), i0 + int(0.42 * SR))
            if i1 <= i0:
                continue
            lt = np.arange(i1 - i0, dtype=np.float32) / SR
            env = np.minimum(1.0, lt / 0.015) * np.exp(-lt * 4.5)
            pad = np.zeros(i1 - i0, dtype=np.float32)
            for freq in chord:
                pad += np.sin(2 * np.pi * freq * lt) + 0.25 * np.sin(4 * np.pi * freq * lt)
            bgm[i0:i1] += vel * 0.085 * (pad / len(chord)) * env

        # Playful anime synth arpeggio on 8th notes
        for step in range(8):
            st = b_start + step * (beat * 0.5)
            if st >= funk_end:
                continue
            i0 = int(st * SR)
            i1 = min(int(funk_end * SR), i0 + int(0.16 * SR))
            if i1 <= i0:
                continue
            lt = np.arange(i1 - i0, dtype=np.float32) / SR
            f = chord[step % len(chord)] * 2.0
            pluck = (np.sin(2 * np.pi * f * lt) + 0.2 * np.sin(4 * np.pi * f * lt)) * np.exp(-lt * 18.0)
            bgm[i0:i1] += 0.042 * pluck

        # Snappy lo-fi funk kick/snare/hat + slap bass
        for step in range(4):
            bt = b_start + step * beat
            if bt >= funk_end:
                continue
            i0 = int(bt * SR)
            if step in (0, 2):
                ik1 = min(int(funk_end * SR), i0 + int(0.15 * SR))
                if ik1 > i0:
                    lt = np.arange(ik1 - i0, dtype=np.float32) / SR
                    kf = 105.0 * np.exp(-lt * 24.0) + 46.0
                    bgm[i0:ik1] += 0.13 * np.sin(2 * np.pi * kf * lt) * np.exp(-lt * 14.0)
            else:
                is1 = min(int(funk_end * SR), i0 + int(0.09 * SR))
                if is1 > i0:
                    lt = np.arange(is1 - i0, dtype=np.float32) / SR
                    rim = 0.05 * np.sin(2 * np.pi * 440.0 * lt) * np.exp(-lt * 32.0)
                    hiss = 0.035 * rng.normal(0.0, 1.0, is1 - i0).astype(np.float32) * np.exp(-lt * 36.0)
                    bgm[i0:is1] += rim + hiss

            ib1 = min(int(funk_end * SR), i0 + int(0.35 * SR))
            if ib1 > i0:
                lt = np.arange(ib1 - i0, dtype=np.float32) / SR
                f_b = bass_f * (1.5 if step == 3 else 1.0)
                bgm[i0:ib1] += 0.10 * np.sin(2 * np.pi * f_b * lt) * np.exp(-lt * 5.0)

    # Hard cut dead at 8.00s
    i_8 = int(8.00 * SR)
    bgm[i_8 - int(0.002 * SR):i_8] *= np.linspace(1.0, 0.0, int(0.002 * SR), dtype=np.float32)

    # 2) 0:56 - 1:06 (56.00s - 66.00s) Slow Dramatic Anime Piano Swell (~12% volume)
    piano_start = 56.00
    piano_end = 66.00
    piano_events = [
        # (time_sec, freqs, dur, amp)
        (56.00, [220.00, 329.63, 440.00, 523.25], 2.8, 0.10),  # Am9
        (57.20, [659.25], 1.6, 0.07),                          # E5 high melody
        (58.50, [174.61, 261.63, 349.23, 440.00], 2.8, 0.11),  # Fmaj7
        (59.80, [587.33], 1.6, 0.07),                          # D5
        (61.00, [130.81, 261.63, 329.63, 392.00], 2.8, 0.11),  # C
        (62.30, [523.25], 1.6, 0.075),                         # C5
        (63.50, [196.00, 293.66, 392.00, 493.88], 2.5, 0.11),  # G
        (64.70, [493.88], 1.3, 0.07),                          # B4
    ]
    for st, freqs, pdur, amp in piano_events:
        i0 = int(st * SR)
        i1 = min(int(piano_end * SR), i0 + int(pdur * SR))
        if i1 <= i0:
            continue
        lt = np.arange(i1 - i0, dtype=np.float32) / SR
        # Piano hammer attack + warm exponential decay
        env = np.minimum(1.0, lt / 0.018) * np.exp(-lt * 1.15)
        chord_buf = np.zeros(i1 - i0, dtype=np.float32)
        for f in freqs:
            chord_buf += (
                0.70 * np.sin(2 * np.pi * f * lt)
                + 0.22 * np.sin(4 * np.pi * f * lt) * np.exp(-lt * 2.5)
                + 0.08 * np.sin(6 * np.pi * f * lt) * np.exp(-lt * 4.0)
            )
        bgm[i0:i1] += amp * (chord_buf / len(freqs)) * env

    # Apply exact BGM volume envelope: 0:00-0:08 (~15%), 0:08-0:56 (0.0), 0:56-1:06 (~12% swell), 1:06-1:15 (0.0)
    env = np.zeros(n, dtype=np.float32)
    i_56 = int(56.00 * SR)
    i_57_5 = int(57.50 * SR)
    i_66 = int(66.00 * SR)

    env[:i_8] = 0.56
    env[i_8:i_56] = 0.0
    env[i_56:i_57_5] = np.linspace(0.0, 0.45, i_57_5 - i_56, dtype=np.float32)
    env[i_57_5:i_66] = 0.45
    env[i_66:] = 0.0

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

    # Generate & save all 5 SFX files
    sfx_vine = synth_vine_boom_record_scratch()
    sfx_win = synth_windows_error_ding_sparkle()
    sfx_crickets = synth_crickets()
    sfx_notif = synth_notification_spam()
    sfx_klaxon = synth_red_alert_klaxon_cutoff()

    write_wav_mono(os.path.join(SFX_DIR, "01_vine_boom_record_scratch.wav"), sfx_vine)
    write_wav_mono(os.path.join(SFX_DIR, "02_windows_error_ding_sparkle.wav"), sfx_win)
    write_wav_mono(os.path.join(SFX_DIR, "03_crickets.wav"), sfx_crickets)
    write_wav_mono(os.path.join(SFX_DIR, "04_notification_spam.wav"), sfx_notif)
    write_wav_mono(os.path.join(SFX_DIR, "05_red_alert_klaxon_cutoff.wav"), sfx_klaxon)

    sfx_track = np.zeros(n_total, dtype=np.float32)
    place_sfx(sfx_track, sfx_vine, 8.00, gain=0.88)
    place_sfx(sfx_track, sfx_win, 29.00, gain=0.84)
    place_sfx(sfx_track, sfx_crickets, 45.00, gain=0.80)
    place_sfx(sfx_track, sfx_notif, 55.00, gain=0.85)
    # Red Alert Klaxon plays 1:09-1:15 (69.00s - 75.00s) and cuts off abruptly on exact last frame
    place_sfx(sfx_track, sfx_klaxon, 69.00, gain=0.72)

    # Generate BGM and duck gently under dialogue
    bgm_track = synth_bgm(total_dur)

    win = SR / FPS
    n_frames = int(round(total_dur * FPS))
    lip_sync_rms = []
    duck = np.ones(n_total, dtype=np.float32)
    for fidx in range(n_frames):
        s0 = int(round(fidx * win))
        s1 = min(n_total, int(round((fidx + 1) * win)))
        rms = float(np.sqrt(np.mean(vo_track[s0:s1] ** 2))) if s1 > s0 else 0.0
        lip_sync_rms.append(round(min(1.0, rms / 0.16), 3))
        if rms > 0.015:
            duck[s0:s1] = 0.65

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

    pass2 = subprocess.run(
        [
            "ffmpeg", "-y", "-i", RAW_WAV,
            "-af", f"{af_str},print_format=json" if False else af_str,
            "-ar", str(SR), "-ac", "1", MASTER_WAV,
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    if os.path.exists(RAW_WAV):
        os.remove(RAW_WAV)

    # Measure final integrated LUFS via ebur128 / loudnorm
    verify = subprocess.run(
        [
            "ffmpeg", "-y", "-i", MASTER_WAV,
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
            "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    m2 = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", verify.stderr, re.DOTALL)
    measured_lufs = json.loads(m2.group(0))["input_i"] if m2 else "unknown"

    timing_data = {
        "total_duration": total_dur,
        "fps": FPS,
        "sample_rate": SR,
        "master_wav": MASTER_WAV,
        "measured_lufs": measured_lufs,
        "voices": SPEAKER_VOICES,
        "bgm_cues": script.get("bgm_cues", []),
        "sfx_cues": script.get("sfx_cues", []),
        "scenes": scenes_out,
        "lip_sync_rms": lip_sync_rms,
    }
    with open(TIMING_PATH, "w", encoding="utf-8") as f:
        json.dump(timing_data, f, ensure_ascii=False, indent=2)

    print(
        f"Generated {MASTER_WAV} ({total_dur:.2f}s, {n_frames} frames @ {FPS}fps, "
        f"LUFS={measured_lufs}) and {TIMING_PATH}"
    )


if __name__ == "__main__":
    main()
