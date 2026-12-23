"""
Project 30: Darling in the DevOps — Audio Pipeline (v3 Anime RVC + Asian-English)
- 3 distinct English voices:
  - zero_two: light Hong Kong Asian-English cadence (en-HK-YanNeural) converted
    via local CPU RVC v2 (Nekochu/zeroTwo-v2, f0_up_key=+3) for playful,
    husky-bright Darling in the Franxx timbre with clean English clarity
  - hiro: light Hong Kong Asian-English cadence (en-HK-SamNeural) converted
    via local CPU RVC v2 (Kuma6/Hiro, f0_up_key=-4) for earnest-exhausted
    young male anime timbre, -1.5st post-RVC fatigue drop on Scene 7 part 2,
    breathy sigh/exhale SFX prepended before "It's Friday at 4:55 PM. LGTM."
  - strelizia: UNCHANGED — 1.1x upbeat corporate assistant with subtle mecha
    vocoder reverb (en-US-AnaNeural), plus upward pitch + brief stutter/glitch
    chirp on the final "Want me to open a 20,000-line hotfix PR?"
- Foley, BGM, 5 SFX, 60fps lip_sync_rms, and -14 LUFS master mix preserved.
"""

import asyncio
import errno
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
import time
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
P30_DIR = os.path.join(os.path.dirname(BASE_DIR), "30-darling-in-the-devops")
RVC_PYTHON = os.path.join(P30_DIR, ".venv-rvc", "Scripts", "python.exe")
RVC_INFER_SCRIPT = os.path.join(P30_DIR, "tools", "rvc_infer.py")

SR = 44100
FPS = 60

SPEAKER_VOICES = {
    "zero_two": "en-HK-YanNeural",         # Light Asian-English base -> RVC v2 Zero Two
    "hiro": "en-HK-SamNeural",             # Light Asian-English base -> RVC v2 Hiro
    "strelizia": "en-US-AnaNeural",        # 1.1x upbeat corporate assistant + mecha vocoder reverb (UNCHANGED)
}

RVC_PROFILES = {
    "zero_two": {
        "model": "zeroTwo-v2.pth",
        "index": "added_IVF643_Flat_nprobe_1_RVC2-Voice_zero-two_darling-in-the-franxx-_v2.index",
        "f0_up_key": 3.0,
        "index_rate": 0.18,
        "protect": 0.42,
        "rms_mix_rate": 0.25,
        "target_rms": 0.082,
    },
    "hiro": {
        "model": "kuma6_hiro_Hiro_e600_s1800.pth",
        "index": "kuma6_hiro_added_IVF19_Flat_nprobe_1_Hiro_v2.index",
        "f0_up_key": -4.0,
        "index_rate": 0.18,
        "protect": 0.42,
        "rms_mix_rate": 0.25,
        "target_rms": 0.108,
    },
}


def _temp_sibling(target_path: str, suffix: str = ".tmp") -> str:
    parent = os.path.dirname(os.path.abspath(target_path))
    os.makedirs(parent, exist_ok=True)
    stem = os.path.basename(target_path)
    fd, tmp_path = tempfile.mkstemp(prefix=f".{stem}.", suffix=suffix, dir=parent)
    os.close(fd)
    return tmp_path


def _atomic_replace(src: str, dst: str, retries: int = 10) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    for attempt in range(retries):
        try:
            os.replace(src, dst)
            return
        except (PermissionError, OSError) as exc:
            winerr = getattr(exc, "winerror", None)
            retryable = exc.errno in (errno.EACCES, errno.EPERM, errno.EINVAL, errno.EBUSY) or winerr in (5, 32, 33)
            if not retryable or attempt == retries - 1:
                raise
            time.sleep(0.15 * (attempt + 1))


def _remove_if_exists(path: str) -> None:
    for attempt in range(5):
        if not os.path.exists(path):
            return
        try:
            os.remove(path)
            return
        except (PermissionError, OSError):
            if attempt == 4:
                return
            time.sleep(0.1 * (attempt + 1))


def read_wav_mono(path: str) -> np.ndarray:
    for attempt in range(5):
        try:
            with wave.open(path, "rb") as wf:
                frames = wf.readframes(wf.getnframes())
            return np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0
        except (PermissionError, OSError):
            if attempt == 4:
                raise
            time.sleep(0.1 * (attempt + 1))
    raise RuntimeError(f"Failed to read {path}")


def write_wav_mono(path: str, buf: np.ndarray, sr: int = SR) -> None:
    pcm = (np.clip(buf, -0.99, 0.99) * 32767.0).astype(np.int16)
    tmp_path = _temp_sibling(path, suffix=".wav")
    try:
        with wave.open(tmp_path, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(pcm.tobytes())
        _atomic_replace(tmp_path, path)
    finally:
        _remove_if_exists(tmp_path)


def trim_silence(buf: np.ndarray, thresh: float = 0.008, pad_head: float = 0.02, pad_tail: float = 0.03) -> np.ndarray:
    nz = np.where(np.abs(buf) > thresh)[0]
    if len(nz) == 0:
        return buf
    i0 = max(0, int(nz[0]) - int(pad_head * SR))
    i1 = min(len(buf), int(nz[-1]) + int(pad_tail * SR))
    return buf[i0:i1]


def tighten_internal_pauses(buf: np.ndarray, thresh: float = 0.01, max_gap_sec: float = 0.14, keep_gap_sec: float = 0.09) -> np.ndarray:
    """Shorten long internal silence gaps so snappy lines fit their scene slot without high atempo."""
    win = int(0.02 * SR)
    if len(buf) <= win:
        return buf
    abs_b = np.abs(buf)
    # Envelope via block max
    n_blocks = len(abs_b) // win
    blocks = abs_b[: n_blocks * win].reshape(n_blocks, win).max(axis=1)
    silent = blocks < thresh
    max_gap_blocks = max(1, int(max_gap_sec / 0.02))
    keep_samples = int(keep_gap_sec * SR)
    out = []
    i = 0
    cursor = 0
    while i < n_blocks:
        if silent[i]:
            j = i
            while j < n_blocks and silent[j]:
                j += 1
            if (j - i) > max_gap_blocks and i > 0 and j < n_blocks:
                s0 = i * win
                s1 = j * win
                if s0 > cursor:
                    out.append(buf[cursor:s0])
                out.append(np.zeros(keep_samples, dtype=np.float32))
                cursor = s1
            i = j
        else:
            i += 1
    if cursor < len(buf):
        out.append(buf[cursor:])
    return np.concatenate(out) if out else buf


def ffmpeg_process_wav(in_path: str, out_path: str, af_filters: list[str]) -> None:
    tmp_out = _temp_sibling(out_path, suffix=".wav")
    try:
        cmd = ["ffmpeg", "-y", "-i", in_path]
        if af_filters:
            cmd.extend(["-filter:a", ",".join(af_filters)])
        cmd.extend(["-ar", str(SR), "-ac", "1", tmp_out])
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        _atomic_replace(tmp_out, out_path)
    finally:
        _remove_if_exists(tmp_out)


def make_stutter_glitch(buf: np.ndarray) -> np.ndarray:
    """Prepend a crisp 65ms digital stutter + glitch chirp onto Strelizia's final line."""
    slice_len = min(len(buf), int(0.055 * SR))
    stutter = buf[:slice_len].copy()
    # Apply subtle bit-crush / ring-mod texture on the stutter repeat
    t_st = np.arange(slice_len, dtype=np.float32) / SR
    stutter *= 0.85 * (0.65 + 0.35 * np.sign(np.sin(2 * np.pi * 180.0 * t_st)))
    fade = min(len(stutter), int(0.004 * SR))
    stutter[:fade] *= np.linspace(0.0, 1.0, fade, dtype=np.float32)
    stutter[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
    gap = np.zeros(int(0.022 * SR), dtype=np.float32)
    return np.concatenate([stutter, gap, buf])


async def _save_tts_mp3(text: str, voice: str, rate: str, pitch: str, mp3_path: str) -> None:
    for attempt in range(4):
        tmp_mp3 = _temp_sibling(mp3_path, suffix=".mp3")
        try:
            comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
            await comm.save(tmp_mp3)
            _atomic_replace(tmp_mp3, mp3_path)
            return
        except (PermissionError, OSError):
            _remove_if_exists(tmp_mp3)
            if attempt == 3:
                raise
            await asyncio.sleep(0.4 * (attempt + 1))


async def _synth_tts_to_wav(text: str, voice: str, rate: str, pitch: str, mp3_path: str, wav_path: str, af_filters: list[str]) -> np.ndarray:
    await _save_tts_mp3(text, voice, rate, pitch, mp3_path)
    tmp_wav = _temp_sibling(wav_path, suffix="_raw_tmp.wav")
    try:
        ffmpeg_process_wav(mp3_path, tmp_wav, [])
        raw = trim_silence(read_wav_mono(tmp_wav))
        write_wav_mono(tmp_wav, raw)
        if af_filters:
            ffmpeg_process_wav(tmp_wav, wav_path, af_filters)
        else:
            _atomic_replace(tmp_wav, wav_path)
    finally:
        _remove_if_exists(tmp_wav)
    return read_wav_mono(wav_path)


def _speaker_filters(speaker: str, extra_tempo: float = 1.0, pitch_st: float = 0.0) -> list[str]:
    filters: list[str] = []
    if abs(pitch_st) > 1e-3:
        factor = 2.0 ** (pitch_st / 12.0)
        filters.append(f"asetrate={SR}*{factor:.6f}")
        filters.append(f"aresample={SR}")
        # Compensate tempo change from asetrate
        extra_tempo = extra_tempo / factor

    if abs(extra_tempo - 1.0) > 0.01:
        # Clamp within ffmpeg atempo range
        t_val = max(0.5, min(2.0, extra_tempo))
        filters.append(f"atempo={t_val:.4f}")

    if speaker == "zero_two":
        # Breathy-confident cadence: airy high-shelf + gentle presence
        filters.append("highshelf=f=6200:g=3.5")
        filters.append("equalizer=f=240:t=q:w=1.2:g=-1.5")
    elif speaker == "hiro":
        # Dry deadpan exhaustion: warm chest, muted upper fizz, dry room
        filters.append("equalizer=f=170:t=q:w=1.2:g=2.2")
        filters.append("highshelf=f=5500:g=-2.5")
    elif speaker == "strelizia":
        # Subtle mecha vocoder reverb + crisp corporate assistant compression
        filters.append("highpass=f=170")
        filters.append("acompressor=threshold=-16dB:ratio=3:attack=5:release=60")
        filters.append("aecho=0.85:0.85:10|22:0.30|0.16")

    return filters


def _tightened_vo_start(scene_id: int, default_start: float) -> float:
    """Tighten dead air between dialogue lines for snappy anime pacing while respecting SFX cues."""
    overrides = {
        1: 0.25,   # Right after laptop slam at 0.12s
        2: 8.55,   # Snappy after Vine Boom at 8.00s
        3: 18.18,  # Tightened cut from Scene 2
        4: 29.35,  # Right on Windows Error Ding + sparkle tail
        5: 42.10,  # Immediate eye-twitch deadpan
        6: 46.05,  # Tightened after crickets beat at 45.00s
        7: 55.70,  # Snappy after notification spam burst
        8: 66.44,  # Immediately after Hiro's 0.42s breathy sigh at 66.00s
        9: 69.22,  # Snappy over Red Alert Klaxon at 69.00s
    }
    return overrides.get(scene_id, default_start)


async def _synth_raw_tts_wav(text: str, voice: str, rate: str, pitch: str, mp3_path: str, raw_wav_path: str) -> np.ndarray:
    await _save_tts_mp3(text, voice, rate, pitch, mp3_path)
    ffmpeg_process_wav(mp3_path, raw_wav_path, [])
    raw = trim_silence(read_wav_mono(raw_wav_path))
    write_wav_mono(raw_wav_path, raw)
    return raw


def _normalize_rms(buf: np.ndarray, target_rms: float, max_peak: float = 0.94) -> np.ndarray:
    cur_rms = float(np.sqrt(np.mean(buf ** 2))) if len(buf) else 0.0
    if cur_rms < 1e-6:
        return buf
    gain = target_rms / cur_rms
    out = buf * gain
    peak = float(np.max(np.abs(out))) if len(out) else 0.0
    if peak > max_peak:
        out = out * (max_peak / peak)
    return out.astype(np.float32)


def _postprocess_rvc_wav(rvc_wav_path: str, final_wav_path: str, speaker: str, pitch_st: float = 0.0) -> np.ndarray:
    buf = trim_silence(read_wav_mono(rvc_wav_path))
    tmp_trim = _temp_sibling(final_wav_path, suffix="_post_trim.wav")
    try:
        write_wav_mono(tmp_trim, buf)
        filters = _speaker_filters(speaker, pitch_st=pitch_st)
        if filters:
            ffmpeg_process_wav(tmp_trim, final_wav_path, filters)
            buf = trim_silence(read_wav_mono(final_wav_path))
        else:
            _atomic_replace(tmp_trim, final_wav_path)
    finally:
        _remove_if_exists(tmp_trim)
    target_rms = RVC_PROFILES[speaker]["target_rms"]
    buf = _normalize_rms(buf, target_rms)
    write_wav_mono(final_wav_path, buf)
    return buf


def _cleanup_vo_intermediates() -> None:
    patterns = [
        "*_tts_raw.wav",
        "*_rvc_raw.wav",
        "*_raw_tmp.wav",
        "*_post_trim.wav",
        "*_fit.wav",
        "*.part.*",
        ".*.tmp*",
        "rvc_manifest.json",
    ]
    for pat in patterns:
        for p in glob.glob(os.path.join(VO_DIR, pat)):
            _remove_if_exists(p)


async def synth_phrases(script: dict) -> tuple[list[dict], dict[str, float]]:
    os.makedirs(VO_DIR, exist_ok=True)
    _cleanup_vo_intermediates()
    phrase_records: list[dict] = []
    foley_markers: dict[str, float] = {}
    rvc_jobs: list[dict] = []
    pending_items: list[dict] = []

    try:
        for sc in script["scenes"]:
            sid = sc["id"]
            speaker = sc["speaker"]
            voice = SPEAKER_VOICES[speaker]

            for p_idx, ph in enumerate(sc["phrases"]):
                pid = f"s{sid:02d}_p{p_idx+1:02d}_{speaker}"
                mp3_path = os.path.join(VO_DIR, f"{pid}.mp3")
                wav_path = os.path.join(VO_DIR, f"{pid}.wav")
                vo_start = _tightened_vo_start(sid, float(ph["start_sec"]))
                target_end = float(ph["end_sec"])
                max_dur = max(0.5, target_end - vo_start)

                if speaker == "strelizia":
                    # Strelizia remains 100% unchanged from baseline
                    if sid == 4:
                        rate, pitch = "+10%", "+8Hz"
                        buf = await _synth_tts_to_wav(ph["text"], voice, rate, pitch, mp3_path, wav_path, _speaker_filters(speaker))
                        foley_markers["glitch_s4"] = vo_start + (len(buf) / SR) * 0.44
                    elif sid == 9:
                        part1_text = "Awesome! Spinning up eight more agents for tonight!"
                        part2_text = "Goodnight!"
                        b1 = await _synth_tts_to_wav(
                            part1_text, voice, "+10%", "+8Hz",
                            mp3_path.replace(".mp3", "_p1.mp3"),
                            wav_path.replace(".wav", "_p1.wav"),
                            _speaker_filters(speaker),
                        )
                        b2 = await _synth_tts_to_wav(
                            part2_text, voice, "+12%", "+12Hz",
                            mp3_path.replace(".mp3", "_p2.mp3"),
                            wav_path.replace(".wav", "_p2.wav"),
                            _speaker_filters(speaker, pitch_st=1.0),
                        )
                        b2_stutter = make_stutter_glitch(b2)
                        pause = np.zeros(int(0.09 * SR), dtype=np.float32)
                        foley_markers["glitch_s9"] = vo_start + (len(b1) + len(pause)) / SR
                        buf = np.concatenate([b1, pause, b2_stutter])
                        write_wav_mono(wav_path, buf)
                    else:
                        rate = ph.get("rate", "+8%")
                        pitch = ph.get("pitch", "+6Hz")
                        buf = await _synth_tts_to_wav(ph["text"], voice, rate, pitch, mp3_path, wav_path, _speaker_filters(speaker))

                    actual_dur = len(buf) / SR
                    if actual_dur > max_dur:
                        tempo = min(1.55, actual_dur / max_dur)
                        tmp_fit = _temp_sibling(wav_path, suffix="_fit.wav")
                        try:
                            _atomic_replace(wav_path, tmp_fit)
                            ffmpeg_process_wav(tmp_fit, wav_path, [f"atempo={tempo:.4f}"])
                        finally:
                            _remove_if_exists(tmp_fit)
                        buf = read_wav_mono(wav_path)

                    pending_items.append({
                        "kind": "ready",
                        "pid": pid,
                        "scene_id": sid,
                        "speaker": speaker,
                        "voice": voice,
                        "text": ph["text"],
                        "words": ph["words"],
                        "caption_chunks": ph.get("caption_chunks", []),
                        "power": ph.get("power", []),
                        "target_start": vo_start,
                        "target_end": target_end,
                        "max_dur": max_dur,
                        "gain": float(ph.get("gain", 1.15)),
                        "wav_path": wav_path,
                        "vo_dur": round(len(buf) / SR, 3),
                    })
                    continue

                # Zero Two & Hiro: skip RVC if already converted (except sid==7 which we updated)
                if sid != 7 and os.path.isfile(wav_path) and os.path.getsize(wav_path) > 1000:
                    buf = read_wav_mono(wav_path)
                    pending_items.append({
                        "kind": "ready",
                        "pid": pid,
                        "scene_id": sid,
                        "speaker": speaker,
                        "voice": voice,
                        "text": ph["text"],
                        "words": ph["words"],
                        "caption_chunks": ph.get("caption_chunks", []),
                        "power": ph.get("power", []),
                        "target_start": vo_start,
                        "target_end": target_end,
                        "max_dur": max_dur,
                        "gain": float(ph.get("gain", 1.15)),
                        "wav_path": wav_path,
                        "vo_dur": round(len(buf) / SR, 3),
                    })
                    continue

                # Zero Two & Hiro: Stage 1 (edge-tts light Asian-English) -> queue into single batch RVC manifest
                prof = RVC_PROFILES[speaker]
                if sid == 7:
                    part1_text = "I'm updating my resume."
                    part2_text = "My coffee is cold. Finance is walking toward my desk."
                    tts1 = wav_path.replace(".wav", "_p1_tts_raw.wav")
                    tts2 = wav_path.replace(".wav", "_p2_tts_raw.wav")
                    rvc1 = wav_path.replace(".wav", "_p1_rvc_raw.wav")
                    rvc2 = wav_path.replace(".wav", "_p2_rvc_raw.wav")
                    await _synth_raw_tts_wav(part1_text, voice, "-6%", "-6Hz", mp3_path.replace(".mp3", "_p1.mp3"), tts1)
                    await _synth_raw_tts_wav(part2_text, voice, "-8%", "-6Hz", mp3_path.replace(".mp3", "_p2.mp3"), tts2)
                    rvc_jobs.append({
                        "input_wav": tts1,
                        "output_wav": rvc1,
                        "model": prof["model"],
                        "index": prof["index"],
                        "f0_up_key": prof["f0_up_key"],
                        "f0_method": "rmvpe",
                        "index_rate": prof["index_rate"],
                        "resample_sr": SR,
                        "rms_mix_rate": prof["rms_mix_rate"],
                        "protect": prof["protect"],
                    })
                    rvc_jobs.append({
                        "input_wav": tts2,
                        "output_wav": rvc2,
                        "model": prof["model"],
                        "index": prof["index"],
                        "f0_up_key": prof["f0_up_key"],
                        "f0_method": "rmvpe",
                        "index_rate": prof["index_rate"],
                        "resample_sr": SR,
                        "rms_mix_rate": prof["rms_mix_rate"],
                        "protect": prof["protect"],
                    })
                    pending_items.append({
                        "kind": "rvc_split2",
                        "pid": pid,
                        "scene_id": sid,
                        "speaker": speaker,
                        "voice": voice,
                        "text": ph["text"],
                        "words": ph["words"],
                        "caption_chunks": ph.get("caption_chunks", []),
                        "power": ph.get("power", []),
                        "target_start": vo_start,
                        "target_end": target_end,
                        "max_dur": max_dur,
                        "gain": float(ph.get("gain", 1.15)),
                        "wav_path": wav_path,
                        "tts_paths": [tts1, tts2],
                        "rvc_paths": [rvc1, rvc2],
                    })
                else:
                    if sid == 1:
                        rate, pitch = "-5%", "+6Hz"
                    elif sid == 3:
                        rate, pitch = "+3%", "+7Hz"
                    elif sid == 6:
                        rate, pitch = "-5%", "+5Hz"
                    elif sid == 8:
                        rate, pitch = "+18%", "-6Hz"
                    else:
                        # Hiro scenes 2, 5
                        rate = ph.get("rate", "-4%")
                        pitch = "-6Hz"
                    tts_raw = wav_path.replace(".wav", "_tts_raw.wav")
                    rvc_raw = wav_path.replace(".wav", "_rvc_raw.wav")
                    await _synth_raw_tts_wav(ph["text"], voice, rate, pitch, mp3_path, tts_raw)
                    rvc_jobs.append({
                        "input_wav": tts_raw,
                        "output_wav": rvc_raw,
                        "model": prof["model"],
                        "index": prof["index"],
                        "f0_up_key": prof["f0_up_key"],
                        "f0_method": "rmvpe",
                        "index_rate": prof["index_rate"],
                        "resample_sr": SR,
                        "rms_mix_rate": prof["rms_mix_rate"],
                        "protect": prof["protect"],
                    })
                    pending_items.append({
                        "kind": "rvc_single",
                        "pid": pid,
                        "scene_id": sid,
                        "speaker": speaker,
                        "voice": voice,
                        "text": ph["text"],
                        "words": ph["words"],
                        "caption_chunks": ph.get("caption_chunks", []),
                        "power": ph.get("power", []),
                        "target_start": vo_start,
                        "target_end": target_end,
                        "max_dur": max_dur,
                        "gain": float(ph.get("gain", 1.15)),
                        "wav_path": wav_path,
                        "tts_paths": [tts_raw],
                        "rvc_paths": [rvc_raw],
                    })

        # Stage 2: Single-invocation batch RVC inference for all Zero Two & Hiro phrases
        if rvc_jobs:
            if not os.path.isfile(RVC_PYTHON):
                raise FileNotFoundError(f"Missing .venv-rvc Python at {RVC_PYTHON}. Run `python setup_voice_env.py` first.")
            manifest_path = os.path.join(VO_DIR, "rvc_manifest.json")
            tmp_manifest = _temp_sibling(manifest_path, suffix=".json")
            try:
                with open(tmp_manifest, "w", encoding="utf-8") as mf:
                    json.dump(rvc_jobs, mf, indent=2)
                _atomic_replace(tmp_manifest, manifest_path)
            finally:
                _remove_if_exists(tmp_manifest)
            print(f"Running single-invocation batch RVC on {len(rvc_jobs)} Zero Two / Hiro clips...", flush=True)
            subprocess.run([RVC_PYTHON, "-u", RVC_INFER_SCRIPT, "--manifest", manifest_path], check=True)
            _remove_if_exists(manifest_path)

        # Stage 3: Post-RVC trim, EQ, RMS normalization, Scene 7 -1.5st fatigue drop, and slot-fitting
        for item in pending_items:
            if item["kind"] == "ready":
                phrase_records.append({k: v for k, v in item.items() if k not in ("kind", "max_dur")})
                continue

            sid = item["scene_id"]
            speaker = item["speaker"]
            wav_path = item["wav_path"]
            vo_start = item["target_start"]
            max_dur = item["max_dur"]

            if item["kind"] == "rvc_split2":
                p1_wav = wav_path.replace(".wav", "_p1.wav")
                p2_wav = wav_path.replace(".wav", "_p2.wav")
                b1 = _postprocess_rvc_wav(item["rvc_paths"][0], p1_wav, speaker, pitch_st=0.0)
                # Apply -1.5st fatigue pitch drop post-RVC on Scene 7 part 2
                b2 = _postprocess_rvc_wav(item["rvc_paths"][1], p2_wav, speaker, pitch_st=-1.5)
                pause = np.zeros(int(0.14 * SR), dtype=np.float32)
                foley_markers["cup_clink_s7"] = vo_start + (len(b1) + len(pause)) / SR
                buf = np.concatenate([b1, pause, b2])
                write_wav_mono(wav_path, buf)
            else:
                buf = _postprocess_rvc_wav(item["rvc_paths"][0], wav_path, speaker, pitch_st=0.0)
                if sid == 8:
                    foley_markers["lgtm_click_s8"] = vo_start + (len(buf) / SR) * 0.78

            for tmp_p in item["tts_paths"] + item["rvc_paths"]:
                _remove_if_exists(tmp_p)

            actual_dur = len(buf) / SR
            if actual_dur > max_dur:
                buf = tighten_internal_pauses(buf)
                write_wav_mono(wav_path, buf)
                actual_dur = len(buf) / SR
            if actual_dur > max_dur:
                tempo = min(1.85, (actual_dur / max_dur) * 1.02)
                tmp_fit = _temp_sibling(wav_path, suffix="_fit.wav")
                try:
                    _atomic_replace(wav_path, tmp_fit)
                    ffmpeg_process_wav(tmp_fit, wav_path, [f"atempo={tempo:.4f}"])
                finally:
                    _remove_if_exists(tmp_fit)
                buf = _normalize_rms(read_wav_mono(wav_path), RVC_PROFILES[speaker]["target_rms"])
                write_wav_mono(wav_path, buf)
            if sid == 8:
                foley_markers["lgtm_click_s8"] = vo_start + (len(buf) / SR) * 0.78

            phrase_records.append({
                "pid": item["pid"],
                "scene_id": sid,
                "speaker": speaker,
                "voice": item["voice"],
                "text": item["text"],
                "words": item["words"],
                "caption_chunks": item["caption_chunks"],
                "power": item["power"],
                "target_start": vo_start,
                "target_end": item["target_end"],
                "gain": item["gain"],
                "wav_path": wav_path,
                "vo_dur": round(len(buf) / SR, 3),
            })
    finally:
        _cleanup_vo_intermediates()

    return phrase_records, foley_markers


# --- Procedural SFX & Foley Synthesizers ---

def synth_vine_boom_record_scratch() -> np.ndarray:
    """0:08 - Quick vinyl record scratch into heavy sub-bass Vine Boom."""
    dur = 1.15
    n = int(dur * SR)
    out = np.zeros(n, dtype=np.float32)

    sc_n = int(0.16 * SR)
    tsc = np.arange(sc_n, dtype=np.float32) / SR
    scratch_freq = 1350.0 * np.exp(-tsc * 14.0) + 180.0 * np.sin(2 * np.pi * 45.0 * tsc)
    phase = 2 * np.pi * np.cumsum(scratch_freq) / SR
    scratch = 0.38 * np.sin(phase) * np.exp(-tsc * 10.0)
    rng = np.random.default_rng(42)
    scratch += 0.12 * rng.normal(0.0, 1.0, sc_n).astype(np.float32) * np.exp(-tsc * 16.0)
    out[:sc_n] += scratch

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

    n1 = int(0.11 * SR)
    t1 = np.arange(n1, dtype=np.float32) / SR
    tone1 = (
        0.55 * np.sin(2 * np.pi * 440.0 * t1)
        + 0.30 * np.sin(2 * np.pi * 622.25 * t1)
        + 0.15 * np.sin(2 * np.pi * 880.0 * t1)
    ) * np.exp(-t1 * 18.0)
    out[:n1] += 0.52 * tone1

    i2 = int(0.09 * SR)
    t2 = np.arange(n - i2, dtype=np.float32) / SR
    tone2 = (
        0.60 * np.sin(2 * np.pi * 783.99 * t2)
        + 0.28 * np.sin(2 * np.pi * 1567.98 * t2)
        + 0.12 * np.sin(2 * np.pi * 2351.97 * t2)
    ) * np.exp(-t2 * 6.2)
    out[i2:] += 0.58 * tone2

    sparkle_notes = [
        (0.20, 1567.98),
        (0.27, 2093.00),
        (0.34, 2637.02),
        (0.41, 3135.96),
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

    sweep = 730.0 + 230.0 * np.sin(2 * np.pi * 2.2 * t - np.pi / 2)
    phase = 2 * np.pi * np.cumsum(sweep) / SR
    siren = (
        0.65 * np.sin(phase)
        + 0.25 * np.sin(2 * phase)
        + 0.15 * np.sin(3 * phase)
    )
    pulse = 0.55 + 0.45 * (0.5 + 0.5 * np.sin(2 * np.pi * 2.2 * t))
    ramp_in = np.minimum(1.0, t / 0.12)
    end_swell = 0.65 + 0.35 * np.clip((t - 4.5) / 1.5, 0.0, 1.0)
    out = 0.36 * siren * pulse * ramp_in * end_swell

    fade_end = int(0.0015 * SR)
    out[-fade_end:] *= np.linspace(1.0, 0.0, fade_end, dtype=np.float32)
    return np.clip(out, -0.95, 0.95)


# --- Crisp Foley Synthesizers ---

def synth_foley_laptop_slam() -> np.ndarray:
    """Crisp desk thud + aluminum laptop lid/chassis snap."""
    dur = 0.26
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(101)
    thud = 0.72 * np.sin(2 * np.pi * (120.0 * np.exp(-t * 28.0) + 42.0) * t) * np.exp(-t * 22.0)
    clack = 0.42 * np.sin(2 * np.pi * 920.0 * t) * np.exp(-t * 65.0)
    snap_noise = 0.35 * rng.normal(0.0, 1.0, n).astype(np.float32) * np.exp(-t * 48.0)
    return np.clip(thud + clack + snap_noise, -0.95, 0.95)


def synth_foley_cup_clink() -> np.ndarray:
    """Ceramic mug / iced-coffee glass clink."""
    dur = 0.32
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    clink = (
        0.55 * np.sin(2 * np.pi * 2480.0 * t) * np.exp(-t * 22.0)
        + 0.35 * np.sin(2 * np.pi * 3920.0 * t) * np.exp(-t * 28.0)
        + 0.25 * np.sin(2 * np.pi * 5140.0 * t) * np.exp(-t * 34.0)
    ) * np.minimum(1.0, t / 0.002)
    return np.clip(clink, -0.95, 0.95)


def synth_foley_mouse_click() -> np.ndarray:
    """Sharp tactile mouse button click (press + release)."""
    dur = 0.14
    n = int(dur * SR)
    out = np.zeros(n, dtype=np.float32)
    rng = np.random.default_rng(202)
    for offset, pitch, amp in [(0.000, 3200.0, 0.75), (0.048, 2500.0, 0.52)]:
        i0 = int(offset * SR)
        m = int(0.025 * SR)
        lt = np.arange(m, dtype=np.float32) / SR
        tick = (
            amp * np.sin(2 * np.pi * pitch * lt) * np.exp(-lt * 190.0)
            + 0.30 * amp * rng.normal(0.0, 1.0, m).astype(np.float32) * np.exp(-lt * 220.0)
        )
        out[i0:i0 + m] += tick
    return np.clip(out, -0.95, 0.95)


def synth_foley_glitch_chirp() -> np.ndarray:
    """Short digital glitch chirp for Strelizia punchlines."""
    dur = 0.14
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    step_f = np.where(t < 0.045, 1680.0, np.where(t < 0.09, 2450.0, 1120.0))
    phase = 2 * np.pi * np.cumsum(step_f) / SR
    chirp = (0.65 * np.sin(phase) + 0.35 * np.sign(np.sin(phase))) * np.exp(-t * 16.0)
    return np.clip(0.55 * chirp, -0.95, 0.95)


def synth_hiro_sigh() -> np.ndarray:
    """Breathy exhausted human exhale/sigh before 'It's Friday at 4:55 PM. LGTM.'"""
    dur = 0.52
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(303)
    # Filtered breath noise via 2-pole moving-average / band shaping
    white = rng.normal(0.0, 1.0, n).astype(np.float32)
    lp = np.convolve(white, np.ones(18, dtype=np.float32) / 18.0, mode="same")
    hp_diff = lp - np.convolve(lp, np.ones(75, dtype=np.float32) / 75.0, mode="same")
    breath_env = np.minimum(1.0, t / 0.07) * np.exp(-t * 4.2)
    # Subtle soft low vocal-tract exhale tone dropping from 155Hz -> 108Hz
    f_ex = 155.0 * np.exp(-t * 1.1) + 10.0
    p_ex = 2 * np.pi * np.cumsum(f_ex) / SR
    vocal_air = 0.14 * np.sin(p_ex) * np.exp(-t * 5.5) * np.minimum(1.0, t / 0.08)
    sigh = (1.15 * hp_diff + vocal_air) * breath_env
    return np.clip(sigh, -0.95, 0.95)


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

    beat = 60.0 / 112.0
    bar_dur = 4 * beat
    funk_end = 8.00
    n_funk_bars = int(np.ceil(funk_end / bar_dur))
    funk_chords = [
        [261.63, 329.63, 392.00, 493.88],
        [220.00, 261.63, 329.63, 392.00],
        [174.61, 220.00, 261.63, 349.23],
        [196.00, 246.94, 293.66, 392.00],
    ]
    funk_bass = [130.81, 110.00, 87.31, 98.00]

    for b in range(n_funk_bars):
        b_start = b * bar_dur
        chord = funk_chords[b % len(funk_chords)]
        bass_f = funk_bass[b % len(funk_bass)]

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

    i_8 = int(8.00 * SR)
    bgm[i_8 - int(0.002 * SR):i_8] *= np.linspace(1.0, 0.0, int(0.002 * SR), dtype=np.float32)

    piano_end = 66.00
    piano_events = [
        (56.00, [220.00, 329.63, 440.00, 523.25], 2.8, 0.10),
        (57.20, [659.25], 1.6, 0.07),
        (58.50, [174.61, 261.63, 349.23, 440.00], 2.8, 0.11),
        (59.80, [587.33], 1.6, 0.07),
        (61.00, [130.81, 261.63, 329.63, 392.00], 2.8, 0.11),
        (62.30, [523.25], 1.6, 0.075),
        (63.50, [196.00, 293.66, 392.00, 493.88], 2.5, 0.11),
        (64.70, [493.88], 1.3, 0.07),
    ]
    for st, freqs, pdur, amp in piano_events:
        i0 = int(st * SR)
        i1 = min(int(piano_end * SR), i0 + int(pdur * SR))
        if i1 <= i0:
            continue
        lt = np.arange(i1 - i0, dtype=np.float32) / SR
        env = np.minimum(1.0, lt / 0.018) * np.exp(-lt * 1.15)
        chord_buf = np.zeros(i1 - i0, dtype=np.float32)
        for f in freqs:
            chord_buf += (
                0.70 * np.sin(2 * np.pi * f * lt)
                + 0.22 * np.sin(4 * np.pi * f * lt) * np.exp(-lt * 2.5)
                + 0.08 * np.sin(6 * np.pi * f * lt) * np.exp(-lt * 4.0)
            )
        bgm[i0:i1] += amp * (chord_buf / len(freqs)) * env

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

    phrase_records, foley_markers = asyncio.run(synth_phrases(script))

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
            "emotion": sc.get("emotion", "neutral"),
            "scene_start": float(sc["start_sec"]),
            "scene_end": float(sc["end_sec"]),
            "scene_dur": round(float(sc["end_sec"]) - float(sc["start_sec"]), 3),
            "phrases": sc_phrases,
            "words": all_words,
            "sfx": sc.get("sfx"),
            "sfx_time_sec": sc.get("sfx_time_sec"),
        })

    # Generate & save all 5 core SFX files + 5 foley assets
    sfx_vine = synth_vine_boom_record_scratch()
    sfx_win = synth_windows_error_ding_sparkle()
    sfx_crickets = synth_crickets()
    sfx_notif = synth_notification_spam()
    sfx_klaxon = synth_red_alert_klaxon_cutoff()

    foley_slam = synth_foley_laptop_slam()
    foley_clink = synth_foley_cup_clink()
    foley_click = synth_foley_mouse_click()
    foley_glitch = synth_foley_glitch_chirp()
    foley_sigh = synth_hiro_sigh()

    write_wav_mono(os.path.join(SFX_DIR, "01_vine_boom_record_scratch.wav"), sfx_vine)
    write_wav_mono(os.path.join(SFX_DIR, "02_windows_error_ding_sparkle.wav"), sfx_win)
    write_wav_mono(os.path.join(SFX_DIR, "03_crickets.wav"), sfx_crickets)
    write_wav_mono(os.path.join(SFX_DIR, "04_notification_spam.wav"), sfx_notif)
    write_wav_mono(os.path.join(SFX_DIR, "05_red_alert_klaxon_cutoff.wav"), sfx_klaxon)

    write_wav_mono(os.path.join(SFX_DIR, "foley_laptop_slam.wav"), foley_slam)
    write_wav_mono(os.path.join(SFX_DIR, "foley_cup_clink.wav"), foley_clink)
    write_wav_mono(os.path.join(SFX_DIR, "foley_mouse_click.wav"), foley_click)
    write_wav_mono(os.path.join(SFX_DIR, "foley_glitch_chirp.wav"), foley_glitch)
    write_wav_mono(os.path.join(SFX_DIR, "foley_hiro_sigh.wav"), foley_sigh)

    sfx_track = np.zeros(n_total, dtype=np.float32)
    # 5 core SFX cues
    place_sfx(sfx_track, sfx_vine, 8.00, gain=0.88)
    place_sfx(sfx_track, sfx_win, 29.00, gain=0.84)
    place_sfx(sfx_track, sfx_crickets, 45.00, gain=0.80)
    place_sfx(sfx_track, sfx_notif, 55.00, gain=0.85)
    place_sfx(sfx_track, sfx_klaxon, 69.00, gain=0.72)

    # Crisp foley layered onto punchline transients
    place_sfx(sfx_track, foley_slam, 0.12, gain=0.62)                                  # Laptop slam (Scene 1)
    place_sfx(sfx_track, foley_clink, 24.40, gain=0.38)                                 # Iced coffee clink (Scene 3)
    place_sfx(sfx_track, foley_glitch, foley_markers.get("glitch_s4", 34.2), gain=0.45) # WebAssembly glitch chirp (Scene 4)
    place_sfx(sfx_track, foley_clink, foley_markers.get("cup_clink_s7", 58.3), gain=0.46) # Cold coffee mug clink (Scene 7)
    place_sfx(sfx_track, foley_sigh, 66.00, gain=0.82)                                  # Breathy sigh before LGTM (Scene 8)
    place_sfx(sfx_track, foley_click, foley_markers.get("lgtm_click_s8", 68.1), gain=0.58) # Mouse click on LGTM (Scene 8)
    place_sfx(sfx_track, foley_glitch, foley_markers.get("glitch_s9", 71.2), gain=0.55) # Glitch chirp on 20k hotfix PR (Scene 9)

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

    tmp_master = _temp_sibling(MASTER_WAV, suffix=".wav")
    try:
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", RAW_WAV,
                "-af", af_str,
                "-ar", str(SR), "-ac", "1", tmp_master,
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        _atomic_replace(tmp_master, MASTER_WAV)
    finally:
        _remove_if_exists(tmp_master)
    _remove_if_exists(RAW_WAV)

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
    tmp_timing = _temp_sibling(TIMING_PATH, suffix=".json")
    try:
        with open(tmp_timing, "w", encoding="utf-8") as f:
            json.dump(timing_data, f, ensure_ascii=False, indent=2)
        _atomic_replace(tmp_timing, TIMING_PATH)
    finally:
        _remove_if_exists(tmp_timing)

    print(
        f"Generated {MASTER_WAV} ({total_dur:.2f}s, {n_frames} frames @ {FPS}fps, "
        f"LUFS={measured_lufs}) and {TIMING_PATH}"
    )


if __name__ == "__main__":
    main()
