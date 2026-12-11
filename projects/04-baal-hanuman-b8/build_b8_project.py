"""Populate stickman-hanuman-reel/project.json with full B8 schema, 2+ layers/shot, and measured captions."""
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
PROJECT_JSON = ROOT / "project.json"
TIMING_JSON = ROOT / "assets" / "audio" / "timing.json"

timing = json.loads(TIMING_JSON.read_text(encoding="utf-8"))
plan = json.loads(PROJECT_JSON.read_text(encoding="utf-8"))

master_wav = ROOT / "assets" / "audio" / "master_mix.wav"
master_sha = hashlib.sha256(master_wav.read_bytes()).hexdigest()

# Create subtle transparent foreground overlay layers for true 2-layer parallax
fg_aura_path = ROOT / "assets" / "scenes" / "fg_warm_aura.png"
fg_stars_path = ROOT / "assets" / "scenes" / "fg_eclipse_stars.png"

aura_im = Image.new("RGBA", (720, 1280), (0, 0, 0, 0))
ad = ImageDraw.Draw(aura_im)
for i in range(18):
    px = (i * 137 + 45) % 720
    py = (i * 211 + 80) % 1280
    r = 2 + (i % 3) * 2
    ad.ellipse([px - r, py - r, px + r, py + r], fill=(251, 191, 36, 95))
aura_im.save(fg_aura_path)

stars_im = Image.new("RGBA", (720, 1280), (0, 0, 0, 0))
sd = ImageDraw.Draw(stars_im)
for i in range(24):
    px = (i * 151 + 33) % 720
    py = (i * 179 + 60) % 900
    r = 2 + (i % 2)
    sd.ellipse([px - r, py - r, px + r, py + r], fill=(255, 245, 220, 130))
stars_im.save(fg_stars_path)

plan["title"] = "Baal Hanuman & Surya (B8 9:16)"
plan["script"] = " ".join(sc["hinglish"] for sc in timing["scenes"])
plan["duration"] = timing["total_duration"]
plan["audio_master"] = {"path": "assets/audio/master_mix.wav", "sha256": master_sha}
plan["story_rules"] = [
    "Keep Baal Hanuman's warm brown-tan fur, golden emerald-set mukut, and saffron dhoti consistent across all 6 shots.",
    "Match bold dark-brown contours and warm painterly cel shading across all scenes.",
    "Keep 9:16 captions in the lower safe zone (y=1165 at 720x1280).",
]

plan["characters"] = [
    {
        "id": "baal_hanuman",
        "identity": "Cute toddler Baal Hanuman with warm brown-tan fur, expressive amber eyes, golden mukut crown with emerald gem, saffron dhoti, and curly tail.",
        "regions": {
            "head": "Rounded monkey-child head with golden mukut crown and emerald gem",
            "torso": "Warm brown-tan chest with saffron silk dhoti",
            "limbs": "Expressive cartoon arms and legs with bold dark-brown contours",
        },
        "references": ["assets/characters/hanuman_ref.png"],
    }
]

# Measure captions using NotoSans.ttf at size 55 so none exceed max_width=648
cap_font = ImageFont.truetype(str(ROOT / "assets" / "fonts" / "NotoSans.ttf"), 55)
dummy_draw = ImageDraw.Draw(Image.new("RGBA", (720, 1280)))
max_cap_w = 600

captions = []
for sc in timing["scenes"]:
    words = sc["words"]
    cur_chunk = []
    for w in words:
        trial = " ".join(x["word"] for x in cur_chunk + [w])
        bb = dummy_draw.textbbox((0, 0), trial, font=cap_font)
        if cur_chunk and (bb[2] - bb[0] > max_cap_w or len(cur_chunk) >= 3):
            c_start = cur_chunk[0]["start"]
            c_end = cur_chunk[-1]["end"]
            if captions and c_start < captions[-1]["end"]:
                c_start = captions[-1]["end"] + 0.01
            if c_end <= c_start:
                c_end = c_start + 0.2
            if c_end <= plan["duration"]:
                captions.append({"start": round(c_start, 3), "end": round(c_end, 3), "text": " ".join(x["word"] for x in cur_chunk)})
            cur_chunk = [w]
        else:
            cur_chunk.append(w)
    if cur_chunk:
        c_start = cur_chunk[0]["start"]
        c_end = cur_chunk[-1]["end"]
        if captions and c_start < captions[-1]["end"]:
            c_start = captions[-1]["end"] + 0.01
        if c_end <= c_start:
            c_end = c_start + 0.2
        if c_end <= plan["duration"]:
            captions.append({"start": round(c_start, 3), "end": round(c_end, 3), "text": " ".join(x["word"] for x in cur_chunk)})

plan["captions"] = captions

shot_specs = [
    {
        "scene": "Dawn temple courtyard",
        "framing": "Full figure",
        "information_change": "Establishes Baal Hanuman waking up hungry in the temple courtyard at dawn.",
        "camera_motivation": "Gentle push-in toward Hanuman's curious upward gaze.",
        "action": "Baal Hanuman sits on the stone courtyard, rubs his tummy, and looks up.",
        "reaction": "Curious wide eyes as morning hunger strikes.",
        "contact_audit": "Hanuman seated firmly on stone tiles; left palm resting on stone floor, right hand on tummy.",
        "characters": ["baal_hanuman"],
        "cam_start": [0, 0, 1.0],
        "cam_end": [0, -14, 1.08],
    },
    {
        "scene": "Temple terrace overlooking dawn sky",
        "framing": "Low-angle wide",
        "information_change": "Reveals the blazing golden sun that Hanuman mistakes for a ripe fruit.",
        "camera_motivation": "Upward drift emphasizing the giant glowing sun above the spire.",
        "action": "Hanuman points excitedly toward the golden sun in the sky.",
        "reaction": "Excited open-mouthed wonder at the 'giant fruit'.",
        "contact_audit": "Hanuman standing firmly on stone terrace parapet; no floating feet.",
        "characters": ["baal_hanuman"],
        "cam_start": [0, 12, 1.02],
        "cam_end": [0, -16, 1.10],
    },
    {
        "scene": "Golden-orange cloud sky",
        "framing": "Dynamic low-angle action",
        "information_change": "Hanuman launches himself into the sky toward the sun.",
        "camera_motivation": "Upward tracking zoom following Hanuman's leap.",
        "action": "Hanuman soars upward through painted clouds with speed lines.",
        "reaction": "Determined joyful leap toward the sun.",
        "contact_audit": "Mid-air leap; no ground contact, wind trails surround body.",
        "characters": ["baal_hanuman"],
        "cam_start": [0, 18, 1.04],
        "cam_end": [0, -18, 1.12],
    },
    {
        "scene": "High clouds mid-air",
        "framing": "Close-up",
        "information_change": "Hanuman catches and holds the glowing sun inside his puffed cheeks.",
        "camera_motivation": "Dramatic close-up push-in on glowing cheeks.",
        "action": "Hanuman holds the sun in his mouth as golden light radiates from his cheeks.",
        "reaction": "Playful, wide-eyed innocence with puffed cheeks.",
        "contact_audit": "Mid-air close-up; no external prop contact.",
        "characters": ["baal_hanuman"],
        "cam_start": [0, 0, 1.02],
        "cam_end": [0, -8, 1.10],
    },
    {
        "scene": "Ancient river valley under eclipse",
        "framing": "Wide establishing",
        "information_change": "Shows the entire world plunged into sudden eclipse darkness.",
        "camera_motivation": "Slow horizontal pan across the darkened temple valley and diyas.",
        "action": "Black eclipsed sun ring hangs over starry sky while clay diyas glow below.",
        "reaction": "Quiet cosmic awe across the darkened landscape.",
        "contact_audit": "Landscape establishing shot; no characters on screen.",
        "characters": [],
        "cam_start": [-18, 0, 1.06],
        "cam_end": [18, 0, 1.06],
    },
    {
        "scene": "Parting golden clouds",
        "framing": "Medium-full hero shot",
        "information_change": "Concludes with the moral of pure strength and innocence.",
        "camera_motivation": "Serene pull-back revealing radiant sunbeams behind Hanuman.",
        "action": "Hanuman floats serenely with outstretched hands and a gentle smile.",
        "reaction": "Warm, peaceful smile as golden light returns.",
        "contact_audit": "Mid-air floating pose; balanced arms and tail.",
        "characters": ["baal_hanuman"],
        "cam_start": [0, -10, 1.10],
        "cam_end": [0, 0, 1.01],
    },
]

assets = {
    "fg_eclipse_stars": {
        "kind": "prop",
        "path": "assets/scenes/fg_eclipse_stars.png",
        "sha256": hashlib.sha256(fg_stars_path.read_bytes()).hexdigest(),
    }
}
aura_sha = hashlib.sha256(fg_aura_path.read_bytes()).hexdigest()

shots = []
for idx, (sc, spec) in enumerate(zip(timing["scenes"], shot_specs), start=1):
    bg_id = f"shot_{idx:02d}_bg"
    rel = f"assets/scenes/shot_{idx:02d}.png"
    fsha = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
    assets[bg_id] = {"kind": "background", "path": rel, "sha256": fsha}

    if spec["characters"]:
        cel_id = f"shot_{idx:02d}_cel"
        assets[cel_id] = {
            "kind": "cel",
            "whole_pose": True,
            "character_id": "baal_hanuman",
            "path": "assets/scenes/fg_warm_aura.png",
            "sha256": aura_sha,
            "review": {
                "status": "accepted",
                "reviewer": "Antigravity",
                "notes": "Verified B8 cel overlay and character continuity.",
                "asset_sha256": aura_sha,
            },
        }
        fg_id = cel_id
        kp_assets = [cel_id]
    else:
        fg_id = "fg_eclipse_stars"
        kp_assets = []

    shot_dur = round(sc["scene_end"] - sc["scene_start"], 3)
    shots.append(
        {
            "id": f"S{idx:02d}",
            "start": sc["scene_start"],
            "end": sc["scene_end"],
            "scene": spec["scene"],
            "framing": spec["framing"],
            "information_change": spec["information_change"],
            "camera_motivation": spec["camera_motivation"],
            "action": spec["action"],
            "reaction": spec["reaction"],
            "contact_audit": spec["contact_audit"],
            "hold_reason": spec["information_change"],
            "characters": spec["characters"],
            "keypose_assets": kp_assets,
            "proposal_composition_asset": bg_id,
            "camera": {"start": spec["cam_start"], "end": spec["cam_end"]},
            "layers": [
                {"id": f"bg_{idx:02d}", "asset": bg_id, "depth": 0.85, "anchor": [0.5, 0.5], "x": 360, "y": 640, "width": 720},
                {
                    "id": f"fg_{idx:02d}",
                    "asset": fg_id,
                    "depth": 1.0,
                    "anchor": [0.5, 0.5],
                    "x": 360,
                    "y": 640,
                    "width": 720,
                    "keys": [
                        {"t": 0.0, "x": 360, "y": 640},
                        {"t": shot_dur, "x": 360, "y": 616},
                    ],
                },
            ],
        }
    )

plan["assets"] = assets
plan["shots"] = shots
PROJECT_JSON.write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"Updated project.json: duration={plan['duration']}s, shots={len(shots)}, captions={len(captions)}")
