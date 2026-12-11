# Builds the three mythology test plans (lineup, scenes, motion) for the engine.
import json, io, os
HERE = os.path.dirname(os.path.abspath(__file__))
def save(name, plan):
    io.open(os.path.join(HERE, name), 'w', encoding='utf-8').write(json.dumps(plan, indent=1, ensure_ascii=False))

def words(text, start, end):
    ws = text.split(); step = (end - start) / len(ws)
    return [{"w": w, "start": round(start + i * step, 3), "end": round(start + (i + 1) * step - .04, 3)} for i, w in enumerate(ws)]

# ---- lineup: one character per panel, labelled ----
L = [("ram", "Ram", {"type": "ram"}), ("lakshman", "Lakshman", {"type": "lakshman"}), ("sita", "Sita", {"type": "sita"}),
     ("hanuman", "Hanuman", {"type": "hanuman"}), ("hanuman_lift", "Hanuman lifting", {"type": "hanuman", "opts": {"pose": "lift"}, "x": .36}),
     ("hanuman_fly", "Hanuman flying", {"type": "hanuman", "opts": {"pose": "fly", "held": "mountain"}, "y": .7, "x": .36, "scale": 1.08}),
     ("ravan", "Ravan", {"type": "ravan", "scale": .86, "x": .52}), ("rakshasa", "Rakshasa", {"type": "rakshasa"}),
     ("vanara", "Vanara", {"type": "vanara"}), ("deer", "Golden deer", {"type": "golden_deer", "scale": 1.2}),
     ("pushpak", "Pushpak vimana", None)]
shots = []
for i, (sid, label, c) in enumerate(L):
    s = {"id": sid, "label": label, "start": i * 2.0, "end": (i + 1) * 2.0, "sky": "amber", "transition_in": "cut",
         "camera": {"move": "none"}, "set": [{"piece": "floor"}]}
    if c:
        c = {"id": sid + "_c", "x": .5, "scale": 1.3, "facing": "right", **c}
        s["cast"] = [c]
    else:
        s["sky"] = "dusk"; s["set"] = [{"piece": "clouds", "count": 3}, {"piece": "pushpak", "x": .5, "y": .52, "scale": 1.1}]
    shots.append(s)
save("lineup.plan.json", {"title": "Mythology pack line-up", "format": "9x16", "fps": 30, "duration": len(L) * 2.0,
     "captions": {"mode": "none", "cards": []}, "shots": shots, "end": {"type": "none"}})

# ---- the four scenes ----
S = []; cards = []
def scene(sid, label, start, end, sky, sets, cast, caption, title=None, camera=None):
    s = {"id": sid, "label": label, "start": start, "end": end, "sky": sky, "transition_in": "cut", "set": sets, "cast": cast,
         "camera": camera or {"move": "push", "amount": .03}}
    if title: s["title"] = title
    S.append(s); d = end - start
    cards.append({"start": start + .15, "end": end - .05, "words": words(caption, start + .2, start + d * .66), "pos": "low"})
scene("ram_ashram", "Ram, Lakshman, Sita", 0, 3, "amber",
      [{"piece": "hills"}, {"piece": "banyan", "x": .0, "layer": 1, "scale": 1.35}, {"piece": "banyan", "x": 1.02, "layer": 1, "scale": 1.2},
       {"piece": "parnakuti", "x": .66, "layer": 1}, {"piece": "ground"}, {"piece": "flowers", "x": .5, "layer": 3}, {"piece": "sun", "x": .3, "y": .14, "hang": True}, {"piece": "cloud", "x": .76, "y": .2}],
      [{"id": "sita", "type": "sita", "x": .45, "facing": "right", "scale": .86},
       {"id": "ram", "type": "ram", "x": .2, "facing": "right", "scale": .86},
       {"id": "lakshman", "type": "lakshman", "x": .85, "facing": "left", "scale": .86}],
      "Fourteen years in the forest.")
scene("ravan_lanka", "Ravan in Lanka", 3, 6, "ember",
      [{"piece": "lanka_hall"}, {"piece": "lanka_throne", "x": .5, "layer": 1, "stool": 70}, {"piece": "lamp", "x": .14, "y": .26}, {"piece": "lamp", "x": .86, "y": .26}],
      [{"id": "ravan", "type": "ravan", "x": .5, "y": .69, "opts": {"pose": "sit"}, "scale": .86},
       {"id": "guard1", "type": "rakshasa", "x": .08, "facing": "right", "layer": 1, "scale": .9},
       {"id": "guard2", "type": "rakshasa", "x": .93, "facing": "left", "layer": 1, "scale": .9, "opts": {"held": "spear"}}],
      "The king with ten heads.", title={"hindi": "लंका", "en": "LANKA", "x": .5, "y": .08, "scale": .8})
scene("hanuman_flight", "Hanuman with the mountain", 6, 9, "night",
      [{"piece": "lanka", "x": .86}, {"piece": "sea", "y": .64}, {"piece": "moon", "x": .2, "y": .12, "hang": True},
       {"piece": "clouds", "count": 3}, {"piece": "waves", "y": .76, "layer": 3}],
      [{"id": "hanuman", "type": "hanuman", "x": .3, "y": .56, "opts": {"pose": "fly", "held": "mountain"}, "scale": .95,
        "actions": [{"t": 0, "do": "fly", "to": .4, "y": .54, "dur": 3}]}],
      "He carried the whole mountain.", camera={"move": "pan_right", "amount": .04})
scene("setu", "Ram Setu", 9, 12, "dusk",
      [{"piece": "sea", "y": .6}, {"piece": "setu"}, {"piece": "waves", "y": .78, "layer": 3}, {"piece": "sun", "x": .78, "y": .2, "hang": True}],
      [{"id": "v1", "type": "vanara", "x": .14, "y": .64, "scale": .78, "opts": {"held": "none"}, "actions": [{"t": 0, "do": "walk", "to": .3}]},
       {"id": "v2", "type": "vanara", "x": .36, "y": .64, "scale": .78, "opts": {"fur": "#a8784a"}, "actions": [{"t": .2, "do": "walk", "to": .5}]},
       {"id": "v3", "type": "vanara", "x": .58, "y": .64, "scale": .78, "opts": {"held": "none", "fur": "#9a6a40"}, "actions": [{"t": .1, "do": "walk", "to": .72}]},
       {"id": "v4", "type": "vanara", "x": .8, "y": .64, "scale": .78, "opts": {"held": "rock"}, "actions": [{"t": .3, "do": "walk", "to": .94}]},
       {"id": "v5", "type": "vanara", "x": .26, "y": .62, "layer": 1, "scale": .6, "opts": {"held": "none"}, "actions": [{"t": 0, "do": "walk", "to": .45}]},
       {"id": "v6", "type": "vanara", "x": .66, "y": .62, "layer": 1, "scale": .6, "actions": [{"t": .1, "do": "walk", "to": .84}]}],
      "A bridge across the sea.", camera={"move": "pan_right", "amount": .03})
save("scenes.plan.json", {"title": "Mythology pack scenes", "format": "9x16", "fps": 30, "duration": 12,
     "captions": {"mode": "en_smallcaps", "cards": cards}, "shots": S, "end": {"type": "none"}})

# ---- 5 s motion test: heads sway, Hanuman flies across, Ram draws the bow ----
M = [{"id": "motion", "start": 0, "end": 5, "sky": "dusk", "transition_in": "cut", "camera": {"move": "none"},
      "set": [{"piece": "sea", "y": .62}, {"piece": "ground"}, {"piece": "clouds", "count": 2}, {"piece": "sun", "x": .5, "y": .16, "hang": True}],
      "cast": [{"id": "hanuman", "type": "hanuman", "x": -.25, "y": .36, "scale": .62, "opts": {"pose": "fly", "held": "mountain"},
                "actions": [{"t": 0, "do": "fly", "to": 1.25, "y": .3, "dur": 5}]},
               {"id": "ram", "type": "ram", "x": .2, "facing": "right", "scale": .92, "actions": [{"t": .6, "do": "draw_bow", "dur": 1.4}, {"t": 4.0, "do": "release"}]},
               {"id": "ravan", "type": "ravan", "x": .7, "facing": "left", "scale": .64}]}]
save("motion.plan.json", {"title": "Mythology motion test", "format": "9x16", "fps": 30, "duration": 5,
     "captions": {"mode": "none", "cards": []}, "shots": M, "end": {"type": "none"}})
print("wrote lineup / scenes / motion plans")
