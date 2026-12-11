"""Generate 30s interactive dual-voice Hindi dialogue (SwaraNeural + MadhurNeural) + CC0 Indian audio."""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path
from typing import List

import edge_tts

ROOT = Path(__file__).resolve().parent
SKILL_ASSETS = Path(r"c:\Users\admin\Desktop\Video\skills\puppet-skill\assets")
AUDIO_DIR = ROOT / "assets" / "audio"
VO_DIR = AUDIO_DIR / "vo"
TIMING_JSON = AUDIO_DIR / "timing.json"
SAMPLE_RATE = 44100

LINES = [
    {
        "id": 1,
        "speaker": "NARRATOR",
        "voice": "hi-IN-MadhurNeural",
        "rate": "+12%",
        "pitch": "-2Hz",
        "text": "जब महिषासुर के अहंकार ने स्वर्ग को हिला दिया, तब प्रकट हुईं माँ दुर्गा!",
        "pad_after": 0.45,
    },
    {
        "id": 2,
        "speaker": "MAHISHASURA",
        "voice": "hi-IN-MadhurNeural",
        "rate": "+8%",
        "pitch": "-12Hz",
        "text": "हे देवी! मेरे बल के आगे कोई नहीं टिक सकता!",
        "pad_after": 0.45,
    },
    {
        "id": 3,
        "speaker": "MAA DURGA",
        "voice": "hi-IN-SwaraNeural",
        "rate": "+6%",
        "pitch": "+0Hz",
        "text": "अहंकार का अंत निश्चित है, महिषासुर। अब धर्म की रक्षा होगी!",
        "pad_after": 0.50,
    },
    {
        "id": 4,
        "speaker": "NARRATOR",
        "voice": "hi-IN-MadhurNeural",
        "rate": "+10%",
        "pitch": "-2Hz",
        "text": "माँ के त्रिशूल से अधर्म का नाश हुआ। जय माता दी!",
        "pad_after": 1.60,
    },
]


def get_dur(path: Path) -> float:
    res = subprocess.run(["ffmpeg", "-i", str(path)], capture_output=True, text=True, check=False)
    for line in res.stderr.splitlines():
        if "Duration:" in line:
            part = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = part.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 5.0


async def build_vo() -> List[dict]:
    VO_DIR.mkdir(parents=True, exist_ok=True)
    timeline = []
    cursor = 0.55
    for ln in LINES:
        mp3 = VO_DIR / f"l{ln['id']:02d}.mp3"
        wav = VO_DIR / f"l{ln['id']:02d}.wav"
        await edge_tts.Communicate(ln["text"], ln["voice"], rate=ln["rate"], pitch=ln["pitch"]).save(str(mp3))
        subprocess.run(["ffmpeg", "-y", "-i", str(mp3), "-ar", str(SAMPLE_RATE), "-ac", "1", str(wav)], capture_output=True, check=True)
        vd = get_dur(wav)
        s_start = 0.0 if ln["id"] == 1 else cursor - 0.25
        v_start = cursor
        s_end = v_start + vd + ln["pad_after"]
        timeline.append(
            {
                "id": ln["id"],
                "speaker": ln["speaker"],
                "text": ln["text"],
                "vo_wav": str(wav),
                "vo_start": round(v_start, 3),
                "vo_dur": round(vd, 3),
                "scene_start": round(s_start, 3),
                "scene_end": round(s_end, 3),
                "scene_dur": round(s_end - s_start, 3),
            }
        )
        cursor = s_end + 0.25
    return timeline


def mix_audio(timeline: List[dict]) -> Path:
    total = timeline[-1]["scene_end"]
    master_wav = AUDIO_DIR / "master_mix.wav"
    sc_map = {sc["id"]: sc for sc in timeline}

    inputs = [
        "-stream_loop", "-1", "-i", str(SKILL_ASSETS / "indian" / "drone_tanpura_a.ogg"),
        "-i", str(SKILL_ASSETS / "indian" / "conch_dark.ogg"),
        "-i", str(SKILL_ASSETS / "indian" / "dhol_beat.ogg"),
        "-i", str(SKILL_ASSETS / "indian" / "bell_temple.ogg"),
        "-i", str(SKILL_ASSETS / "indian" / "conch_call.ogg"),
    ]
    for sc in timeline:
        inputs.extend(["-i", sc["vo_wav"]])

    s3_ms = int((sc_map[3]["scene_start"] + 0.15) * 1000)
    s4_ms = int((sc_map[4]["scene_start"] + 0.20) * 1000)
    fc = [
        f"[0:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,volume=0.16,afade=t=in:d=0.8,afade=t=out:st={max(0,total-1.5):.3f}:d=1.5[bed]",
        "[1:a]adelay=150|150,volume=0.34[s1]",
        f"[2:a]adelay={int((sc_map[2]['scene_start']+0.1)*1000)}|{int((sc_map[2]['scene_start']+0.1)*1000)},volume=0.30[s2]",
        f"[3:a]adelay={s3_ms}|{s3_ms},volume=0.40[s3]",
        f"[4:a]adelay={s4_ms}|{s4_ms},volume=0.42[s4]",
    ]
    vo_labels = []
    for idx, sc in enumerate(timeline):
        ms = int(sc["vo_start"] * 1000)
        lbl = f"v{idx}"
        fc.append(f"[{5 + idx}:a]adelay={ms}|{ms},volume=1.22[{lbl}]")
        vo_labels.append(f"[{lbl}]")

    all_mix = "[bed][s1][s2][s3][s4]" + "".join(vo_labels)
    fc.append(f"{all_mix}amix=inputs={5 + len(timeline)}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=7[out]")
    subprocess.run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[out]", "-ar", str(SAMPLE_RATE), "-ac", "1", str(master_wav)], capture_output=True, check=True)
    return master_wav


def main() -> None:
    timeline = asyncio.run(build_vo())
    total = round(timeline[-1]["scene_end"], 3)
    master = mix_audio(timeline)
    TIMING_JSON.write_text(json.dumps({"total_duration": total, "master_wav": str(master), "scenes": timeline}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Generated 30s Durga dialogue audio: total={total}s")
    for sc in timeline:
        print(f"  L{sc['id']} [{sc['speaker']}]: {sc['scene_start']:.2f}s - {sc['scene_end']:.2f}s")


if __name__ == "__main__":
    main()
