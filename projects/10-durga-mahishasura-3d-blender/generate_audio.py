"""Generate 38s expanded interactive dual-voice Hindi dialogue + CC0 Indian audio + dual HI/EN subs."""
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
        "rate": "+6%",
        "pitch": "-2Hz",
        "text": "जब महिषासुर के अहंकार ने तीनों लोकों को हिला दिया, तब देवताओं की पुकार पर प्रकट हुईं माँ दुर्गा!",
        "en": "When Mahishasura's arrogance shook the three worlds, Maa Durga appeared!",
        "pad_after": 0.9,
    },
    {
        "id": 2,
        "speaker": "MAHISHASURA",
        "voice": "hi-IN-MadhurNeural",
        "rate": "+4%",
        "pitch": "-12Hz",
        "text": "हे देवी! मेरे बल और वरदान के आगे कोई नहीं टिक सकता!",
        "en": "O Goddess! None can stand before my strength and boon!",
        "pad_after": 0.85,
    },
    {
        "id": 3,
        "speaker": "MAA DURGA",
        "voice": "hi-IN-SwaraNeural",
        "rate": "+2%",
        "pitch": "+0Hz",
        "text": "अहंकार का अंत निश्चित है, महिषासुर। अब धर्म की रक्षा होगी!",
        "en": "The end of arrogance is certain, Mahishasura. Dharma shall prevail!",
        "pad_after": 0.9,
    },
    {
        "id": 4,
        "speaker": "NARRATOR",
        "voice": "hi-IN-MadhurNeural",
        "rate": "+6%",
        "pitch": "-2Hz",
        "text": "भीषण संग्राम के बाद, माँ दुर्गा के दिव्य त्रिशूल से अधर्म का नाश हुआ!",
        "en": "After a fierce battle, Maa Durga's divine Trishul destroyed adharma!",
        "pad_after": 1.0,
    },
    {
        "id": 5,
        "speaker": "MAA DURGA",
        "voice": "hi-IN-SwaraNeural",
        "rate": "+0%",
        "pitch": "+0Hz",
        "text": "जहाँ धर्म है, वहीं विजय है। जय माता दी!",
        "en": "Where there is Dharma, there is victory. Jai Mata Di!",
        "pad_after": 2.2,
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
    cursor = 0.7
    for ln in LINES:
        mp3 = VO_DIR / f"l{ln['id']:02d}.mp3"
        wav = VO_DIR / f"l{ln['id']:02d}.wav"
        await edge_tts.Communicate(ln["text"], ln["voice"], rate=ln["rate"], pitch=ln["pitch"]).save(str(mp3))
        subprocess.run(["ffmpeg", "-y", "-i", str(mp3), "-ar", str(SAMPLE_RATE), "-ac", "1", str(wav)], capture_output=True, check=True)
        vd = get_dur(wav)
        s_start = 0.0 if ln["id"] == 1 else cursor - 0.3
        v_start = cursor
        s_end = v_start + vd + ln["pad_after"]
        timeline.append(
            {
                "id": ln["id"],
                "speaker": ln["speaker"],
                "text": ln["text"],
                "en": ln["en"],
                "vo_wav": str(wav),
                "vo_start": round(v_start, 3),
                "vo_dur": round(vd, 3),
                "scene_start": round(s_start, 3),
                "scene_end": round(s_end, 3),
                "scene_dur": round(s_end - s_start, 3),
            }
        )
        cursor = s_end + 0.3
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
        "-i", str(SKILL_ASSETS / "sfx" / "boom_deep.ogg"),
        "-i", str(SKILL_ASSETS / "indian" / "conch_call.ogg"),
    ]
    for sc in timeline:
        inputs.extend(["-i", sc["vo_wav"]])

    fc = [
        f"[0:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,volume=0.16,afade=t=in:d=1.0,afade=t=out:st={max(0,total-2.0):.3f}:d=2.0[bed]",
        "[1:a]adelay=200|200,volume=0.35[s1]",
        f"[2:a]adelay={int((sc_map[2]['scene_start']+0.1)*1000)}|{int((sc_map[2]['scene_start']+0.1)*1000)},volume=0.30[s2]",
        f"[3:a]adelay={int((sc_map[3]['scene_start']+0.15)*1000)}|{int((sc_map[3]['scene_start']+0.15)*1000)},volume=0.38[s3]",
        f"[4:a]adelay={int((sc_map[4]['scene_start']+0.3)*1000)}|{int((sc_map[4]['scene_start']+0.3)*1000)},volume=0.45[s4]",
        f"[5:a]adelay={int((sc_map[5]['scene_start']+0.2)*1000)}|{int((sc_map[5]['scene_start']+0.2)*1000)},volume=0.42[s5]",
    ]
    vo_labels = []
    for idx, sc in enumerate(timeline):
        ms = int(sc["vo_start"] * 1000)
        lbl = f"v{idx}"
        fc.append(f"[{6 + idx}:a]adelay={ms}|{ms},volume=1.24[{lbl}]")
        vo_labels.append(f"[{lbl}]")

    all_mix = "[bed][s1][s2][s3][s4][s5]" + "".join(vo_labels)
    fc.append(f"{all_mix}amix=inputs={6 + len(timeline)}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=7[out]")
    subprocess.run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[out]", "-ar", str(SAMPLE_RATE), "-ac", "1", str(master_wav)], capture_output=True, check=True)
    return master_wav


def main() -> None:
    timeline = asyncio.run(build_vo())
    total = round(timeline[-1]["scene_end"], 3)
    master = mix_audio(timeline)
    TIMING_JSON.write_text(json.dumps({"total_duration": total, "master_wav": str(master), "scenes": timeline}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Generated 38s 3D Durga audio: total={total}s")
    for sc in timeline:
        print(f"  L{sc['id']} [{sc['speaker']}]: {sc['scene_start']:.2f}s - {sc['scene_end']:.2f}s")


if __name__ == "__main__":
    main()
