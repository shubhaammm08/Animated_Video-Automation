"""
30-Second Episode 0 Audio Pipeline for Project 32 (Darling in the DevOps Ep. 0):
- Zero Two (en-HK-YanNeural + RVC v2 zeroTwo-v2.pth, f0=+3)
- Hiro (en-HK-SamNeural + RVC v2 kuma6_hiro_Hiro_e600_s1800.pth, f0=-4)
- Strelizia (en-US-AnaNeural + mecha vocoder reverb)
- Upbeat anime-funk BGM (0:00-0:09, cut dead at 9.0s, swell back at 26.0s-30.0s)
- SFX: Vine Boom @ 9.0s, Windows Error Ding @ 19.0s, Stamp Thud @ 29.85s
- Exports 30.00s master_mix.wav (-14 LUFS) and timing.json @ 60fps
"""
import asyncio
import json
import os
import shutil
import subprocess
import wave
import edge_tts
import numpy as np

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
P30_DIR = os.path.join(os.path.dirname(BASE_DIR), "30-darling-in-the-devops")
RVC_PYTHON = os.path.join(P30_DIR, ".venv-rvc", "Scripts", "python.exe")
RVC_INFER_SCRIPT = os.path.join(P30_DIR, "tools", "rvc_infer.py")
P30_SFX_DIR = os.path.join(P30_DIR, "assets", "audio", "sfx")

SCRIPT_PATH = os.path.join(BASE_DIR, "script.json")
AUDIO_DIR = os.path.join(BASE_DIR, "assets", "audio")
VO_DIR = os.path.join(AUDIO_DIR, "vo")
SFX_DIR = os.path.join(AUDIO_DIR, "sfx")
RAW_WAV = os.path.join(AUDIO_DIR, "master_mix_raw.wav")
MASTER_WAV = os.path.join(AUDIO_DIR, "master_mix.wav")
TIMING_PATH = os.path.join(AUDIO_DIR, "timing.json")

SR = 44100
FPS = 60
TOTAL_DUR = 71.0

SPEAKER_VOICES = {
    "zero_two": "en-HK-YanNeural",
    "hiro": "en-HK-SamNeural",
    "strelizia": "en-US-AnaNeural",
}

RVC_PROFILES = {
    "zero_two": {
        "model": "zeroTwo-v2.pth",
        "index": "added_IVF643_Flat_nprobe_1_RVC2-Voice_zero-two_darling-in-the-franxx-_v2.index",
        "f0_up_key": 3.0,
        "target_rms": 0.085,
    },
}


def read_wav_mono(path: str) -> np.ndarray:
    with wave.open(path, "rb") as wf:
        frames = wf.readframes(wf.getnframes())
    return np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0


def write_wav_mono(path: str, buf: np.ndarray, sr: int = SR) -> None:
    pcm = (np.clip(buf, -0.99, 0.99) * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def trim_silence(buf: np.ndarray, thresh: float = 0.008) -> np.ndarray:
    nz = np.where(np.abs(buf) > thresh)[0]
    if len(nz) == 0:
        return buf
    return buf[max(0, int(nz[0]) - int(0.02 * SR)) : min(len(buf), int(nz[-1]) + int(0.03 * SR))]


def norm_rms(buf: np.ndarray, target_rms: float) -> np.ndarray:
    rms = float(np.sqrt(np.mean(buf ** 2)) + 1e-8)
    out = buf * (target_rms / rms)
    pk = float(np.max(np.abs(out)) + 1e-8)
    return out * (0.92 / pk) if pk > 0.92 else out


async def _synth_tts(text: str, voice: str, rate: str, pitch: str, mp3_p: str, wav_p: str) -> None:
    await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(mp3_p)
    subprocess.run(["ffmpeg", "-y", "-i", mp3_p, "-ar", str(SR), "-ac", "1", wav_p],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def synth_anime_funk_bgm(dur_s: float) -> np.ndarray:
    n = int(dur_s * SR)
    t = np.arange(n, dtype=np.float32) / SR
    beat = 0.5  # 120 BPM
    kick_env = np.exp(-((t % beat) / 0.08))
    kick = np.sin(2 * np.pi * (110.0 * np.exp(-((t % beat) * 14.0)) + 48.0) * (t % beat)) * kick_env * 0.45
    bass_notes = [110.0, 110.0, 130.8, 146.8]
    bass_f = np.array([bass_notes[int((ti / beat)) % 4] for ti in t], dtype=np.float32)
    bass = np.tanh(np.sin(2 * np.pi * bass_f * t) * 1.6) * 0.22
    arp_notes = [440.0, 523.25, 659.25, 783.99]
    arp_f = np.array([arp_notes[int((ti / 0.125)) % 4] for ti in t], dtype=np.float32)
    arp = np.sin(2 * np.pi * arp_f * t) * np.exp(-((t % 0.125) / 0.05)) * 0.12
    bgm = kick + bass + arp
    # Envelope: warm rooftop beat 0..21s, soft dreamy pad 21..27s (inner thought), classroom 27..32s, cafe 43..65s
    env = np.zeros(n, dtype=np.float32)
    env[: int(21.0 * SR)] = 0.13
    env[int(21.0 * SR) : int(27.0 * SR)] = 0.05
    env[int(27.0 * SR) : int(32.0 * SR)] = 0.11
    env[int(43.0 * SR) :] = np.linspace(0.08, 0.15, n - int(43.0 * SR))
    out = bgm * env

    # Keyboard clack bursts during live typing window (32.1..34.1s)
    rng = np.random.default_rng(7)
    kt = 32.1
    while kt < 34.1:
        ki = int(kt * SR)
        kl = int(0.025 * SR)
        if ki + kl < n:
            t_c = np.arange(kl, dtype=np.float32) / SR
            clack = (np.sin(2 * np.pi * 1650.0 * t_c) * 0.18 + rng.normal(0, 0.08, kl).astype(np.float32)) * np.exp(-t_c * 140.0)
            out[ki : ki + kl] += clack
        kt += 0.10 + (int(kt * 100) % 3) * 0.02
    return out


async def main_async() -> None:
    os.makedirs(VO_DIR, exist_ok=True)
    os.makedirs(SFX_DIR, exist_ok=True)
    with open(SCRIPT_PATH, "r", encoding="utf-8") as f:
        script = json.load(f)

    rvc_jobs = []
    scenes_meta = []
    for sc in script["scenes"]:
        sid = sc["id"]
        spk = sc["speaker"]
        ph = sc["phrases"][0]
        mp3_p = os.path.join(VO_DIR, f"s{sid:02d}_{spk}.mp3")
        raw_p = os.path.join(VO_DIR, f"s{sid:02d}_{spk}_raw.wav")
        out_p = os.path.join(VO_DIR, f"s{sid:02d}_{spk}.wav")
        rate = "+10%" if spk == "strelizia" else ("-4%" if spk == "hiro" else "-2%")
        pitch = "+8Hz" if spk == "strelizia" else ("-6Hz" if spk == "hiro" else "+5Hz")
        await _synth_tts(ph["text"], SPEAKER_VOICES[spk], rate, pitch, mp3_p, raw_p)
        if spk in RVC_PROFILES:
            prof = RVC_PROFILES[spk]
            if sc.get("inner_thought"):
                # Dreamy inner-monologue reverb (keep s03 fresh)
                rvc_out = os.path.join(VO_DIR, f"s{sid:02d}_{spk}_thought_rvc.wav")
                if not (os.path.isfile(rvc_out) and os.path.getsize(rvc_out) > 1000):
                    rvc_jobs.append({
                        "input_wav": raw_p, "output_wav": rvc_out,
                        "model": prof["model"], "index": prof["index"],
                        "f0_up_key": prof["f0_up_key"], "f0_method": "rmvpe",
                        "index_rate": 0.18, "resample_sr": SR,
                        "rms_mix_rate": 0.25, "protect": 0.42,
                    })
            else:
                rvc_out = os.path.join(VO_DIR, f"s{sid:02d}_{spk}_rvc.wav")
                if not (os.path.isfile(rvc_out) and os.path.getsize(rvc_out) > 1000):
                    rvc_jobs.append({
                        "input_wav": raw_p, "output_wav": rvc_out,
                        "model": prof["model"], "index": prof["index"],
                        "f0_up_key": prof["f0_up_key"], "f0_method": "rmvpe",
                        "index_rate": 0.18, "resample_sr": SR,
                        "rms_mix_rate": 0.25, "protect": 0.42,
                    })
            scenes_meta.append((sc, ph, out_p, rvc_out, spk))
        elif spk == "hiro":
            subprocess.run(
                ["ffmpeg", "-y", "-i", raw_p, "-filter:a", "highpass=f=85,lowpass=f=7500,equalizer=f=180:t=q:w=1.2:g=2", "-ar", str(SR), "-ac", "1", out_p],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            scenes_meta.append((sc, ph, out_p, None, spk))
        else:
            subprocess.run(
                ["ffmpeg", "-y", "-i", raw_p, "-filter:a", "aecho=0.8:0.88:12:0.35", "-ar", str(SR), "-ac", "1", out_p],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            scenes_meta.append((sc, ph, out_p, None, spk))

    if rvc_jobs:
        manifest_p = os.path.join(VO_DIR, "rvc_manifest.json")
        with open(manifest_p, "w", encoding="utf-8") as mf:
            json.dump(rvc_jobs, mf, indent=2)
        subprocess.run([RVC_PYTHON, "-u", RVC_INFER_SCRIPT, "--manifest", manifest_p], check=True)

    n_total = int(TOTAL_DUR * SR)
    master = synth_anime_funk_bgm(TOTAL_DUR)
    dlg_only = np.zeros(n_total, dtype=np.float32)

    scenes_out = []
    for sc, ph, out_p, rvc_out, spk in scenes_meta:
        src_p = rvc_out if rvc_out else out_p
        buf = trim_silence(read_wav_mono(src_p))
        max_dur = (sc["end_sec"] - sc["start_sec"]) - 0.22
        actual_dur = len(buf) / SR
        if actual_dur > max_dur:
            tempo = min(1.45, actual_dur / max_dur)
            tmp_f = out_p.replace(".wav", "_fit.wav")
            write_wav_mono(tmp_f, buf)
            subprocess.run(["ffmpeg", "-y", "-i", tmp_f, "-filter:a", f"atempo={tempo:.4f}", "-ar", str(SR), "-ac", "1", out_p],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            buf = trim_silence(read_wav_mono(out_p))
        else:
            write_wav_mono(out_p, buf)

        if sc.get("inner_thought"):
            tmp_th = out_p.replace(".wav", "_th.wav")
            write_wav_mono(tmp_th, buf)
            subprocess.run(
                ["ffmpeg", "-y", "-i", tmp_th, "-filter:a", "aecho=0.8:0.88:55:0.32,lowpass=f=5200", "-ar", str(SR), "-ac", "1", out_p],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            buf = trim_silence(read_wav_mono(out_p))

        target_rms = 0.074 if sc.get("inner_thought") else (RVC_PROFILES[spk]["target_rms"] if spk in RVC_PROFILES else (0.105 if spk == "hiro" else 0.095))
        buf = norm_rms(buf, target_rms)
        i0 = int(ph["start_sec"] * SR)
        i1 = min(n_total, i0 + len(buf))
        dlg_only[i0:i1] += buf[: i1 - i0]
        master[i0:i1] += buf[: i1 - i0]

        dur_s = (i1 - i0) / SR
        w_list = ph["words"]
        step = dur_s / max(1, len(w_list))
        timed_words = [{"word": w, "start": round(ph["start_sec"] + wi * step, 3), "end": round(ph["start_sec"] + (wi + 1) * step, 3)}
                       for wi, w in enumerate(w_list)]
        scenes_out.append({
            "id": sc["id"], "role": sc["role"], "speaker": spk,
            "inner_thought": bool(sc.get("inner_thought", False)),
            "scene_start": sc["start_sec"], "scene_end": sc["end_sec"],
            "scene_dur": round(sc["end_sec"] - sc["start_sec"], 3),
            "phrases": [{"vo_start": ph["start_sec"], "vo_dur": round(dur_s, 3), "words": timed_words, "caption_chunks": ph["caption_chunks"]}],
            "words": timed_words,
        })

    # Layer SFX from Project 30
    sfx_map = [
        (10.95, "foley_mouse_click.wav", 0.50),
        (34.15, "01_vine_boom_record_scratch.wav", 0.45),
        (43.0, "foley_cup_clink.wav", 0.55),
        (54.45, "02_windows_error_ding_sparkle.wav", 0.50),
    ]
    for ts, fname, gain in sfx_map:
        sp = os.path.join(P30_SFX_DIR, fname)
        if os.path.isfile(sp):
            shutil.copy2(sp, os.path.join(SFX_DIR, fname))
            sb = read_wav_mono(sp) * gain
            i0 = int(ts * SR)
            i1 = min(n_total, i0 + len(sb))
            master[i0:i1] += sb[: i1 - i0]

    write_wav_mono(RAW_WAV, master)
    subprocess.run(
        ["ffmpeg", "-y", "-i", RAW_WAV, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "1", MASTER_WAV],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    hop = SR // FPS
    n_frames = int(TOTAL_DUR * FPS)
    rms_vals = [float(np.sqrt(np.mean(dlg_only[f * hop : (f + 1) * hop] ** 2))) for f in range(n_frames)]
    rmax = max(rms_vals) + 1e-8
    lip_sync_rms = [round(v / rmax, 3) for v in rms_vals]

    with open(TIMING_PATH, "w", encoding="utf-8") as f:
        json.dump({
            "total_duration": TOTAL_DUR, "fps": FPS,
            "master_wav": MASTER_WAV, "scenes": scenes_out, "lip_sync_rms": lip_sync_rms,
        }, f, indent=2)
    print(f"Generated Ep. 0 audio {MASTER_WAV} ({TOTAL_DUR:.2f}s, {n_frames} frames @ {FPS}fps)")


if __name__ == "__main__":
    asyncio.run(main_async())
