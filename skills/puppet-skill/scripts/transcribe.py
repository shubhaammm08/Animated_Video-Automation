r"""Word timings from a voice recording with faster-whisper (Windows-safe).

    python -I -X utf8 transcribe.py voice.mp3 --lang ur --script script.txt --out words.json
    python -I -X utf8 transcribe.py voice.mp3 --lang en --out words.json

--lang      en | ur | hi  (the language SPOKEN in the file)
--model     default: small.en for English; large-v3-turbo for Urdu/Hindi (medium or large-v3 also work).
--script    the exact script. Its opening is passed to whisper as a hint for spelling. The caption TEXT always
            comes from the script later (make_cards.py), so rough whisper spelling only matters for timing.

Models are cached in %USERPROFILE%\.cache\huggingface\hub. A model that is NOT cached and is over ~500 MB is
refused unless --allow-download is given: the skill must ask the user first.

Notes from use on this kind of material:
- Audio is decoded with ffmpeg into memory, not with PyAV (some PyAV releases break faster-whisper's loader).
- Speech is cut at silences into pieces of up to 18 s (VAD), with condition_on_previous_text off,
  so long Urdu takes do not loop or drop whole stretches.
- Urdu output may come back in Urdu script, Roman letters or a mix. That is fine: only the times are used.
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np

SIZES_MB = {"tiny": 75, "base": 145, "small": 484, "medium": 1530, "large-v3": 3090, "large-v3-turbo": 1620,
            "turbo": 1620, "large-v2": 3090, "small.en": 484, "base.en": 145, "medium.en": 1530}
REPOS = {"large-v3-turbo": "mobiuslabsgmbh/faster-whisper-large-v3-turbo", "turbo": "mobiuslabsgmbh/faster-whisper-large-v3-turbo"}


def repo_of(model):
    return REPOS.get(model, f"Systran/faster-whisper-{model}")


def is_cached(model):
    hub = os.path.join(os.path.expanduser("~"), ".cache", "huggingface", "hub")
    d = os.path.join(hub, "models--" + repo_of(model).replace("/", "--"), "snapshots")
    return os.path.isdir(d) and any(os.scandir(d))


def load_audio(path, sr=16000):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                       capture_output=True)
    if p.returncode != 0:
        sys.exit("ffmpeg could not read " + path + "\n" + p.stderr.decode("utf-8", "replace")[-1500:])
    return np.frombuffer(p.stdout, dtype=np.float32).copy()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio")
    ap.add_argument("--lang", default="en", choices=["en", "ur", "hi"])
    ap.add_argument("--model")
    ap.add_argument("--script")
    ap.add_argument("--out", required=True)
    ap.add_argument("--allow-download", action="store_true")
    a = ap.parse_args()

    model = a.model or ("small.en" if a.lang == "en" else "large-v3-turbo")
    if a.lang != "en" and model.endswith(".en"):
        sys.exit(f"{model} is English-only; use large-v3-turbo, large-v3 or medium for {a.lang}")
    if not is_cached(model) and SIZES_MB.get(model, 1000) > 500 and not a.allow_download:
        sys.exit(f"MODEL NOT CACHED: {model} (~{SIZES_MB.get(model, '?')} MB download). Ask the user, then re-run with --allow-download.")

    from faster_whisper import WhisperModel
    audio = load_audio(a.audio)
    dur = len(audio) / 16000

    prompt = None
    if a.script:
        with open(a.script, encoding="utf-8") as f:
            txt = " ".join(l.strip() for l in f if l.strip() and not l.strip().startswith("#"))
        import re
        prompt = re.sub(r"\{pause\s+[0-9.]+\}", " ", txt)[:220]

    m = WhisperModel(repo_of(model) if model in REPOS else model, device="cpu", compute_type="int8")
    segs, info = m.transcribe(audio, language=a.lang, beam_size=5 if a.lang != "en" else 1, temperature=0.0,
                              word_timestamps=True, condition_on_previous_text=False, initial_prompt=prompt,
                              vad_filter=True, vad_parameters={"min_silence_duration_ms": 250, "max_speech_duration_s": 18})
    words, lines = [], []
    for s in segs:
        ws = [{"w": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)} for w in (s.words or []) if w.word.strip()]
        words.extend(ws)
        lines.append({"start": round(s.start, 3), "end": round(s.end, 3), "text": s.text.strip()})
        print(f"{s.start:7.2f}-{s.end:7.2f}  {s.text.strip()}")
    out = {"source": f"faster-whisper {model}", "lang": a.lang, "duration": round(dur, 3), "clock": os.path.basename(a.audio),
           "lines": lines, "words": words}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"\n{len(words)} words, {dur:.2f} s -> {a.out}")


if __name__ == "__main__":
    main()
