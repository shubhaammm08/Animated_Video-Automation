"""Free TEST voice with edge-tts, plus word timings, one part per script line.

Use only for tests and drafts. The recommended voice is the user's own recording; ElevenLabs only after they say yes to spending credits.

    python -I -X utf8 voice_edge.py script.txt --out voice/ [--voice en-US-ChristopherNeural] [--rate -12%] [--pitch -2Hz]

script.txt: one spoken line per text line. Blank lines and lines starting with # are skipped.
Inside a line, {pause 0.7} adds 0.7 s of silence at that point (the token is not spoken and not captioned).

Names the voice says wrongly: --say "Jhelum=Jay-lum" (repeatable) or --say-file say.json ({"Jhelum": "Jay-lum"}).
The respelling goes to the TTS only. parts/NN.txt, words.json and so the captions keep the script's spelling;
parts/NN.say.txt holds what the voice was actually given.

Writes into --out:
    parts/NN.txt, parts/NN.wav   the exact text and audio of each part (line)
    voice.wav, voice.mp3         all parts joined with --gap seconds between lines
    words.json                   {"lines": [...], "words": [{"w","start","end","line"}]} on the voice.wav clock

Edge word offsets are in 100-ns units and relative to each synthesized piece. Each piece is decoded to WAV first,
and the next piece is offset by the measured WAV length (not the MP3 length, which carries padding).
"""
import argparse
import asyncio
import json
import os
import re
import subprocess
import sys
import tempfile
import wave

import edge_tts

SR = 48000
PAUSE_RE = re.compile(r"\{pause\s+([0-9.]+)\}", re.I)


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0:
        sys.exit("command failed: " + " ".join(cmd) + "\n" + p.stderr[-2000:])
    return p


async def synth(text, voice, rate, pitch, mp3_path):
    """Synthesize one piece; return word boundaries in seconds relative to the piece."""
    words = []
    com = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
    with open(mp3_path, "wb") as f:
        async for chunk in com.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                s = chunk["offset"] / 1e7
                words.append({"w": chunk["text"], "start": round(s, 3), "end": round(s + chunk["duration"] / 1e7, 3)})
    return words


def respell(piece, say):
    """Script piece -> (TTS text, [(script word, letters the voice will say)]) with the respellings applied."""
    toks, tts = [], []
    for tok in piece.split():
        m = re.match(r"^(\W*)(.*?)(\W*)$", tok)
        lead, core, trail = m.groups()
        spoken = say.get(core.lower(), core)
        tts.append(lead + spoken + trail)
        letters = re.sub(r"[\W_]+", "", spoken.lower())
        if letters:
            toks.append((core, letters))
    return " ".join(tts), toks


def map_back(bounds, toks):
    """Give each script word the time of the voice's boundaries that spell it (a respelling may split into several)."""
    out, k = [], 0
    for core, letters in toks:
        if k >= len(bounds):
            return None
        got, s0 = "", bounds[k]["start"]
        while k < len(bounds) and len(got) < len(letters):
            got += re.sub(r"[\W_]+", "", bounds[k]["w"].lower())
            e0 = bounds[k]["end"]
            k += 1
        if got != letters:
            return None
        out.append({"w": core, "start": s0, "end": e0})
    return out if k == len(bounds) else None


def decode(mp3, wav):
    run(["ffmpeg", "-y", "-v", "error", "-i", mp3, "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le", wav])
    with wave.open(wav, "rb") as w:
        return w.readframes(w.getnframes()), w.getnframes() / SR


def silence(sec):
    return b"\x00\x00" * int(round(sec * SR))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script")
    ap.add_argument("--out", required=True)
    ap.add_argument("--voice", default="en-US-ChristopherNeural")
    ap.add_argument("--rate", default="-12%")
    ap.add_argument("--pitch", default="-2Hz")
    ap.add_argument("--gap", type=float, default=0.55, help="silence between lines, seconds")
    ap.add_argument("--margin-in", type=float, default=0.06, help="audio kept before the first word of a piece")
    ap.add_argument("--margin-out", type=float, default=0.18, help="audio kept after the last word of a piece")
    ap.add_argument("--lead", type=float, default=0.30, help="silence before the first word, seconds")
    ap.add_argument("--tail", type=float, default=1.20, help="silence after the last line, seconds")
    ap.add_argument("--say", action="append", default=[], help='respelling for the voice only, e.g. "Jhelum=Jay-lum"')
    ap.add_argument("--say-file", help='JSON {"Jhelum": "Jay-lum"} of respellings for the voice only')
    a = ap.parse_args()
    say = {}
    if a.say_file:
        with open(a.say_file, encoding="utf-8") as f:
            say.update({k.lower(): v for k, v in json.load(f).items()})
    for pair in a.say:
        k, v = pair.split("=", 1)
        say[k.strip().lower()] = v.strip()

    with open(a.script, encoding="utf-8") as f:
        lines = [l.strip() for l in f if l.strip() and not l.strip().startswith("#")]
    if not lines:
        sys.exit("script is empty")

    os.makedirs(os.path.join(a.out, "parts"), exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="pstage_tts_")
    pcm = [silence(a.lead)]
    clock = a.lead
    out_lines, flat = [], []

    for i, line in enumerate(lines, 1):
        pieces = PAUSE_RE.split(line)  # text, pause, text, pause, ...
        part_pcm, part_words, part_clock, said = [], [], 0.0, []
        for k, piece in enumerate(pieces):
            if k % 2 == 1:
                part_pcm.append(silence(float(piece)))
                part_clock += float(piece)
                continue
            piece = piece.strip()
            if not piece:
                continue
            mp3 = os.path.join(tmp, f"{i:02d}_{k}.mp3")
            wav = os.path.join(tmp, f"{i:02d}_{k}.wav")
            tts_text, toks = respell(piece, say)
            said.append(tts_text)
            words = asyncio.run(synth(tts_text, a.voice, a.rate, a.pitch, mp3))
            if not words:
                sys.exit(f"edge-tts returned no word timings for line {i}; check the edge-tts version (needs boundary=WordBoundary)")
            mapped = map_back(words, toks)
            if mapped:
                words = mapped  # script spelling, the voice's timing
            elif say:
                print(f"  warning: line {i}: could not map the voice's words back to the script; words.json keeps the voice's spelling")
            frames, dur = decode(mp3, wav)
            # Edge pads each piece with ~0.1 s before and ~1 s after the speech: cut to the words plus a margin,
            # so --gap and {pause} are the real pauses.
            t0 = max(0.0, words[0]["start"] - a.margin_in)
            t1 = min(dur, words[-1]["end"] + a.margin_out)
            frames = frames[int(round(t0 * SR)) * 2:int(round(t1 * SR)) * 2]
            dur = len(frames) / 2 / SR
            for w in words:
                part_words.append({"w": w["w"], "start": round(part_clock + w["start"] - t0, 3), "end": round(part_clock + w["end"] - t0, 3)})
            part_pcm.append(frames)
            part_clock += dur

        text = PAUSE_RE.sub(" ", line)
        text = re.sub(r"\s+", " ", text).strip()
        part_wav = os.path.join(a.out, "parts", f"{i:02d}.wav")
        with wave.open(part_wav, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(b"".join(part_pcm))
        with open(os.path.join(a.out, "parts", f"{i:02d}.txt"), "w", encoding="utf-8") as f:
            f.write(text + "\n")
        said_text = " ".join(said)
        if said_text != text:  # what the voice was given, when a respelling changed it
            with open(os.path.join(a.out, "parts", f"{i:02d}.say.txt"), "w", encoding="utf-8") as f:
                f.write(said_text + "\n")

        lw =[{"w": w["w"], "start": round(clock + w["start"], 3), "end": round(clock + w["end"], 3), "line": i} for w in part_words]
        out_lines.append({"i": i, "text": text, "start": lw[0]["start"], "end": lw[-1]["end"], "part": f"parts/{i:02d}.wav", "words": lw})
        flat.extend(lw)
        pcm.extend(part_pcm)
        clock += part_clock
        if i < len(lines):
            pcm.append(silence(a.gap)); clock += a.gap
        print(f"line {i:02d}  {lw[0]['start']:6.2f}-{lw[-1]['end']:6.2f}  {text}")

    pcm.append(silence(a.tail)); clock += a.tail
    vw = os.path.join(a.out, "voice.wav")
    with wave.open(vw, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(b"".join(pcm))
    run(["ffmpeg", "-y", "-v", "error", "-i", vw, "-c:a", "libmp3lame", "-b:a", "192k", os.path.join(a.out, "voice.mp3")])

    meta = {"source": "edge-tts (free test voice)", "voice": a.voice, "rate": a.rate, "pitch": a.pitch, "say": say,
            "duration": round(clock, 3), "clock": "voice.wav", "lines": out_lines, "words": flat}
    with open(os.path.join(a.out, "words.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    wc = len(flat)
    speech = flat[-1]["end"] - flat[0]["start"]
    print(f"\n{len(lines)} lines, {wc} words, voice.wav {clock:.2f} s, speech {speech:.2f} s, {wc / speech:.2f} words/s")


if __name__ == "__main__":
    main()
