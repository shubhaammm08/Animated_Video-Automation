"""Generate deep devotional Hindi VO (hi-IN-MadhurNeural), word-synced Hindi subtitles, and CC0 Indian audio mix."""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path
from typing import List

import edge_tts

ROOT = Path(__file__).resolve().parent
SKILL_ASSETS = Path(r"c:\Users\admin\Desktop\Video\puppet-skill\assets")
AUDIO_DIR = ROOT / "assets" / "audio"
VO_DIR = AUDIO_DIR / "vo"
TIMING_JSON = AUDIO_DIR / "timing.json"

VOICE = "hi-IN-MadhurNeural"
SAMPLE_RATE = 44100

SCENES = [
    {
        "id": 1,
        "name": "rahasyamayi_van",
        "text": "प्राचीन काल की बात है... एक घने वन में कुछ महान ऋषि तपस्या किया करते थे। लेकिन धीरे-धीरे उन्हें अपने ज्ञान और शक्तियों पर अहंकार हो गया।",
        "pad_after": 0.6,
    },
    {
        "id": 2,
        "name": "anjaan_sadhu",
        "text": "एक दिन... उनके आश्रम में एक विचित्र साधु आया। उसके हाथ में भिक्षा पात्र था और चेहरे पर एक अद्भुत शांति। किसी ने नहीं पहचाना कि वह कौन था।",
        "pad_after": 0.6,
    },
    {
        "id": 3,
        "name": "rishiyon_ka_ahankar",
        "text": "ऋषियों ने उस साधु को साधारण समझकर उसका अपमान किया। लेकिन वह मौन रहा... क्योंकि वह उनके ज्ञान की नहीं, उनके अहंकार की परीक्षा लेने आया था।",
        "pad_after": 0.6,
    },
    {
        "id": 4,
        "name": "divya_roop",
        "text": "तभी उस साधु ने अपना असली स्वरूप प्रकट किया... जटाओं में चंद्रमा, मस्तक पर तीसरा नेत्र और हाथ में त्रिशूल... वह कोई साधारण साधु नहीं... स्वयं भगवान शिव थे! उनका यह दुर्लभ स्वरूप भिक्षाटन कहलाता है।",
        "pad_after": 0.7,
    },
    {
        "id": 5,
        "name": "mahadev_sandesh",
        "text": "महादेव ने संसार को एक गहरा संदेश दिया... सच्चा ज्ञान कभी अहंकार नहीं सिखाता। जो अपने अहंकार को नहीं जीत सकता, वह संसार को कभी नहीं जीत सकता। हर हर महादेव!",
        "pad_after": 1.8,  # Hold final frame for Om Namah Shivaya / Har Har Mahadev
    },
]


def get_dur(path: Path) -> float:
    res = subprocess.run(["ffmpeg", "-i", str(path)], capture_output=True, text=True, check=False)
    for line in res.stderr.splitlines():
        if "Duration:" in line:
            part = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = part.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 8.0


async def build_vo() -> List[dict]:
    VO_DIR.mkdir(parents=True, exist_ok=True)
    timeline = []
    cursor = 0.8

    for sc in SCENES:
        mp3 = VO_DIR / f"s{sc['id']:02d}.mp3"
        wav = VO_DIR / f"s{sc['id']:02d}.wav"
        comm = edge_tts.Communicate(sc["text"], VOICE, rate="+12%", pitch="-4Hz")
        word_events = []
        with open(mp3, "wb") as f:
            async for chunk in comm.stream():
                if chunk["type"] == "audio":
                    f.write(chunk["data"])
                elif chunk["type"] == "WordBoundary":
                    word_events.append({"start": chunk["offset"] / 1e7, "dur": chunk["duration"] / 1e7})

        subprocess.run(["ffmpeg", "-y", "-i", str(mp3), "-ar", str(SAMPLE_RATE), "-ac", "1", str(wav)], capture_output=True, check=True)
        vd = get_dur(wav)
        s_start = 0.0 if sc["id"] == 1 else cursor - 0.35
        v_start = cursor
        s_dur = (v_start - s_start) + vd + sc["pad_after"]
        s_end = s_start + s_dur

        # Group Hindi words into 4-5 word subtitle cards synced to VO
        words = sc["text"].split()
        t0 = word_events[0]["start"] if word_events else 0.05
        t1 = max(vd, word_events[-1]["start"] + word_events[-1]["dur"]) if word_events else vd - 0.05
        subs = []
        chunk_sz = 5
        for i in range(0, len(words), chunk_sz):
            ch = words[i : i + chunk_sz]
            cs = v_start + t0 + (i / max(1, len(words))) * (t1 - t0)
            ce = v_start + t0 + (min(len(words), i + chunk_sz) / max(1, len(words))) * (t1 - t0) + 0.12
            subs.append({"start": round(cs, 3), "end": round(ce, 3), "text": " ".join(ch)})

        timeline.append(
            {
                "id": sc["id"],
                "name": sc["name"],
                "text": sc["text"],
                "vo_wav": str(wav),
                "vo_start": round(v_start, 3),
                "vo_dur": round(vd, 3),
                "scene_start": round(s_start, 3),
                "scene_end": round(s_end, 3),
                "scene_dur": round(s_dur, 3),
                "subs": subs,
            }
        )
        cursor = s_end + 0.35
    return timeline


def mix_audio(timeline: List[dict]) -> Path:
    total = timeline[-1]["scene_end"]
    master_wav = AUDIO_DIR / "master_mix.wav"
    sc_map = {sc["id"]: sc for sc in timeline}

    inputs = [
        "-stream_loop", "-1", "-i", str(SKILL_ASSETS / "indian" / "drone_tanpura_a.ogg"),
        "-i", str(SKILL_ASSETS / "indian" / "conch_dark.ogg"),
        "-i", str(SKILL_ASSETS / "indian" / "bell_temple.ogg"),
        "-i", str(SKILL_ASSETS / "indian" / "dhol_beat.ogg"),
        "-i", str(SKILL_ASSETS / "indian" / "conch_call.ogg"),
        "-i", str(SKILL_ASSETS / "indian" / "bell_shiva.ogg"),
    ]
    for sc in timeline:
        inputs.extend(["-i", sc["vo_wav"]])

    # 0=tanpura, 1=conch_dark, 2=bell_temple, 3=dhol(damaru), 4=conch_call, 5=bell_shiva, 6..10=VOs
    s4_ms = int((sc_map[4]["scene_start"] + 0.25) * 1000)
    s5_ms = int((sc_map[5]["scene_start"] + 0.25) * 1000)
    fc = [
        f"[0:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,volume=0.16,afade=t=in:d=1.2,afade=t=out:st={max(0,total-2.2):.3f}:d=2.2[bed]",
        f"[1:a]adelay=250|250,volume=0.34[s1]",
        f"[2:a]adelay={int((sc_map[2]['scene_start']+0.3)*1000)}|{int((sc_map[2]['scene_start']+0.3)*1000)},volume=0.36[s2]",
        f"[3:a]adelay={s4_ms}|{s4_ms},volume=0.32[s3]",
        f"[4:a]adelay={s4_ms+400}|{s4_ms+400},volume=0.40[s4]",
        f"[5:a]adelay={s5_ms}|{s5_ms},volume=0.42[s5]",
    ]
    vo_labels = []
    for idx, sc in enumerate(timeline):
        in_idx = 6 + idx
        ms = int(sc["vo_start"] * 1000)
        lbl = f"v{idx}"
        fc.append(f"[{in_idx}:a]adelay={ms}|{ms},volume=1.20[{lbl}]")
        vo_labels.append(f"[{lbl}]")

    all_mix = "[bed][s1][s2][s3][s4][s5]" + "".join(vo_labels)
    n_in = 6 + len(timeline)
    fc.append(f"{all_mix}amix=inputs={n_in}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=7[out]")

    subprocess.run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[out]", "-ar", str(SAMPLE_RATE), "-ac", "1", str(master_wav)], capture_output=True, check=True)
    return master_wav


def main() -> None:
    timeline = asyncio.run(build_vo())
    total = round(timeline[-1]["scene_end"], 3)
    master = mix_audio(timeline)
    TIMING_JSON.write_text(json.dumps({"total_duration": total, "master_wav": str(master), "scenes": timeline}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Generated Hindi Bhikshatana audio: total={total}s")
    for sc in timeline:
        print(f"  S{sc['id']} ({sc['name']}): {sc['scene_start']:.2f}s - {sc['scene_end']:.2f}s (VO {sc['vo_dur']:.2f}s)")


if __name__ == "__main__":
    main()
