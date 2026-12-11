"""Generate Telugu te-IN-MohanNeural VO and mix CC0 Indian instruments (tanpura, bells, conch, dhol)."""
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

VOICE = "te-IN-MohanNeural"
SAMPLE_RATE = 44100

SCENES = [
    {
        "id": 1,
        "name": "arrogant_sages",
        "te": "పురాతన దారుకావనంలో, కొందరు మహర్షులు తమ జ్ఞానం, తపోశక్తి పట్ల అమితమైన అహంకారంతో ఉండేవారు.",
        "en_subs": [
            (0.0, 0.48, "Once, in the ancient Darukavana forest,"),
            (0.48, 1.0, "powerful sages grew arrogant about their wisdom and powers."),
        ],
        "pad_after": 1.4,
    },
    {
        "id": 2,
        "name": "mysterious_ascetic",
        "te": "ఒక రోజు, చేతిలో భిక్షాపాత్ర, సాధారణ వస్త్రాలతో ఒక అపరిచిత యోగి నిశ్శబ్దంగా ఆశ్రమంలోకి అడుగుపెట్టాడు.",
        "en_subs": [
            (0.0, 0.50, "One day, a mysterious ascetic entered their hermitage,"),
            (0.50, 1.0, "carrying a begging bowl, walking in silence."),
        ],
        "pad_after": 1.3,
    },
    {
        "id": 3,
        "name": "pride_disturbed",
        "te": "ఆయన్ని ఎవరూ గుర్తుపట్టలేదు. కానీ ఆయన తేజస్సు వారి అహంకారాన్ని కదిలించింది, వారి నమ్మకాలను ప్రశ్నించింది.",
        "en_subs": [
            (0.0, 0.42, "Nobody recognized him."),
            (0.42, 1.0, "Yet his presence disturbed their pride and challenged their beliefs."),
        ],
        "pad_after": 1.4,
    },
    {
        "id": 4,
        "name": "divine_revelation",
        "te": "అకస్మాత్తుగా, ఆ యోగి తన దివ్య రూపాన్ని ప్రకటించాడు. శిరస్సుపై చంద్రవంక, నుదుటిపై త్రినేత్రం, వెనుక దివ్య త్రిశూలం వెలిగాయి.",
        "en_subs": [
            (0.0, 0.45, "Suddenly, the ascetic revealed his divine form."),
            (0.45, 1.0, "A crescent moon, glowing third eye, and trident emerged."),
        ],
        "pad_after": 1.4,
    },
    {
        "id": 5,
        "name": "bhikshatana_name",
        "te": "ఆయన మరెవరో కాదు... సాక్షాత్తు పరమశివుని అరుదైన రూపం, భిక్షాటన మూర్తి!",
        "en_subs": [
            (0.0, 0.45, "He was none other than Lord Shiva..."),
            (0.45, 1.0, "in his rare form, Bhikshatana."),
        ],
        "pad_after": 1.5,
    },
    {
        "id": 6,
        "name": "the_lesson",
        "te": "నిజమైన జ్ఞానం ఎన్నడూ అహంకారాన్ని కలిగించదు. తన అహంకారాన్ని జయించలేని వాడు, లోకాన్ని ఎన్నటికీ జయించలేడు అని మహాదేవుడు బోధించాడు.",
        "en_subs": [
            (0.0, 0.45, "True knowledge never creates arrogance."),
            (0.45, 1.0, "Who cannot conquer their ego can never conquer the world."),
        ],
        "pad_after": 1.5,
    },
    {
        "id": 7,
        "name": "mahadev_finale",
        "te": "దివ్య సువర్ణ కాంతిలో మహాదేవుడు ప్రకాశించాడు. హర హర మహాదేవ్!",
        "en_subs": [
            (0.0, 0.55, "Lord Shiva stood radiant in divine golden light."),
            (0.55, 1.0, "HAR HAR MAHADEV"),
        ],
        "pad_after": 2.4,
    },
]


def get_dur(path: Path) -> float:
    res = subprocess.run(["ffmpeg", "-i", str(path)], capture_output=True, text=True, check=False)
    for line in res.stderr.splitlines():
        if "Duration:" in line:
            part = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = part.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 6.0


async def build_vo() -> List[dict]:
    VO_DIR.mkdir(parents=True, exist_ok=True)
    timeline = []
    cursor = 0.8  # Mysterious dark forest intro
    for sc in SCENES:
        mp3 = VO_DIR / f"s{sc['id']:02d}.mp3"
        wav = VO_DIR / f"s{sc['id']:02d}.wav"
        # Deep, measured mythological narration (-6% rate, -4Hz pitch)
        await edge_tts.Communicate(sc["te"], VOICE, rate="-6%", pitch="-4Hz").save(str(mp3))
        subprocess.run(["ffmpeg", "-y", "-i", str(mp3), "-ar", str(SAMPLE_RATE), "-ac", "1", str(wav)], capture_output=True, check=True)
        vd = get_dur(wav)
        s_start = 0.0 if sc["id"] == 1 else cursor - 0.35
        v_start = cursor
        s_dur = (v_start - s_start) + vd + sc["pad_after"]
        s_end = s_start + s_dur
        subs = [
            {"start": round(v_start + f0 * vd, 3), "end": round(v_start + f1 * vd + 0.25, 3), "text": txt}
            for f0, f1, txt in sc["en_subs"]
        ]
        timeline.append(
            {
                "id": sc["id"],
                "name": sc["name"],
                "te": sc["te"],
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


def mix_cc0_audio(timeline: List[dict]) -> Path:
    total = timeline[-1]["scene_end"]
    master_wav = AUDIO_DIR / "master_mix.wav"

    # Build FFmpeg filtergraph mixing CC0 tanpura drone + voiceover + CC0 conch/bells/dhol
    inputs = [
        "-stream_loop", "-1", "-i", str(SKILL_ASSETS / "indian" / "drone_tanpura_a.ogg"),
        "-i", str(SKILL_ASSETS / "indian" / "conch_dark.ogg"),
        "-i", str(SKILL_ASSETS / "indian" / "bell_temple.ogg"),
        "-i", str(SKILL_ASSETS / "indian" / "conch_call.ogg"),
        "-i", str(SKILL_ASSETS / "indian" / "bell_shiva.ogg"),
        "-i", str(SKILL_ASSETS / "indian" / "dhol_beat.ogg"),
    ]
    for sc in timeline:
        inputs.extend(["-i", sc["vo_wav"]])

    # Indices: 0=tanpura, 1=conch_dark, 2=bell_temple, 3=conch_call, 4=bell_shiva, 5=dhol, 6..12=VOs
    sc_map = {sc["id"]: sc for sc in timeline}
    fc = [
        f"[0:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,volume=0.18,afade=t=in:d=1.2,afade=t=out:st={max(0,total-2.0):.3f}:d=2.0[bed]",
        f"[1:a]adelay=200|200,volume=0.35[s1]",
        f"[2:a]adelay={int((sc_map[2]['scene_start']+0.3)*1000)}|{int((sc_map[2]['scene_start']+0.3)*1000)},volume=0.35[s2]",
        f"[3:a]adelay={int((sc_map[4]['scene_start']+0.1)*1000)}|{int((sc_map[4]['scene_start']+0.1)*1000)},volume=0.40[s3]",
        f"[4:a]adelay={int((sc_map[5]['scene_start']+0.2)*1000)}|{int((sc_map[5]['scene_start']+0.2)*1000)},volume=0.38[s4]",
        f"[5:a]adelay={int((sc_map[4]['scene_start']+0.4)*1000)}|{int((sc_map[4]['scene_start']+0.4)*1000)},volume=0.28[s5]",
        f"[4:a]adelay={int((sc_map[7]['scene_start']+0.3)*1000)}|{int((sc_map[7]['scene_start']+0.3)*1000)},volume=0.40[s6]",
    ]
    vo_labels = []
    for idx, sc in enumerate(timeline):
        in_idx = 6 + idx
        ms = int(sc["vo_start"] * 1000)
        lbl = f"v{idx}"
        fc.append(f"[{in_idx}:a]adelay={ms}|{ms},volume=1.15[{lbl}]")
        vo_labels.append(f"[{lbl}]")

    all_mix = "[bed][s1][s2][s3][s4][s5][s6]" + "".join(vo_labels)
    n_in = 7 + len(timeline)
    fc.append(f"{all_mix}amix=inputs={n_in}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=7[out]")

    cmd = ["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[out]", "-ar", str(SAMPLE_RATE), "-ac", "1", str(master_wav)]
    subprocess.run(cmd, capture_output=True, check=True)
    return master_wav


def main() -> None:
    timeline = asyncio.run(build_vo())
    total = round(timeline[-1]["scene_end"], 3)
    master = mix_cc0_audio(timeline)
    TIMING_JSON.write_text(json.dumps({"total_duration": total, "master_wav": str(master), "scenes": timeline}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Generated Telugu Bhikshatana audio: total={total}s across {len(timeline)} scenes")
    for sc in timeline:
        print(f"  S{sc['id']:02d} ({sc['name']}): {sc['scene_start']:.2f}s - {sc['scene_end']:.2f}s (VO {sc['vo_dur']:.2f}s)")


if __name__ == "__main__":
    main()
