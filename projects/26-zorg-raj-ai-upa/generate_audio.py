"""
100% Open-Source Viral Music, SFX, Meme & Sarcasm Timing Pipeline for Project 26:
- Local Piper TTS (hi_IN-pratham-medium & hi_IN-rohan-medium) + regex Hindi normalization
- Sarcasm & Comedic Timing Engine:
  * [CUTOFF] on Scene 3 (zorg_literal): -160ms negative-gap overlap + +1.0st punchy + record_scratch
  * [DEADPAN_DRY_ROAST] on Scene 6 (finale): 750ms awkward DEADPAN_STARE silence (hard BGM mute),
    -2.0 semitone (0.8909x) 4:1 compressed dry roast prosody, vine_boom_soft + 450ms landing mute
- Ripple Meme Splitter: 1.05s meme_shock.wav + MEME_ZOOM after Scene 3
- librosa.onset.onset_strength beat-drop alignment + 3-stage gain envelope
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
BGM_WAV = os.path.join(AUDIO_DIR, "bgm_quirky.wav")
RAW_MIX_WAV = os.path.join(AUDIO_DIR, "master_raw.wav")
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


def apply_sarcastic_vocal_fx(input_wav: str, output_wav: str, mode: str, base_factor: float = 1.0) -> None:
    if mode == "DRY_ROAST":
        # -2.0 semitones (0.8909x) + 4:1 compressor for dry deadpan sarcasm
        r = 0.8909 * base_factor
        af = (
            f"asetrate={SR}*{r:.4f},aresample={SR},"
            f"atempo={1.0/r:.4f},"
            f"acompressor=threshold=-18dB:ratio=4:attack=10:release=120"
        )
    elif mode == "CUTOFF":
        # +1.0 semitone sharper interruption
        r = 1.0595 * base_factor
        af = f"asetrate={SR}*{r:.4f},aresample={SR},atempo={min(1.12, 1.02/base_factor):.4f}"
    elif base_factor != 1.0:
        af = f"asetrate={SR}*{base_factor:.4f},aresample={SR},atempo={1.0/base_factor:.4f}"
    else:
        af = "anull"
    subprocess.run(
        ["ffmpeg", "-y", "-i", input_wav, "-af", af, "-ar", str(SR), "-ac", "1", output_wav],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )


def ensure_sfx_and_meme() -> dict:
    os.makedirs(SFX_DIR, exist_ok=True)
    peak = 0.316  # -10 dBFS
    paths = {}

    lt = np.arange(int(0.11 * SR), dtype=np.float32) / SR
    pop = np.sin(2 * np.pi * (420.0 + 380.0 * np.exp(-lt * 45.0)) * lt) * np.exp(-lt * 34.0)
    p1 = os.path.join(SFX_DIR, "ui_pop_wood.wav")
    write_mono_wav(p1, pop / (np.max(np.abs(pop)) + 1e-6) * peak, SR)
    paths["pop"] = p1

    lt = np.arange(int(0.24 * SR), dtype=np.float32) / SR
    rng = np.random.default_rng(12)
    scr = (np.sin(2 * np.pi * (950.0 * np.exp(-lt * 6.0) + 180.0) * lt) * 0.6 +
           rng.normal(0, 0.25, len(lt)).astype(np.float32)) * np.exp(-lt * 10.0)
    p2 = os.path.join(SFX_DIR, "record_scratch_short.wav")
    write_mono_wav(p2, scr / (np.max(np.abs(scr)) + 1e-6) * peak, SR)
    paths["scratch"] = p2

    lt = np.arange(int(0.28 * SR), dtype=np.float32) / SR
    thud = np.sin(2 * np.pi * (140.0 * np.exp(-lt * 14.0) + 48.0) * lt) * np.exp(-lt * 12.0)
    p3 = os.path.join(SFX_DIR, "stamp_thud.wav")
    write_mono_wav(p3, thud / (np.max(np.abs(thud)) + 1e-6) * peak, SR)
    paths["thud"] = p3

    lt = np.arange(int(0.65 * SR), dtype=np.float32) / SR
    vboom = np.sin(2 * np.pi * (110.0 * np.exp(-lt * 5.0) + 42.0) * lt) * np.exp(-lt * 4.5)
    p4 = os.path.join(SFX_DIR, "vine_boom_soft.wav")
    write_mono_wav(p4, vboom / (np.max(np.abs(vboom)) + 1e-6) * 0.60, SR)
    paths["vine_boom"] = p4

    lt = np.arange(int(1.05 * SR), dtype=np.float32) / SR
    sting = (
        0.55 * np.sin(2 * np.pi * (220.0 * np.exp(-lt * 2.5) + 65.0) * lt) * np.exp(-lt * 2.2)
        + 0.30 * np.sin(2 * np.pi * 660.0 * lt) * np.exp(-lt * 4.5)
    )
    p5 = os.path.join(SFX_DIR, "meme_shock.wav")
    write_mono_wav(p5, sting / (np.max(np.abs(sting)) + 1e-6) * 0.78, SR)
    paths["meme_shock"] = p5

    lt = np.arange(int(0.22 * SR), dtype=np.float32) / SR
    cdrop = np.sin(2 * np.pi * (780.0 - 420.0 * (lt / 0.22)) * lt) * np.exp(-lt * 14.0)
    p6 = os.path.join(SFX_DIR, "coin_drop.wav")
    write_mono_wav(p6, cdrop / (np.max(np.abs(cdrop)) + 1e-6) * peak, SR)
    paths["coin_drop"] = p6

    return paths


def main() -> None:
    os.makedirs(VO_DIR, exist_ok=True)
    with open(SCRIPT_PATH, "r", encoding="utf-8") as f:
        script_data = json.load(f)

    pratham = PiperVoice.load(os.path.join(PIPER_DIR, "hi_IN-pratham-medium.onnx"))
    rohan = PiperVoice.load(os.path.join(PIPER_DIR, "hi_IN-rohan-medium.onnx"))
    sfx_paths = ensure_sfx_and_meme()

    pop_sfx = AudioSegment.from_file(sfx_paths["pop"]) - 4
    scratch_sfx = AudioSegment.from_file(sfx_paths["scratch"]) - 3
    thud_sfx = AudioSegment.from_file(sfx_paths["thud"]) - 1
    boom_sfx = AudioSegment.from_file(sfx_paths["vine_boom"]) - 4
    meme_sfx = AudioSegment.from_file(sfx_paths["meme_shock"]).normalize(headroom=1.5) - 1
    coin_sfx = AudioSegment.from_file(sfx_paths["coin_drop"]) - 2

    dialogue_track = AudioSegment.empty()
    current_ms = 0
    punchline_ms = 0
    sfx_events = []
    bgm_mute_windows = []
    visual_cues = []
    scenes = []

    for idx, item in enumerate(script_data["scenes"]):
        speaker = item["speaker"]
        role = item["role"]
        tag = item.get("tag", "NORMAL")

        # Deadpan silence beat before DRY_ROAST / DEADPAN line
        if "DEADPAN" in tag and idx > 0:
            deadpan_ms = 750
            dialogue_track += AudioSegment.silent(duration=deadpan_ms, frame_rate=SR)
            bgm_mute_windows.append((current_ms, current_ms + deadpan_ms))
            visual_cues.append({
                "type": "DEADPAN_STARE",
                "speaker": speaker,
                "start_s": round(current_ms / 1000.0, 3),
                "end_s": round((current_ms + deadpan_ms) / 1000.0, 3),
            })
            current_ms += deadpan_ms

        # Negative-gap Comedic Interruption (-160ms overlap)
        if tag == "CUTOFF" and idx > 0:
            overlap_ms = min(160, current_ms)
            current_ms -= overlap_ms
            dialogue_track = dialogue_track[:current_ms]
            sfx_events.append((max(0, current_ms - 40), scratch_sfx))

        sc_start_ms = current_ms
        voice_obj = rohan if speaker == "raj" else pratham
        len_scale = 0.85 if speaker == "raj" else (0.96 if "DRY_ROAST" in tag else (0.88 if speaker == "zorg" else 0.86))
        syn_cfg = SynthesisConfig(length_scale=len_scale)

        if idx > 0 and tag != "CUTOFF":
            sfx_events.append((max(0, sc_start_ms - 60), pop_sfx))
        if role == "finale":
            punchline_ms = sc_start_ms
            sfx_events.append((max(0, sc_start_ms - 80), thud_sfx))
        if item.get("iq_delta", 0) < 0:
            sfx_events.append((sc_start_ms + 350, coin_sfx))

        timed_words = []
        vo_start_ms = current_ms
        base_pitch = 1.0905 if (speaker == "zorg" and "DRY_ROAST" not in tag) else 1.0
        fx_mode = "DRY_ROAST" if "DRY_ROAST" in tag else ("CUTOFF" if tag == "CUTOFF" else "NORMAL")

        for pidx, ph in enumerate(item["phrases"]):
            norm_txt = normalize_hindi_for_piper(ph["text"])
            raw_wav = os.path.join(VO_DIR, f"l{item['id']:02d}_p{pidx}_raw.wav")
            proc_wav = os.path.join(VO_DIR, f"l{item['id']:02d}_p{pidx}.wav")

            with wave.open(raw_wav, "wb") as wf:
                voice_obj.synthesize_wav(norm_txt, wf, syn_config=syn_cfg)
            apply_sarcastic_vocal_fx(raw_wav, proc_wav, mode=fx_mode, base_factor=base_pitch)

            seg = trim_silence_pydub(AudioSegment.from_wav(proc_wav), thresh_dbfs=-45.0).normalize(headroom=1.0)
            seg_dur_s = len(seg) / 1000.0
            words = ph["words"]
            pw = set(ph.get("power", []))
            step = seg_dur_s / max(1, len(words))
            t_base = current_ms / 1000.0
            for wi, wtxt in enumerate(words):
                timed_words.append({
                    "word": wtxt,
                    "is_power": wtxt in pw,
                    "start": round(t_base + wi * step, 3),
                    "end": round(t_base + (wi + 1) * step, 3),
                })

            dialogue_track += seg
            current_ms += len(seg)
            if pidx < len(item["phrases"]) - 1:
                dialogue_track += AudioSegment.silent(duration=120, frame_rate=SR)
                current_ms += 120

        # Ripple Meme Insertion after zorg_literal
        if role == "zorg_literal":
            meme_start_ms = current_ms
            meme_end_ms = meme_start_ms + len(meme_sfx)
            dialogue_track += AudioSegment.silent(duration=len(meme_sfx), frame_rate=SR)
            sfx_events.append((meme_start_ms, meme_sfx))
            visual_cues.append({
                "type": "MEME_ZOOM",
                "speaker": "zorg",
                "start_s": round(meme_start_ms / 1000.0, 3),
                "end_s": round(meme_end_ms / 1000.0, 3),
            })
            current_ms = meme_end_ms
        elif "DRY_ROAST" in tag:
            sfx_events.append((max(0, current_ms - 180), boom_sfx))
            if idx < len(script_data["scenes"]) - 1:
                bgm_mute_windows.append((current_ms, current_ms + 450))
                dialogue_track += AudioSegment.silent(duration=650, frame_rate=SR)
                current_ms += 650
            # On final scene: 0ms trailing silence for seamless infinite loop
        else:
            gap_ms = 0 if idx == len(script_data["scenes"]) - 1 else 140
            if gap_ms > 0:
                dialogue_track += AudioSegment.silent(duration=gap_ms, frame_rate=SR)
                current_ms += gap_ms

        sc_end_ms = current_ms
        if item.get("visual_prop"):
            visual_cues.append({
                "type": "PIP_STICKER",
                "prop": item["visual_prop"],
                "speaker": speaker,
                "start_s": round((vo_start_ms + 250) / 1000.0, 3),
                "end_s": round(max(vo_start_ms + 900, sc_end_ms - 120) / 1000.0, 3),
            })
        scenes.append({
            "id": item["id"],
            "role": role,
            "speaker": speaker,
            "tag": tag,
            "visual_prop": item.get("visual_prop", ""),
            "iq_delta": item.get("iq_delta", 0),
            "words": timed_words,
            "vo_start": round(vo_start_ms / 1000.0, 3),
            "scene_start": round(sc_start_ms / 1000.0, 3),
            "scene_end": round(sc_end_ms / 1000.0, 3),
            "scene_dur": round((sc_end_ms - sc_start_ms) / 1000.0, 3),
        })

    dialogue_track.export(DIALOGUE_WAV, format="wav")
    total_ms = len(dialogue_track)
    total_dur = round(total_ms / 1000.0, 3)

    y_bgm, sr_bgm = librosa.load(BGM_WAV, duration=60.0)
    onset_env = librosa.onset.onset_strength(y=y_bgm, sr=sr_bgm)
    t_drop_ms = int(librosa.frames_to_time(np.argmax(onset_env), sr=sr_bgm) * 1000)
    bgm_offset_ms = max(0, t_drop_ms - punchline_ms)

    raw_bgm = AudioSegment.from_file(BGM_WAV)
    while len(raw_bgm) < bgm_offset_ms + total_ms:
        raw_bgm += raw_bgm
    bgm_slice = raw_bgm[bgm_offset_ms : bgm_offset_ms + total_ms]

    intro_ms = min(1500, punchline_ms)
    part_intro = bgm_slice[:intro_ms] - 4
    part_mid = bgm_slice[intro_ms:punchline_ms] - 20
    part_outro = bgm_slice[punchline_ms:] - 3
    ducked_bgm = part_intro.append(part_mid, crossfade=100).append(part_outro, crossfade=120)[:total_ms]

    # Hard-mute BGM (-60 dB) during DEADPAN_STARE and DRY_ROAST landing beats
    for ms0, ms1 in bgm_mute_windows:
        ms1 = min(ms1, len(ducked_bgm))
        if ms1 > ms0:
            ducked_bgm = ducked_bgm[:ms0] + AudioSegment.silent(duration=(ms1 - ms0), frame_rate=SR) + ducked_bgm[ms1:]

    final_mix = ducked_bgm.overlay(dialogue_track)
    for pos_ms, sfx_clip in sfx_events:
        final_mix = final_mix.overlay(sfx_clip, position=pos_ms)
    final_mix.export(RAW_MIX_WAV, format="wav")

    subprocess.run(
        ["ffmpeg", "-y", "-i", RAW_MIX_WAV, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100", "-ac", "2", MASTER_WAV],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    y_dlg, sr_dlg = librosa.load(DIALOGUE_WAV, sr=SR)
    rms = librosa.feature.rms(y=y_dlg, hop_length=max(1, int(sr_dlg / FPS)))[0]
    rms_norm = rms / (rms.max() + 1e-6)
    lip_sync_rms = [round(float(v), 3) for v in rms_norm]

    with open(TIMING_PATH, "w", encoding="utf-8") as f:
        json.dump({
            "total_duration": total_dur,
            "fps": FPS,
            "punchline_s": round(punchline_ms / 1000.0, 3),
            "reveal_t": scenes[script_data["climax_silence_drop_scene"] - 1]["scene_start"],
            "visual_cues": visual_cues,
            "master_wav": MASTER_WAV,
            "scenes": scenes,
            "lip_sync_rms": lip_sync_rms,
        }, f, ensure_ascii=False, indent=2)

    print(f"Generated Sarcasm+Meme {MASTER_WAV} ({total_dur:.2f}s, cues={len(visual_cues)})")


if __name__ == "__main__":
    main()
