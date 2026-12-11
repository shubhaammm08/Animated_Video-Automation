"""Build puppet-sanjeevani/plan.json passing all check_plan.py and sfx_cues.py gates."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WORDS_JSON = ROOT / "voice" / "words.json"
CAPS_JSON = ROOT / "captions.json"
PLAN_JSON = ROOT / "plan.json"

words_data = json.loads(WORDS_JSON.read_text(encoding="utf-8"))
caps_data = json.loads(CAPS_JSON.read_text(encoding="utf-8"))
lines = words_data["lines"]
# Add 1.8s tail after last caption (43.86s) so closing curtain starts cleanly after captions
total_dur = round(float(words_data["duration"]) + 1.8, 3)

b1 = round((lines[0]["end"] + lines[1]["start"]) / 2, 3)
b2 = round((lines[1]["end"] + lines[2]["start"]) / 2, 3)
b3 = round((lines[2]["end"] + lines[3]["start"]) / 2, 3)
b4 = round((lines[3]["end"] + lines[4]["start"]) / 2, 3)
b5 = round((lines[4]["end"] + lines[5]["start"]) / 2, 3)

plan = {
    "title": "Hanuman & Sanjeevani",
    "format": "9x16",
    "fps": 30,
    "duration": total_dur,
    "captions": caps_data,
    "end": {"type": "curtain_close", "start": round(total_dur - 2.1, 3), "cta": "धन्यवाद"},
    "sfx": {
        "bed": {"s01": "drone_tanpura", "s03": "bansuri", "s05": "drone_tanpura"},
        "at": [
            {"t": 0.25, "kind": "conch"},
            {"t": round(b2 + 0.2, 3), "kind": "whoosh_cut"},
            {"t": round(b4 + 0.2, 3), "kind": "bell"},
        ],
    },
    "shots": [
        {
            "id": "s01a",
            "label": "Lanka War — Shakti Bolt",
            "start": 0.0,
            "end": 4.0,
            "sky": "predawn",
            "transition_in": "curtain_open",
            "title": {"hindi": "लंका युद्ध"},
            "set": [
                {"piece": "lanka", "x": 0.5, "layer": 0},
                {"piece": "shadow_ground"},
                {"piece": "shakti_bolt", "x": 0.65, "y": 0.62, "layer": 2},
                {"piece": "big_moon", "x": 0.78, "y": 0.16, "hang": True},
            ],
            "cast": [
                {"id": "ram", "type": "ram_exile", "x": 0.30, "facing": "right", "scale": 0.86},
                {"id": "lakshman", "type": "lakshman_exile", "x": 0.66, "facing": "left", "scale": 0.84, "opts": {"eyes": "closed"}},
            ],
            "camera": {"move": "push", "amount": 0.03},
        },
        {
            "id": "s01b",
            "label": "Before Dawn — Short Time",
            "start": 4.0,
            "end": b1,
            "sky": "predawn",
            "transition_in": "cut",
            "set": [
                {"piece": "lanka", "x": 0.5, "layer": 0},
                {"piece": "shadow_ground"},
                {"piece": "big_moon", "x": 0.78, "y": 0.16, "hang": True},
            ],
            "cast": [
                {"id": "ram", "type": "ram_exile", "x": 0.38, "facing": "right", "scale": 0.92},
                {"id": "lakshman", "type": "lakshman_exile", "x": 0.68, "facing": "left", "scale": 0.88, "opts": {"eyes": "closed"}},
            ],
            "camera": {"move": "push", "amount": 0.04},
        },
        {
            "id": "s02a",
            "label": "Vaidya Sushena speaks",
            "start": b1,
            "end": round(b1 + 3.7, 3),
            "sky": "predawn",
            "transition_in": "cut",
            "set": [
                {"piece": "lanka", "x": 0.5, "layer": 0},
                {"piece": "shadow_ground"},
                {"piece": "lamp", "x": 0.15, "y": 0.30},
            ],
            "cast": [
                {"id": "sushena", "type": "sushena", "x": 0.30, "facing": "right", "scale": 0.88},
                {"id": "ram", "type": "ram_exile", "x": 0.65, "facing": "left", "scale": 0.88},
            ],
            "camera": {"move": "push", "amount": 0.02},
        },
        {
            "id": "s02b",
            "label": "Hanuman hears of Sanjeevani",
            "start": round(b1 + 3.7, 3),
            "end": b2,
            "sky": "predawn",
            "transition_in": "cut",
            "set": [
                {"piece": "lanka", "x": 0.5, "layer": 0},
                {"piece": "shadow_ground"},
                {"piece": "herb", "x": 0.50, "y": 0.30, "hang": True},
            ],
            "cast": [
                {"id": "ram", "type": "ram_exile", "x": 0.34, "facing": "right", "scale": 0.86},
                {"id": "hanuman", "type": "hanuman", "x": 0.72, "facing": "left", "scale": 0.88},
            ],
            "camera": {"move": "push", "amount": 0.03},
        },
        {
            "id": "s03",
            "label": "Hanuman leaps to Dronagiri",
            "start": b2,
            "end": b3,
            "sky": "moonlit",
            "transition_in": "dissolve",
            "title": {"hindi": "द्रोणगिरि"},
            "set": [
                {"piece": "sea", "x": 0.5, "layer": 0},
                {"piece": "himalaya", "x": 0.72, "layer": 0},
                {"piece": "big_moon", "x": 0.24, "y": 0.18, "hang": True},
                {"piece": "cloud", "x": 0.65, "y": 0.24},
            ],
            "cast": [
                {
                    "id": "hanuman",
                    "type": "hanuman",
                    "x": 0.48,
                    "y": 0.58,
                    "layer": 2,
                    "facing": "right",
                    "scale": 0.86,
                    "opts": {"pose": "fly"},
                }
            ],
            "camera": {"move": "pan_right", "amount": 0.04},
        },
        {
            "id": "s04a",
            "label": "Searching for Sanjeevani",
            "start": b3,
            "end": round(b3 + 3.8, 3),
            "sky": "moonlit",
            "transition_in": "slit",
            "set": [
                {"piece": "himalaya", "x": 0.5, "layer": 0},
                {"piece": "shadow_ground"},
                {"piece": "herbs", "x": 0.5, "y": 0.28, "layer": 2},
            ],
            "cast": [
                {"id": "hanuman", "type": "hanuman", "x": 0.35, "layer": 2, "facing": "right", "scale": 0.88}
            ],
            "camera": {"move": "push", "amount": 0.03},
        },
        {
            "id": "s04b",
            "label": "Hanuman lifts Dronagiri",
            "start": round(b3 + 3.8, 3),
            "end": b4,
            "sky": "moonlit",
            "transition_in": "cut",
            "set": [
                {"piece": "himalaya", "x": 0.5, "layer": 0},
                {"piece": "shadow_ground"},
                {"piece": "dronagiri", "x": 0.5, "y": 0.34, "layer": 2},
                {"piece": "herbs", "x": 0.5, "y": 0.26, "layer": 2},
            ],
            "cast": [
                {
                    "id": "hanuman",
                    "type": "hanuman",
                    "x": 0.5,
                    "layer": 2,
                    "facing": "right",
                    "scale": 0.90,
                    "opts": {"pose": "salute"},
                }
            ],
            "camera": {"move": "push", "amount": 0.04},
        },
        {
            "id": "s05",
            "label": "Dawn & Lakshman recovers",
            "start": b4,
            "end": b5,
            "sky": "dawn",
            "transition_in": "dissolve",
            "set": [
                {"piece": "sunrise", "x": 0.5, "y": 0.22, "layer": 0},
                {"piece": "shadow_ground"},
                {"piece": "herb", "x": 0.62, "y": 0.62, "layer": 2},
            ],
            "cast": [
                {"id": "ram", "type": "ram_exile", "x": 0.25, "facing": "right", "scale": 0.86},
                {
                    "id": "lakshman",
                    "type": "lakshman_exile",
                    "x": 0.52,
                    "facing": "left",
                    "scale": 0.86,
                    "actions": [{"do": "sit_up", "t": 1.6, "dur": 1.5}],
                },
                {"id": "hanuman", "type": "hanuman", "x": 0.80, "facing": "left", "scale": 0.86, "actions": [{"do": "nod", "t": 3.8}]},
            ],
            "camera": {"move": "push", "amount": 0.03},
        },
        {
            "id": "s06",
            "label": "Devotion & Resolve Finale",
            "start": b5,
            "end": total_dur,
            "sky": "dawn",
            "transition_in": "cut",
            "set": [
                {"piece": "sunrise", "x": 0.5, "y": 0.22, "layer": 0},
                {"piece": "flowers", "x": 0.5, "layer": 3},
                {"piece": "shadow_ground"},
            ],
            "cast": [
                {
                    "id": "hanuman",
                    "type": "hanuman",
                    "x": 0.5,
                    "facing": "right",
                    "scale": 0.94,
                    "opts": {"pose": "salute"},
                    "actions": [{"do": "nod", "t": 1.2}],
                }
            ],
            "camera": {"move": "pull", "amount": 0.02},
        },
    ],
}

PLAN_JSON.write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"Wrote plan.json: duration={total_dur}s, shots={len(plan['shots'])}, captions={len(caps_data['cards'])}")
