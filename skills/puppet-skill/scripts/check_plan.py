"""Check a plan.json before any render: schema words, timing, pacing and captions.

    python -I -X utf8 check_plan.py plan.json [--action-clock shot|absolute] [--forbid porus:kneel] [--curtain 2.6]
    python -I -X utf8 check_plan.py lineup.plan.json --sheet     # a test sheet (line-up, set or motion test), not a film

FAIL = the engine may refuse it or the film breaks a hard rule. WARN = allowed, but look again.
Exit code 1 when anything FAILs.

Hard rules checked:
  every value is one the engine knows (sky, type, piece, action, camera move, transition, caption mode); the names
  come from engine/plan.schema.json, library/props.js and every engine/lib/*.manifest.json (the mythology pack)
  no blocked action (fall, trip) on a character marked respect (deities, sages, divine serpents and vahanas)
  shots run from 0 to the end with no gaps or overlaps; every action falls inside its shot
  the first shot opens with curtain_open, the film ends with curtain_close, exactly one slit
  no stretch longer than 7 s without a visual change (new shot, action or camera beat)
  caption cards do not overlap, every card is 1-5 words, and all of them end before the closing curtain
  sound cues in the plan (shot "sfx", top-level "sfx": cues / swap / drop) name kinds in assets/sfx/sfx_map.json
Pacing targets (WARN): a change every ~2.6 s on average; about 1/3 of joins are dissolves, the rest mostly cuts.
--sheet skips the film-only rules (curtains, one slit, CTA, pacing, closing-curtain captions) for test sheets.
"""
import argparse
import glob
import json
import os
import re
import statistics
import sys

SKIES = {"amber", "night", "teal_sea", "dusk", "ember", "void"}
PEOPLE = {"king", "warrior", "queen", "sage", "child", "villager", "messenger"}
ANIMALS = {"horse", "elephant", "camel", "lion", "eagle", "snake"}
PIECES = {"sun", "moon", "stars", "cloud", "river", "reeds", "palm", "tree", "mountain", "dunes", "tent", "hut", "palace",
          "city_gate", "arch", "banner", "torch", "fire", "ship", "throne", "chains", "lamp"}
ACTIONS = {"raise_arm", "lower_arm", "point", "bow", "kneel", "stand", "walk", "turn", "nod", "strike", "fall", "trunk_swing",
           "rear", "enter_rise", "enter_drop", "exit_fade", "speak"}
CAMERA = {"push", "pan_left", "pan_right", "rise", "sink"}
TRANSITIONS = {"curtain_open", "cut", "dissolve", "slit"}
MODES = {"en_smallcaps", "roman_urdu", "urdu", "none"}
FORMATS = {"9x16", "16x9", "both"}
# Engine v2 additions (engine/README.md); the engine's own plan.schema.json and library/props.js are read too when present.
SKIES |= {"sea", "day", "storm", "teal", "sunset", "fire", "battle", "black", "dark"}
PEOPLE |= {"indian_warrior", "macedonian", "soldier", "woman", "oldman", "old_man", "man", "boy", "girl", "archer", "hoplite"}
PIECES |= {"star", "clouds", "hills", "mountains", "waves", "sea", "bank", "ground", "floor", "boat", "brazier", "camp", "army",
           "spears", "smoke", "rain", "storm", "lightning", "ground_mist"}
ACTIONS |= {"enter_fade", "roar", "flap", "idle"}
CAMERA |= {"pull", "none", "still"}
RESPECT, BLOCKED, SFX_KINDS = set(), set(), set()
SKILL_DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def load_engine_names():
    """Union the built-in names with what this copy of the engine says it knows."""
    sch = os.path.join(SKILL_DIR, "engine", "plan.schema.json")
    if os.path.exists(sch):
        with open(sch, encoding="utf-8") as f:
            shot = json.load(f)["properties"]["shots"]["items"]["properties"]
        SKIES.update(shot["sky"].get("enum", []))
        TRANSITIONS.update(shot["transition_in"].get("enum", []))
        CAMERA.update(shot["camera"]["properties"]["move"].get("enum", []))
        cast = shot["cast"]["items"]["properties"]
        for t in cast["type"].get("enum", []):
            (ANIMALS if t in ANIMALS else PEOPLE).add(t)
        ACTIONS.update(cast["actions"]["items"]["properties"]["do"].get("enum", []))
    props = os.path.join(SKILL_DIR, "library", "props.js")
    if os.path.exists(props):
        with open(props, encoding="utf-8") as f:
            js = f.read()
        PIECES.update(re.findall(r"^PROPS\.([a-z_]+)\s*=", js, re.M))
        m = re.search(r"PROP_ALIAS\s*=\s*\{([^}]*)\}", js)
        if m:
            PIECES.update(re.findall(r"([a-z_]+)\s*:", m.group(1)))
    # library packs (engine/lib/*.manifest.json, e.g. the mythology pack): the names they add, and their respect rules
    for man in sorted(glob.glob(os.path.join(SKILL_DIR, "engine", "lib", "*.manifest.json"))):
        with open(man, encoding="utf-8") as f:
            mj = json.load(f)
        nm = mj.get("names", {})
        PEOPLE.update(nm.get("people", []), nm.get("person_aliases", {}).keys())
        ANIMALS.update(nm.get("animals", []))
        SKIES.update(nm.get("skies", []), nm.get("sky_aliases", []))
        PIECES.update(nm.get("pieces", []), nm.get("piece_aliases", []))
        ACTIONS.update(nm.get("actions", []))
        MODES.update(nm.get("caption_modes", []))
        alias = nm.get("person_aliases", {})
        rs = mj.get("respect", {})
        for t in rs.get("types", []):
            RESPECT.add(t)
            RESPECT.update(a for a, tgt in alias.items() if tgt == t)
        RESPECT.update(rs.get("animal_types", []))
        BLOCKED.update(rs.get("blocked_actions", []))
    smap = os.path.join(SKILL_DIR, "assets", "sfx", "sfx_map.json")
    if os.path.exists(smap):
        with open(smap, encoding="utf-8") as f:
            SFX_KINDS.update(k for k in json.load(f) if not k.startswith("_"))


# actions big enough to count as a visual change for pacing (nod, speak, point, turn, lower_arm are small)
BIG = {"walk", "rear", "strike", "fall", "enter_rise", "enter_drop", "exit_fade", "kneel", "bow", "stand", "trunk_swing", "raise_arm",
       "fly", "throw", "sit_up", "draw_bow", "release"}


def check_cue(r, where, cue, t0, t1, clock_name):
    """One sound cue from the plan: a known kind, inside its window."""
    kind = cue.get("kind")
    if SFX_KINDS and kind not in SFX_KINDS:
        r.fail(f"{where}: sfx kind {kind!r} is not in assets/sfx/sfx_map.json")
    t = float(cue.get("t", 0))
    if not (t0 - 1e-6 <= t <= t1 + 1e-6):
        r.fail(f"{where}: sfx {kind} at t={t:.2f} ({clock_name}) falls outside {t0:.2f}-{t1:.2f}")
    if cue.get("end") is not None and float(cue["end"]) <= t:
        r.fail(f"{where}: sfx {kind} ends before it starts")


class Report:
    def __init__(self):
        self.items = []

    def fail(self, msg):
        self.items.append(("FAIL", msg))

    def warn(self, msg):
        self.items.append(("WARN", msg))

    def ok(self, msg):
        self.items.append(("OK", msg))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan")
    ap.add_argument("--action-clock", choices=["shot", "absolute"], default="shot",
                    help="whether action t is seconds from the shot start (engine default) or film time")
    ap.add_argument("--forbid", action="append", default=[], help="id:action that must never happen, e.g. porus:kneel")
    ap.add_argument("--curtain", type=float, default=2.4, help="closing curtain (1.4 s) + CTA hold (1.0 s) in the engine; end.at overrides")
    ap.add_argument("--max-static", type=float, default=7.0)
    ap.add_argument("--list", action="store_true", help="also print the shot list (time, join, sky, cast, words said) for the storyboard")
    ap.add_argument("--sheet", action="store_true", help="a test sheet (line-up, set or motion test): skip the film-only rules")
    a = ap.parse_args()
    film = not a.sheet
    load_engine_names()

    with open(a.plan, encoding="utf-8") as f:
        p = json.load(f)
    r = Report()
    eps = 1.0 / max(1, p.get("fps", 30)) + 1e-6

    for k in ("title", "format", "fps", "duration", "captions", "shots", "end"):
        if k not in p:
            r.fail(f"missing top-level key: {k}")
    if p.get("format") not in FORMATS:
        r.fail(f"format {p.get('format')!r} not in {sorted(FORMATS)}")
    dur = float(p.get("duration", 0))
    shots = p.get("shots", [])
    if not shots:
        r.fail("no shots")

    # ---- shots ----
    events = []  # (time, what)
    prev_end = 0.0
    ids_all = set()
    joins = []
    for i, s in enumerate(shots):
        sid = s.get("id", f"#{i}")
        st, en = float(s.get("start", -1)), float(s.get("end", -1))
        if i == 0 and abs(st) > eps:
            r.fail(f"{sid}: first shot must start at 0 (starts {st})")
        if i > 0 and abs(st - prev_end) > eps:
            r.fail(f"{sid}: starts {st:.3f} but previous shot ends {prev_end:.3f} (gap or overlap)")
        if en - st < 0.5:
            r.fail(f"{sid}: shorter than 0.5 s")
        prev_end = en
        if s.get("sky") not in SKIES:
            r.fail(f"{sid}: sky {s.get('sky')!r} unknown")
        tr = s.get("transition_in", "cut")
        if tr not in TRANSITIONS:
            r.fail(f"{sid}: transition_in {tr!r} unknown")
        if film and i == 0 and tr != "curtain_open":
            r.fail(f"{sid}: the first shot must open with curtain_open")
        if i > 0:
            joins.append(tr)
            if tr == "curtain_open":
                r.fail(f"{sid}: curtain_open is only for the first shot")
        events.append((st, f"{sid} starts ({tr})"))
        for piece in s.get("set", []):
            if piece.get("piece") not in PIECES:
                r.fail(f"{sid}: set piece {piece.get('piece')!r} unknown")
            x = piece.get("x", 0.5)
            if not -0.3 <= x <= 1.3:
                r.warn(f"{sid}: {piece.get('piece')} x={x} is far off stage")
        cam = s.get("camera")
        if cam:
            if cam.get("move") not in CAMERA:
                r.fail(f"{sid}: camera move {cam.get('move')!r} unknown")
            amt = cam.get("amount", 0.04)
            if not 0 < amt <= 0.15:
                r.warn(f"{sid}: camera amount {amt} outside 0-0.15")
        seen = set()
        for c in s.get("cast", []):
            cid = c.get("id", "?")
            if cid in seen:
                r.fail(f"{sid}: two cast members share id {cid!r}")
            seen.add(cid); ids_all.add(cid)
            if c.get("type") not in PEOPLE | ANIMALS:
                r.fail(f"{sid}/{cid}: type {c.get('type')!r} unknown")
            if c.get("rides") and c["rides"] not in ANIMALS:
                r.fail(f"{sid}/{cid}: rides {c['rides']!r} is not an animal")
            if c.get("facing", "right") not in ("left", "right"):
                r.fail(f"{sid}/{cid}: facing must be left or right")
            last_t = -1
            for act in c.get("actions", []):
                d = act.get("do")
                if d not in ACTIONS:
                    r.fail(f"{sid}/{cid}: action {d!r} unknown")
                t = float(act.get("t", 0))
                ft = st + t if a.action_clock == "shot" else t
                if not (st - eps <= ft <= en + eps):
                    r.fail(f"{sid}/{cid}: action {d} at {ft:.2f} s falls outside the shot {st:.2f}-{en:.2f}")
                if t < last_t:
                    r.warn(f"{sid}/{cid}: actions are not in time order")
                last_t = t
                if d == "walk" and "to" not in act:
                    r.warn(f"{sid}/{cid}: walk without 'to'")
                if d in ("trunk_swing",) and c.get("type") != "elephant" and c.get("rides") != "elephant":
                    r.warn(f"{sid}/{cid}: trunk_swing on something that is not an elephant")
                if d == "rear" and c.get("type") != "horse" and c.get("rides") != "horse":
                    r.warn(f"{sid}/{cid}: rear on something that is not a horse")
                for fb in a.forbid:
                    fid, fact = fb.split(":", 1)
                    if cid == fid and d == fact:
                        r.fail(f"{sid}/{cid}: forbidden action {d}")
                if d in BLOCKED and (c.get("type") in RESPECT):
                    r.fail(f"{sid}/{cid}: {d} on {c.get('type')} (marked respect: deities, sages and their vahanas never {d}; the engine skips it)")
                if d in BIG:
                    events.append((ft, f"{sid}/{cid} {d}"))
        title = s.get("title")
        if title and title.get("urdu") and not any("؀" <= ch <= "ۿ" for ch in title["urdu"]):
            r.warn(f"{sid}: title.urdu has no Urdu letters")
        if title and title.get("hindi") and not any("ऀ" <= ch <= "ॿ" for ch in title["hindi"]):
            r.warn(f"{sid}: title.hindi has no Devanagari letters")
        for cue in s.get("sfx", []) or []:
            check_cue(r, sid, cue, 0.0, en - st, "seconds from the shot start")
    if shots and abs(prev_end - dur) > eps:
        r.fail(f"last shot ends {prev_end:.3f} but duration is {dur:.3f}")

    end = p.get("end", {})
    if end.get("at") is not None:
        a.curtain = dur - float(end["at"])
    if not film and end.get("type") != "curtain_close":
        a.curtain = 0.0  # a test sheet with no closing curtain
    if film and end.get("type") != "curtain_close":
        r.fail("end.type must be curtain_close")
    if film and not end.get("cta"):
        r.warn("end.cta is empty (the CTA should be the user's own channel)")

    # ---- sound cues written into the plan (read by sfx_cues.py) ----
    psfx = p.get("sfx") or {}
    if psfx and not isinstance(psfx, dict):
        r.fail("top-level sfx must be an object: {cues: [...], swap: {...}, drop: [...]}")
        psfx = {}
    for k, cue in enumerate(psfx.get("cues", []) or []):
        check_cue(r, f"sfx.cues[{k}]", cue, 0.0, dur, "film seconds")
    for src, dst in (psfx.get("swap") or {}).items():
        if SFX_KINDS and (src not in SFX_KINDS or dst not in SFX_KINDS):
            r.fail(f"sfx.swap {src} -> {dst}: both must be kinds in assets/sfx/sfx_map.json")
    for kind in psfx.get("drop", []) or []:
        if SFX_KINDS and kind not in SFX_KINDS:
            r.warn(f"sfx.drop {kind!r} is not a kind in assets/sfx/sfx_map.json")

    slits = joins.count("slit")
    if film and slits != 1:
        r.fail(f"{slits} slit transitions; use exactly one (the reveal)")
    if film and joins:
        share = joins.count("dissolve") / len(joins)
        msg = f"dissolves {joins.count('dissolve')}/{len(joins)} joins = {share:.0%} (target ~33%)"
        (r.ok if 0.2 <= share <= 0.45 else r.warn)(msg)

    # ---- pacing ----
    times = []
    for t in sorted(t for t, _ in events) + [max(0.0, dur - a.curtain)]:
        if not times or t - times[-1] >= 0.5:  # beats closer than 0.5 s read as one change
            times.append(t)
    pairs = [(b - a2, a2) for a2, b in zip(times, times[1:]) if b - a2 > 0.05]
    gaps = [g for g, _ in pairs]
    if gaps and film:
        mx, where = max(pairs)
        (r.fail if mx > a.max_static else r.ok)(f"longest stretch without a visual change: {mx:.2f} s (from {where:.2f} s; limit {a.max_static} s)")
        mean_gap = (times[-1] - times[0]) / max(1, len(gaps))
        per_min = 60.0 / mean_gap if mean_gap else 0
        (r.ok if mean_gap <= 3.2 else r.warn)(f"a visual change every {mean_gap:.2f} s on average ({per_min:.0f} per minute; target ~2.6 s)")
        r.ok(f"median gap between changes {statistics.median(gaps):.2f} s")

    # ---- captions ----
    cap = p.get("captions", {})
    if cap.get("mode") not in MODES:
        r.fail(f"captions.mode {cap.get('mode')!r} not in {sorted(MODES)}")
    cards = cap.get("cards", [])
    if cap.get("mode") != "none" and not cards:
        r.fail("captions mode is not none but there are no cards")
    last = -1.0
    for k, c in enumerate(cards):
        n = len(c.get("words", []))
        if n == 0 or n > 5:
            r.fail(f"card {k}: {n} words (1-5 allowed)")
        elif n == 1:
            r.warn(f"card {k}: one word ({c['words'][0]['w']!r}); 2-5 reads better")
        elif n == 5 and cap.get("mode") == "hindi":
            r.warn(f"card {k}: 5 words; Hindi cards read best at 2-4 (make_cards.py --mode hindi)")
        if cap.get("mode") == "hindi" and any(ch in str(w.get("w", "")) for w in c.get("words", []) for ch in "।,"):
            r.warn(f"card {k}: a danda or comma is shown; Hindi cards drop them")
        if c["start"] < last - eps:
            r.fail(f"card {k} starts {c['start']:.2f} before the previous card ends {last:.2f}")
        if c["end"] <= c["start"]:
            r.fail(f"card {k} ends before it starts")
        for w in c.get("words", []):
            if w["start"] < c["start"] - eps or w["end"] > c["end"] + 0.5:
                r.warn(f"card {k}: word {w['w']!r} sits outside its card time")
        last = c["end"]
    if cards and cards[-1]["end"] > dur - a.curtain + eps:
        r.fail(f"last caption ends {cards[-1]['end']:.2f} s, inside the closing curtain (starts ~{dur - a.curtain:.2f} s)")

    if a.list:  # the shot list for the storyboard gate: time, join, sky, who, what is said
        print("| shot | time | join | sky | on stage | said |\n|---|---|---|---|---|---|")
        for s in shots:
            st, en = float(s["start"]), float(s["end"])
            said = " ".join(w["w"] for c in cards for w in c["words"] if st <= w["start"] < en)
            who = ", ".join(f"{c.get('id')}" + (f" on {c['rides']}" if c.get("rides") else "") for c in s.get("cast", [])) or "-"
            print(f"| {s.get('id')} | {st:.1f}-{en:.1f} | {s.get('transition_in', 'cut')} | {s.get('sky')} | {who} | {said} |")
        print()
    fails = [m for lvl, m in r.items if lvl == "FAIL"]
    for lvl, m in r.items:
        print(f"{lvl:4}  {m}")
    print(f"\n{len(shots)} shots, {len(events)} visual events, {len(cards)} caption cards, duration {dur:.2f} s"
          + (" (test sheet: film-only rules skipped)" if a.sheet else ""))
    print("RESULT: " + ("FAIL" if fails else "PASS"))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
