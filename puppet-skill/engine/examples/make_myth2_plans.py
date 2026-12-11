# Builds the character pack 2 test plans for the engine: lineup2, darshan, the four set scenes, motion2, respect2.
import json, io, os
HERE = os.path.dirname(os.path.abspath(__file__))
def save(name, plan):
    io.open(os.path.join(HERE, name), 'w', encoding='utf-8').write(json.dumps(plan, indent=1, ensure_ascii=False))

def words(text, start, end):
    ws = text.split(); step = (end - start) / len(ws)
    return [{"w": w, "start": round(start + i * step, 3), "end": round(start + (i + 1) * step - .04, 3)} for i, w in enumerate(ws)]

# ---- lineup 2: one character per panel, labelled ----
L = [("vishnu", "Vishnu", [{"type": "vishnu"}]),
     ("lakshmi", "Lakshmi", [{"type": "lakshmi"}]),
     ("garuda", "Garuda", [{"type": "garuda"}]),
     ("yama", "Yama", [{"type": "yama"}]),
     ("yama_ride", "Yama on his buffalo", [{"type": "yama", "rides": "buffalo", "x": .46}]),
     ("urmila", "Urmila", [{"type": "urmila"}]),
     ("nidra", "Nidra Devi", [{"type": "nidra"}]),
     ("mohini", "Mohini", [{"type": "mohini"}]),
     ("luv_kush", "Luv and Kush", [{"type": "luv", "x": .34}, {"type": "kush", "x": .68}]),
     ("valmiki", "Valmiki", [{"type": "valmiki"}]),
     ("shani", "Shani and his crow", [{"type": "shani", "x": .42}, {"type": "crow", "x": .8, "scale": 1.7}]),
     ("shiva", "Shiva", [{"type": "shiva"}]),
     ("parvati", "Parvati", [{"type": "parvati"}]),
     ("ganesha", "Ganesha and his mouse", [{"type": "ganesha", "x": .44}, {"type": "mouse", "x": .8, "scale": 1.6}]),
     ("krishna", "Krishna", [{"type": "krishna"}]),
     ("ketu", "Ketu", [{"type": "ketu"}]),
     ("rahu", "Rahu", [{"type": "rahu", "x": .56, "scale": 1.5}]),
     ("sheshnag", "Sheshnag (7 hoods)", [{"type": "sheshnag", "x": .5, "scale": .8}]),
     ("sheshnag5", "Sheshnag (5 hoods)", [{"type": "sheshnag5", "x": .5, "scale": .8}]),
     ("vasuki", "Vasuki", [{"type": "vasuki", "x": .46, "scale": 1.3}]),
     ("nandi", "Nandi", [{"type": "nandi", "x": .5, "scale": 1.1}]),
     ("bull", "Bull", [{"type": "bull", "x": .5, "scale": 1.0}]),
     ("buffalo", "Buffalo", [{"type": "buffalo", "x": .5, "scale": 1.0}]),
     ("crow", "Crow", [{"type": "crow", "x": .54, "scale": 3.0}]),
     ("jatayu", "Jatayu", [{"type": "jatayu", "x": .54, "scale": 1.45}]),
     ("mouse", "Mouse", [{"type": "mouse", "x": .46, "scale": 3.4}]),
     ("crocodile", "Crocodile", [{"type": "crocodile", "x": .5, "scale": 1.1}]),
     ("gajendra", "Gajendra", [{"type": "gajendra", "x": .5, "scale": 1.0}])]
shots = []
for i, (sid, label, cast) in enumerate(L):
    s = {"id": sid, "label": label, "start": i * 2.0, "end": (i + 1) * 2.0, "sky": "amber", "transition_in": "cut",
         "camera": {"move": "none"}, "set": [{"piece": "floor"}], "cast": []}
    for k, c in enumerate(cast):
        s["cast"].append({"id": f"{sid}_{k}", "x": .5, "scale": 1.3, "facing": "right", **c})
    shots.append(s)
save("lineup2.plan.json", {"title": "Mythology pack 2 line-up", "format": "9x16", "fps": 30, "duration": len(L) * 2.0,
     "captions": {"mode": "none", "cards": []}, "shots": shots, "end": {"type": "none"}})

# ---- darshan: Vishnu, Shiva and Krishna front-facing, side by side (16x9 hero frame) ----
D = [{"id": "darshan", "label": "Darshan", "start": 0, "end": 3, "sky": "dusk", "transition_in": "cut", "camera": {"move": "none"},
      "set": [{"piece": "floor"}],
      "cast": [{"id": "vishnu", "type": "vishnu", "x": .2, "y": .8, "scale": 1.15, "opts": {"pose": "darshan"}},
               {"id": "shiva", "type": "shiva", "x": .5, "y": .8, "scale": 1.15, "opts": {"pose": "darshan"}},
               {"id": "krishna", "type": "krishna", "x": .8, "y": .8, "scale": 1.15, "opts": {"pose": "darshan"}}]}]
save("darshan.plan.json", {"title": "Darshan poses", "format": "16x9", "fps": 30, "duration": 3,
     "captions": {"mode": "none", "cards": []}, "shots": D, "end": {"type": "none"}})

# ---- the four sets (Hindi captions in Tiro, Devanagari title plates in Yatra One) ----
S = []; cards = []
def accent(ws):  # one gold accent word per Hindi card: the longest (make_cards.py --mode hindi does the same by default)
    best = max(range(len(ws)), key=lambda i: len(ws[i]["w"]))
    for i, w in enumerate(ws):
        w["accent"] = i == best
    return ws
def scene(sid, label, start, end, sky, sets, cast, caption, title=None, camera=None):
    s = {"id": sid, "label": label, "start": start, "end": end, "sky": sky, "transition_in": "cut", "set": sets, "cast": cast,
         "camera": camera or {"move": "push", "amount": .03}}
    if title: s["title"] = title
    S.append(s); d = end - start
    parts = []  # (text, comma after it): Hindi cards are 2-4 words, so a longer caption becomes one card per comma
    phrases = [p.strip() for p in caption.split(",")]  # phrase, and a phrase over 4 words is halved
    for i, ph in enumerate(phrases):
        w, comma = ph.split(), i < len(phrases) - 1
        if len(w) > 4:
            parts += [(" ".join(w[:len(w) // 2]), False), (" ".join(w[len(w) // 2:]), comma)]
        else:
            parts.append((ph, comma))
    if len(caption.split()) <= 4:
        cards.append({"start": start + .15, "end": end - .05, "words": accent(words(caption, start + .2, start + d * .66))})
        return
    span = (d * .66 - .2) / len(parts)
    for k, (ph, comma) in enumerate(parts):
        a = start + .2 + k * span
        cards.append({"start": round(a - .05, 3), "end": round(a + span - .07 if k < len(parts) - 1 else end - .05, 3),
                      "words": accent(words(ph, a, a + span - .1))})  # hindi cards drop commas and the danda
scene("kshir_sagar", "Kshir Sagar", 0, 3, "kshir",
      [{"piece": "milk_ocean", "y": .6}, {"piece": "moon", "x": .82, "y": .13, "hang": True}],
      [{"id": "shesh", "type": "sheshnag", "x": .5, "y": .7, "scale": .78},
       {"id": "vishnu", "type": "vishnu", "x": .6, "y": .6, "scale": .82, "facing": "right", "opts": {"pose": "recline"}},
       {"id": "lakshmi", "type": "lakshmi", "x": .84, "y": .63, "scale": .7, "facing": "left", "opts": {"pose": "sitg"}}],
      "क्षीर सागर में शेषनाग पर विष्णु", title={"hindi": "क्षीर सागर", "x": .5, "y": .08, "scale": .8})
scene("kailash", "Kailash", 3, 6, "kailash",
      [{"piece": "kailash", "y": .24}, {"piece": "moon", "x": .18, "y": .12, "hang": True}],
      [{"id": "shiva", "type": "shiva", "x": .5, "y": .8, "scale": .92, "opts": {"pose": "meditate"}},
       {"id": "nandi", "type": "nandi", "x": .84, "y": .8, "scale": .62, "facing": "left"}],
      "कैलाश पर महादेव ध्यान में", title={"hindi": "कैलाश", "x": .5, "y": .08, "scale": .8})
scene("ram_door_yama", "Ram's Door and Yama", 6, 9, "night",
      [{"piece": "palace_door", "x": .4}, {"piece": "ground_mist", "layer": 2}],
      [{"id": "hanuman", "type": "hanuman", "x": .3, "y": .82, "scale": .78, "facing": "right"},
       {"id": "yama", "type": "yama", "rides": "buffalo", "x": .8, "y": .84, "scale": .74, "facing": "left"}],
      "द्वार पर हनुमान, और यमराज आ पहुँचे", title={"hindi": "राम का द्वार", "x": .5, "y": .08, "scale": .8})
scene("gajendra", "Gajendra Moksha", 9, 12, "lotus",
      [{"piece": "lotus_lake", "y": .6}, {"piece": "sun", "x": .8, "y": .14, "hang": True}],
      [{"id": "gaja", "type": "gajendra", "x": .56, "y": .74, "scale": .8, "facing": "right"},
       {"id": "croc", "type": "crocodile", "x": .22, "y": .68, "scale": .82, "facing": "right", "opts": {"bite": True}}],
      "गजेन्द्र ने कमल उठाकर पुकारा", title={"hindi": "गजेन्द्र मोक्ष", "x": .5, "y": .08, "scale": .8})
save("scenes2.plan.json", {"title": "Mythology pack 2 sets", "format": "9x16", "fps": 30, "duration": 12,
     "captions": {"mode": "hindi", "cards": cards}, "shots": S, "end": {"type": "none"}})

# ---- 6 s motion test: Sheshnag's hoods sway, Vishnu's four arms (darshan), Garuda's wings ----
M = [{"id": "motion2", "start": 0, "end": 6, "sky": "kshir", "transition_in": "cut", "camera": {"move": "none"},
      "set": [{"piece": "milk_ocean", "y": .7}, {"piece": "moon", "x": .84, "y": .1, "hang": True}],
      "cast": [{"id": "garuda", "type": "garuda", "x": -.22, "y": .36, "scale": .62, "facing": "right", "opts": {"flap": True},
                "actions": [{"t": 0, "do": "fly", "to": 1.22, "y": .32, "dur": 6}]},
               {"id": "shesh", "type": "sheshnag", "x": .64, "y": .76, "scale": .62, "facing": "left"},
               {"id": "vishnu", "type": "vishnu", "x": .28, "y": .78, "scale": .8, "layer": 3, "opts": {"pose": "darshan"}}]}]
save("motion2.plan.json", {"title": "Mythology pack 2 motion test", "format": "9x16", "fps": 30, "duration": 6,
     "captions": {"mode": "none", "cards": []}, "shots": M, "end": {"type": "none"}})

# ---- respect: a fall on Vishnu and on Sheshnag must both be skipped with a warning ----
R = [{"id": "rt2", "start": 0, "end": 3, "sky": "amber", "transition_in": "cut", "camera": {"move": "none"}, "set": [{"piece": "floor"}],
      "cast": [{"id": "vishnu", "type": "vishnu", "x": .3, "actions": [{"t": .5, "do": "fall"}]},
               {"id": "shesh", "type": "sheshnag", "x": .7, "scale": .5, "actions": [{"t": .5, "do": "fall"}]},
               {"id": "buf", "type": "buffalo", "x": .7, "y": .7, "scale": .5, "actions": [{"t": .5, "do": "fall"}]}]}]
save("respect2.plan.json", {"title": "respect test 2", "format": "9x16", "fps": 30, "duration": 3,
     "captions": {"mode": "none", "cards": []}, "shots": R, "end": {"type": "none"}})
print("wrote lineup2 / darshan / scenes2 / motion2 / respect2 plans")
