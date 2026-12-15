"""
100% Open-Source Local Audio Pipeline for Project 26 (Zorg-7 & Raj UPA):
- Local Piper TTS (hi_IN-pratham-medium & hi_IN-rohan-medium) with regex Hindi/acronym normalization
- pydub silence trimming (< -45 dBFS) + tight 160ms inter-turn pauses
- Pure instrumental quirky pizzicato/marimba loop (bgm_quirky.wav) + 4 micro-SFX
  (ui_pop_wood, record_scratch_short, digital_blip_sequence, stamp_thud)
- FFmpeg sidechaincompress auto-ducking (-24 dB under dialogue) + amix
- librosa.feature.rms per-frame extraction for 3-state mouth lip-sync
"""
import json
import os
import re
import subprocess
import wave
import librosa
import numpy as np
from piper.voice import PiperVoice, SynthesisConfig
from pydub import AudioSegment
from pydub.silence import detect_nonsilent

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(os.path.dirname(BASE_DIR))
PIPER_DIR = os.path.join(ROOT_DIR, "models", "piper")
SCRIPT_PATH = os.path.join(BASE_DIR, "script.json")
AUDIO_DIR = os.path.join(BASE_DIR, "assets", "audio")
VO_DIR = os.path.join(AUDIO_DIR, "vo")
SFX_DIR = os.path.join(AUDIO_DIR, "sfx")
TIMING_PATH = os.path.join(AUDIO_DIR, "timing.json")
DIALOGUE_WAV = os.path.join(AUDIO_DIR, "dialogue.wav")
SFX_WAV = os.path.join(AUDIO_DIR, "sfx.wav")
BGM_WAV = os.path.join(AUDIO_DIR, "bgm_quirky.wav")
MASTER_WAV = os.path.join(AUDIO_DIR, "master_mix.wav")

SR = 22050
FPS = 30

ACRONYM_MAP = [
    (r"\bChatGPT\b", "चैट जीपीटी"),
    (r"\bAI\b", "ए-आई"),
    (r"\bTokens\b", "टोकन्स"),
    (r"\bLLMs?\b", "एल एल एम"),
]


def normalize_hindi_for_piper(text: str) -> str:
    """Prevent trailing 'हैं' vowel stretching and map English acronyms phonetically."""
    for pat, repl in ACRONYM_MAP:
        text = re.sub(pat, repl, text, flags=re.IGNORECASE)
    text = re.sub(r"हैं(\s*[।!?—]*)$", r"हैं,\1", text.strip())
    text = re.sub(r"हैं\s+", "हैं, ", text)
    return text


def trim_silence_pydub(seg: AudioSegment, thresh_dbfs: float = -45.0) -> AudioSegment:
    ranges = detect_nonsilent(seg, min_silence_len=40, silence_thresh=thresh_dbfs)
    if not ranges:
        return seg
    start_ms = max(0, ranges[0][0] - 25)
    end_ms = min(len(seg), ranges[-1][1] + 35)
    return seg[start_ms:end_ms]


def write_mono_wav(path: str, arr: np.ndarray, sr: int = SR) -> None:
    arr = np.clip(arr, -0.98, 0.98)
    pcm = (arr * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def generate_quirky_bgm(path: str, dur: float = 12.0) -> None:
    """Pure instrumental quirky pizzicato + marimba comedy loop (zero speech bleed)."""
    n = int(dur * SR)
    buf = np.zeros(n, dtype=np.float32)
    notes = [261.63, 329.63, 392.00, 329.63, 293.66, 349.23, 440.00, 349.23,
             246.94, 293.66, 392.00, 293.66, 261.63, 329.63, 392.00, 523.25]
    step = dur / 32.0
    for idx in range(32):
        t0 = idx * step
        f = notes[idx % len(notes)]
        i0 = int(t0 * SR)
        i1 = min(n, i0 + int(0.32 * SR))
        lt = np.arange(i1 - i0, dtype=np.float32) / SR
        # Pizzicato pluck (fundamental + 2nd harmonic) + soft bass on even beats
        pluck = (0.65 * np.sin(2 * np.pi * f * lt) + 0.25 * np.sin(2 * np.pi * f * 2.0 * lt)) * np.exp(-lt * 11.0)
        buf[i0:i1] += 0.28 * pluck
        if idx % 2 == 0:
            bass_f = f * 0.5
            buf[i0:i1] += 0.16 * np.sin(2 * np.pi * bass_f * lt) * np.exp(-lt * 8.0)
    write_mono_wav(path, buf, SR)


def generate_micro_sfx() -> dict:
    """Synthesize local CC0-style micro-SFX (-10 dB peak normalized)."""
    os.makedirs(SFX_DIR, exist_ok=True)
    peak = 0.316  # -10 dBFS
    paths = {}

    # 1. ui_pop_wood.wav
    lt = np.arange(int(0.11 * SR), dtype=np.float32) / SR
    pop = np.sin(2 * np.pi * (420.0 + 380.0 * np.exp(-lt * 45.0)) * lt) * np.exp(-lt * 34.0)
    pop = pop / (np.max(np.abs(pop)) + 1e-6) * peak
    p1 = os.path.join(SFX_DIR, "ui_pop_wood.wav")
    write_mono_wav(p1, pop, SR)
    paths["ui_pop_wood"] = p1

    # 2. record_scratch_short.wav
    lt = np.arange(int(0.24 * SR), dtype=np.float32) / SR
    rng = np.random.default_rng(12)
    scr = (np.sin(2 * np.pi * (950.0 * np.exp(-lt * 6.0) + 180.0) * lt) * 0.6 +
           rng.normal(0, 0.25, len(lt)).astype(np.float32)) * np.exp(-lt * 10.0)
    scr = scr / (np.max(np.abs(scr)) + 1e-6) * peak
    p2 = os.path.join(SFX_DIR, "record_scratch_short.wav")
    write_mono_wav(p2, scr, SR)
    paths["record_scratch_short"] = p2

    # 3. digital_blip_sequence.wav
    blip = np.zeros(int(0.36 * SR), dtype=np.float32)
    for k, freq in enumerate([740.0, 987.77, 1318.51]):
        i0 = int(k * 0.09 * SR)
        i1 = min(len(blip), i0 + int(0.08 * SR))
        blt = np.arange(i1 - i0, dtype=np.float32) / SR
        blip[i0:i1] += np.sin(2 * np.pi * freq * blt) * np.exp(-blt * 28.0)
    blip = blip / (np.max(np.abs(blip)) + 1e-6) * peak
    p3 = os.path.join(SFX_DIR, "digital_blip_sequence.wav")
    write_mono_wav(p3, blip, SR)
    paths["digital_blip_sequence"] = p3

    # 4. stamp_thud.wav
    lt = np.arange(int(0.28 * SR), dtype=np.float32) / SR
    thud = np.sin(2 * np.pi * (140.0 * np.exp(-lt * 14.0) + 48.0) * lt) * np.exp(-lt * 12.0)
    thud = thud / (np.max(np.abs(thud)) + 1e-6) * peak
    p4 = os.path.join(SFX_DIR, "stamp_thud.wav")
    write_mono_wav(p4, thud, SR)
    paths["stamp_thud"] = p4

    return paths


def main() -> None:
    os.makedirs(VO_DIR, exist_ok=True)
    with open(SCRIPT_PATH, "r", encoding="utf-8") as f:
        script_data = json.load(f)

    pratham = PiperVoice.load(os.path.join(PIPER_DIR, "hi_IN-pratham-medium.onnx"))
    rohan = PiperVoice.load(os.path.join(PIPER_DIR, "hi_IN-rohan-medium.onnx"))

    sfx_paths = generate_micro_sfx()
    generate_quirky_bgm(BGM_WAV, dur=12.0)

    # Remove any old speech-bleed BGM
    old_bleed = os.path.join(AUDIO_DIR, "bgm_viral.mp3")
    if os.path.exists(old_bleed):
        os.remove(old_bleed)

    scenes = []
    dialogue_seg = AudioSegment.silent(duration=220, frame_rate=SR)
    sfx_events = []
    cur_ms = 220

    for idx, item in enumerate(script_data["scenes"]):
        speaker = item["speaker"]
        sc_start = round(cur_ms / 1000.0, 3)

        # Trigger board pop on every scene cut + specific micro-SFX
        sfx_events.append((sc_start, "ui_pop_wood"))
        if item["role"] == "zorg_literal":
            sfx_events.append((round(sc_start + 0.06, 3), "record_scratch_short"))
        elif item["role"] == "raj_confident":
            sfx_events.append((round(sc_start + 0.08, 3), "digital_blip_sequence"))
        elif item["role"] == "finale":
            sfx_events.append((round(sc_start + 0.08, 3), "stamp_thud"))

        voice_obj = rohan if speaker == "raj" else pratham
        len_scale = 0.85 if speaker == "raj" else (0.88 if speaker == "zorg" else 0.86)
        syn_cfg = SynthesisConfig(length_scale=len_scale)

        timed_words = []
        vo_start_ms = cur_ms

        for pidx, ph in enumerate(item["phrases"]):
            norm_txt = normalize_hindi_for_piper(ph["text"])
            raw_wav = os.path.join(VO_DIR, f"l{item['id']:02d}_p{pidx}_raw.wav")
            proc_wav = os.path.join(VO_DIR, f"l{item['id']:02d}_p{pidx}.wav")

            with wave.open(raw_wav, "wb") as wf:
                voice_obj.synthesize_wav(norm_txt, wf, syn_config=syn_cfg)

            # Slight +1.5 semitone pitch shift for Zorg-7 (Alien) via FFmpeg asetrate
            if speaker == "zorg":
                factor = 1.0905  # +1.5 semitones
                subprocess.run(
                    ["ffmpeg", "-y", "-i", raw_wav, "-af", f"asetrate={SR}*{factor},aresample={SR},atempo={1/factor}", "-ar", str(SR), "-ac", "1", proc_wav],
                    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                )
            else:
                subprocess.run(
                    ["ffmpeg", "-y", "-i", raw_wav, "-ar", str(SR), "-ac", "1", proc_wav],
                    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                )

            seg = trim_silence_pydub(AudioSegment.from_wav(proc_wav), thresh_dbfs=-45.0)
            seg_dur_s = len(seg) / 1000.0
            words = ph["words"]
            pw = set(ph.get("power", []))
            step = seg_dur_s / max(1, len(words))
            t_base = cur_ms / 1000.0
            for wi, wtxt in enumerate(words):
                timed_words.append({
                    "word": wtxt,
                    "is_power": wtxt in pw,
                    "start": round(t_base + wi * step, 3),
                    "end": round(t_base + (wi + 1) * step, 3),
                })

            dialogue_seg += seg
            cur_ms += len(seg)
            if pidx < len(item["phrases"]) - 1:
                dialogue_seg += AudioSegment.silent(duration=120, frame_rate=SR)
                cur_ms += 120

        # Tight 160ms inter-turn pause (or 900ms tail on final scene)
        tail_ms = 900 if idx == len(script_data["scenes"]) - 1 else 160
        dialogue_seg += AudioSegment.silent(duration=tail_ms, frame_rate=SR)
        cur_ms += tail_ms
        sc_end = round(cur_ms / 1000.0, 3)

        scenes.append({
            "id": item["id"],
            "role": item["role"],
            "speaker": speaker,
            "words": timed_words,
            "vo_start": round(vo_start_ms / 1000.0, 3),
            "scene_start": sc_start,
            "scene_end": sc_end,
            "scene_dur": round(sc_end - sc_start, 3),
        })

    dialogue_seg.export(DIALOGUE_WAV, format="wav")
    total_dur = round(len(dialogue_seg) / 1000.0, 3)

    # Build sfx.wav aligned to dialogue duration
    n_total = int(round(total_dur * SR))
    sfx_buf = np.zeros(n_total, dtype=np.float32)
    for t_ev, name in sfx_events:
        with wave.open(sfx_paths[name], "rb") as wf:
            ev_arr = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        i0 = max(0, int(round(t_ev * SR)))
        i1 = min(n_total, i0 + len(ev_arr))
        sfx_buf[i0:i1] += ev_arr[: i1 - i0]
    write_mono_wav(SFX_WAV, sfx_buf, SR)

    # FFmpeg sidechaincompress auto-ducking (-24 dB under dialogue) + amix
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", DIALOGUE_WAV,
            "-i", SFX_WAV,
            "-stream_loop", "-1", "-i", BGM_WAV,
            "-filter_complex",
            "[2:a]volume=0.18[bgm];"
            "[bgm][0:a]sidechaincompress=threshold=0.02:ratio=12:attack=20:release=250[ducked];"
            "[0:a][1:a][ducked]amix=inputs=3:duration=first:dropout_transition=0,loudnorm=I=-16:TP=-1.5:LRA=11",
            "-ar", "44100", "-ac", "2",
            MASTER_WAV,
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    # Extract per-frame RMS amplitude using librosa.feature.rms for 3-state mouth swaps
    y_dlg, sr_dlg = librosa.load(DIALOGUE_WAV, sr=SR)
    rms = librosa.feature.rms(y=y_dlg, hop_length=max(1, int(sr_dlg / FPS)))[0]
    rms_norm = rms / (rms.max() + 1e-6)
    lip_sync_rms = [round(float(v), 3) for v in rms_norm]

    with open(TIMING_PATH, "w", encoding="utf-8") as f:
        json.dump({
            "total_duration": total_dur,
            "fps": FPS,
            "reveal_t": scenes[script_data["climax_silence_drop_scene"] - 1]["scene_start"],
            "master_wav": MASTER_WAV,
            "scenes": scenes,
            "lip_sync_rms": lip_sync_rms,
        }, f, ensure_ascii=False, indent=2)

    print(f"Generated Piper + sidechaincompress {MASTER_WAV} ({total_dur:.2f}s, {len(lip_sync_rms)} RMS frames)")


if __name__ == "__main__":
    main()
