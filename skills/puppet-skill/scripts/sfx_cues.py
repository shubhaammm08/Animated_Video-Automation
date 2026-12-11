"""The sound pass: SFX cues from plan.json, music ducked under the voice, master, mux onto film_silent.mp4, measure.

    python -I -X utf8 sfx_cues.py plan.json --video film_silent.mp4 --voice voice.wav --words words.json \
        --music "track.mp3" --music-start 14 --music-source "Echoes, Andrew Ev, Mixkit #188" \
        --music-license "Mixkit Stock Music Free License" --out final.mp4 --work sound/

    --plan-only    write cues.json and stop (no audio)
    --extra MAP    a second sound map (same shape as assets/sfx/sfx_map.json) with the user's own local files,
                   e.g. Mixkit sounds they downloaded. Those files are used in the video, never copied into the skill.
    --cues FILE    more cues on the film clock: a JSON list [{"t", "kind", "desc"?, "end"?}] (or {"cues": [...]}),
                   e.g. cues anchored to spoken words that a script worked out from words.json
    --drop KIND    leave every planned cue of this kind out (repeatable; listed in SOUND.md)
    --swap A=B     planned cues of kind A play kind B (repeatable), e.g. --swap title=sitar
    --action-clock shot|absolute   how action "t" is counted in plan.json (the engine reads it from the shot start)

Cues come from the plan's structure (joins, title plates, hung pieces, weather, actions, the last shot) AND from cues
written into the plan: a shot's "sfx": [{"t", "kind", "end"?}] (seconds from the shot start) and the top-level
"sfx": {"cues": [...film seconds...], "swap": {"title": "sitar"}, "drop": ["fire_crackle"]}. Swaps apply to the
planned (structural) cues only; cues written by hand play exactly the kind they name.

Licences are tracked per FILE: bundled files carry their CREDITS licence, files from --extra carry the licence in that
map (UNKNOWN when it is missing), and a file dropped into assets/sfx that CREDITS.txt does not list is marked "not
checked". A stand-in that plays another kind's file shows THAT file's licence.

Master: the voice is peak-limited just enough (a lookahead limiter, only when needed) that the mix's peak-to-loudness
ratio fits the true-peak ceiling, so loudnorm can stay LINEAR (one gain for the whole film, no pumping) and land on
the target; SOUND.md and loudness.json say which mode loudnorm used and how many dB the limiter took.

Targets (from the skill brief, measured on the exported MP4, not on a WAV):
    voice to music: the music sits 20-26 dB under the voice while the voice speaks (we aim at 23 dB), and rises
                    by --duck dB between lines; on EVERY speech frame (a 400 ms frame inside a line, within 10 dB of the voice's own level) it
                    stays at least --floor dB (20) under the voice: where a swell in the track comes closer, the music is pulled down there only.
                    Integrated loudness -14 LUFS; true peak at or below -1 dBTP.
Every cue must sound: a kind with no file plays its "fallback" kind from the map (a stand-in, listed as such in
SOUND.md); a cue with no file at all is SILENT, counted in loudness.json and failed by qa_score.py. --strict stops here.

Writes in --work: cues.json, sfx.wav, music.wav (ducked), voice_film.wav, mix.wav, SOUND.md, CREDITS.txt.
Sounds are never synthesised here: every cue plays a real recorded file or stays silent and is listed as MISSING.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

import numpy as np

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
SFX_DIR = os.path.normpath(os.path.join(HERE, "..", "assets", "sfx"))
BIG_ARM = {"raise_arm", "point", "bow"}
JOINT = {"raise_arm", "lower_arm", "point", "bow", "kneel", "stand", "turn", "nod", "walk", "speak"}


# ---------------------------------------------------------------- audio helpers
def run(cmd, text=True):
    p = subprocess.run(cmd, capture_output=True, text=text, encoding="utf-8" if text else None, errors="replace" if text else None)
    if p.returncode != 0:
        err = p.stderr if text else p.stderr.decode("utf-8", "replace")
        sys.exit("command failed: " + " ".join(map(str, cmd)) + "\n" + err[-2000:])
    return p


def decode(path, start=0.0, dur=None):
    cmd = ["ffmpeg", "-v", "error"]
    if start:
        cmd += ["-ss", f"{start:.3f}"]
    cmd += ["-i", path]
    if dur:
        cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    raw = run(cmd, text=False).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def write_wav(path, x):
    x = np.clip(x, -1.0, 1.0)
    pcm = (x * 32767.0).astype("<i2").tobytes()
    import wave
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm)


def db2lin(db):
    return 10 ** (db / 20.0)


def ebur128(path, mono=False, dur=None):
    cmd = ["ffmpeg", "-nostats"] + (["-t", f"{dur:.3f}"] if dur else []) + ["-i", path]
    if mono:
        cmd += ["-ac", "1"]
    cmd += ["-af", "ebur128=peak=true", "-f", "null", "-"]
    tail = run(cmd).stderr[-1800:]
    g = lambda pat: (float(m.group(1)) if (m := re.search(pat, tail)) else None)
    return {"I": g(r"I:\s+(-?[\d.]+) LUFS"), "LRA": g(r"LRA:\s+([\d.]+) LU"), "TP": g(r"Peak:\s+(-?[\d.]+) dBFS")}


def alimit(x, work, ceiling_db):
    """Lookahead peak limiter (ffmpeg alimiter, auto-level off) so sample peaks stay under ceiling_db dBFS.
    Works at a 0 dBFS peak internally and scales back, so the level of everything under the peaks is unchanged."""
    peak = float(np.abs(x).max())
    if peak <= 0:
        return x
    g = -20 * np.log10(peak)
    lim = float(np.clip(db2lin(ceiling_db + g), 0.0625, 1.0))
    src, dst = os.path.join(work, "_lim_in.wav"), os.path.join(work, "_lim_out.wav")
    write_wav(src, x * db2lin(g))
    for extra in (":latency=1", ""):  # latency=1 keeps it in sync (ffmpeg 5+); older builds shift it by the 5 ms attack
        p = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af", f"alimiter=limit={lim:.5f}:attack=5:release=80:level=0{extra}",
                            "-c:a", "pcm_f32le", dst], capture_output=True)
        if p.returncode == 0:
            break
    else:
        sys.exit("ffmpeg alimiter failed:\n" + p.stderr.decode("utf-8", "replace")[-1500:])
    y = decode(dst) * db2lin(-g)
    os.remove(src); os.remove(dst)
    out = np.zeros_like(x)
    out[:min(len(x), len(y))] = y[:len(x)]
    return out


def limit_peaks(x, work, max_plr, label):
    """Limit x's peaks just enough that true peak - integrated loudness <= max_plr dB (only when it is over)."""
    probe = os.path.join(work, f"_{label}_probe.wav")
    write_wav(probe, x)
    m = ebur128(probe)
    info = {"max_plr_db": round(max_plr, 1), "plr_before_db": None, "plr_after_db": None, "peak_cut_db": 0.0}
    if m["I"] is None or m["TP"] is None or m["I"] < -70:
        os.remove(probe)
        return x, info
    plr = m["TP"] - m["I"]
    info["plr_before_db"] = info["plr_after_db"] = round(plr, 1)
    tp0, out, margin = m["TP"], x, 0.3
    for _ in range(4):
        if plr <= max_plr + 0.05:
            break
        pk_db = 20 * np.log10(float(np.abs(out).max()))
        out = alimit(out, work, pk_db - (plr - max_plr) - margin)
        write_wav(probe, out)
        m = ebur128(probe)
        plr = m["TP"] - m["I"]
        margin += 0.2
    os.remove(probe)
    info["plr_after_db"] = round(plr, 1)
    info["peak_cut_db"] = round(tp0 - m["TP"], 1)
    if info["peak_cut_db"] > 0:
        print(f"{label} limiter: peaks down {info['peak_cut_db']} dB (peak-to-loudness {info['plr_before_db']} -> {info['plr_after_db']} dB, max {info['max_plr_db']})")
    return out, info


def momentary(path):
    """ebur128 momentary loudness (400 ms windows) every 100 ms -> (times, values)."""
    p = run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128=metadata=1,ametadata=print:key=lavfi.r128.M:file=-", "-f", "null", "-"])
    ts, vs, cur = [], [], None
    for line in p.stdout.splitlines():
        if line.startswith("frame:"):
            m = re.search(r"pts_time:([\d.]+)", line)
            cur = float(m.group(1)) if m else None
        elif line.startswith("lavfi.r128.M=") and cur is not None:
            ts.append(cur); vs.append(float(line.split("=")[1]))
    return np.array(ts), np.array(vs)


# ---------------------------------------------------------------- sound map
LIC, SRC = {}, {}  # per file: licence and source (a stand-in shows the licence of the file that actually plays)
ASSETS_DIR = os.path.dirname(SFX_DIR)


def credited(folder):
    """File names listed in a bundled folder's CREDITS.txt (those are the checked CC0 files)."""
    p = os.path.join(folder, "CREDITS.txt")
    if not os.path.exists(p):
        return set()
    with open(p, encoding="utf-8") as f:
        return set(re.findall(r"([\w.-]+\.(?:ogg|wav|mp3|flac))", f.read()))


def bundled_licence(path):
    folder = os.path.dirname(os.path.normpath(path))
    rel = os.path.relpath(folder, ASSETS_DIR).replace("\\", "/")
    if not rel.startswith("..") and os.path.basename(path) in credited(folder):
        return f"CC0 1.0 (bundled, see assets/{rel}/CREDITS.txt)"
    return "NOT CHECKED - a file added to the skill folder that CREDITS.txt does not list; confirm its licence before publishing"


def load_map(extra_path):
    with open(os.path.join(SFX_DIR, "sfx_map.json"), encoding="utf-8") as f:
        m = {k: v for k, v in json.load(f).items() if not k.startswith("_")}
    for k, v in m.items():
        v["files"] = [os.path.normpath(os.path.join(SFX_DIR, x)) for x in v.get("files", [])]  # may point at ../indian/
        for f in sorted(glob.glob(os.path.join(SFX_DIR, f"{k}_*.*"))):  # <kind>_name files dropped into assets/sfx
            f = os.path.normpath(f)
            if f not in v["files"] and os.path.splitext(f)[1].lower() in (".ogg", ".wav", ".mp3", ".flac"):
                v["files"].append(f)
        for f in v["files"]:
            LIC[f] = bundled_licence(f)
    if extra_path:
        with open(extra_path, encoding="utf-8") as f:
            extra = {k: v for k, v in json.load(f).items() if not k.startswith("_")}
        base = os.path.dirname(os.path.abspath(extra_path))
        for k, v in extra.items():
            files = [os.path.normpath(x if os.path.isabs(x) else os.path.join(base, x)) for x in v.get("files", [])]
            tgt = m.setdefault(k, {"gain_db": -20, "lead": 0.0})
            if v.get("replace", True) or not tgt.get("files"):
                tgt["files"] = files
            else:
                tgt["files"] = tgt.get("files", []) + files
            for key in ("gain_db", "lead", "trim", "fade_in", "fade_out", "bed", "duck", "norm", "ends_on_cue", "what", "fallback"):
                if key in v:
                    tgt[key] = v[key]
            for f in files:
                LIC[f] = v.get("licence", "UNKNOWN - check before publishing")
                SRC[f] = v.get("source", "")
    return m


def resolve_kind(smap, kind):
    """The kind whose files play for this cue: itself, else the first fallback kind that has files."""
    if smap.get(kind, {}).get("files"):
        return kind, False
    seen = {kind}
    queue = list(smap.get(kind, {}).get("fallback", []))
    while queue:
        k = queue.pop(0)
        if k in seen:
            continue
        seen.add(k)
        if smap.get(k, {}).get("files"):
            return k, True
        queue += smap.get(k, {}).get("fallback", [])
    return None, False


# ---------------------------------------------------------------- cues from the plan
def build_cues(plan, clock, curtain_len):
    cues = []
    shots = plan["shots"]
    dur = float(plan["duration"])

    def add(t, kind, desc, **kw):
        cues.append(dict(t=round(max(0.0, t), 3), kind=kind, desc=desc, **kw))

    battle_done = set()
    for i, s in enumerate(shots):
        st, en = float(s["start"]), float(s["end"])
        tr = s.get("transition_in", "cut")
        if tr == "curtain_open":
            add(st, "curtain", f"{s['id']} curtain opens")
        elif tr == "cut":
            add(st, "cut", f"{s['id']} cut")
        elif tr == "dissolve":
            add(st, "dissolve", f"{s['id']} dissolve")
        elif tr == "slit":
            add(st, "slit_riser", f"{s['id']} swell into the slit")
            add(st, "slit", f"{s['id']} slit reveal")
        if s.get("title"):
            add(st + 0.12, "title", f"{s['id']} title plate {s['title'].get('en', '')}")
        hung = [p for p in s.get("set", []) if p.get("hang")]
        if hung:
            add(st + 0.25, "rope_creak", f"{s['id']} hung {hung[0]['piece']}")
        pieces = [p.get("piece") for p in s.get("set", [])]
        clouds = sum(1 for p in s.get("set", []) if p.get("piece") == "cloud" and p.get("hang"))
        weather = [p for p in s.get("set", []) if p.get("piece") in ("rain", "storm", "lightning")]
        if weather:  # engine v2 weather pieces: rain bed, wind when heavy, thunder just after every flash
            if any(p["piece"] in ("rain", "storm") for p in weather):
                add(st, "rain", f"{s['id']} rain bed", end=en)
            if any(p["piece"] == "storm" or p.get("heavy") for p in weather) or s.get("sky") in ("night", "storm"):
                add(st, "storm_wind", f"{s['id']} storm wind bed", end=en)
            flashes = []
            for p in weather:  # the engine's defaults: rain/storm lightning [0.5, 2.0], a lightning piece [0.4, 1.9]
                lt = p.get("at", [0.4, 1.9]) if p["piece"] == "lightning" else p.get("lightning", p["piece"] == "storm")
                if lt is True:
                    lt = [0.5, 2.0]
                flashes += [float(x) for x in (lt or [])]
            for x in sorted(set(flashes)):
                if st + x < en:
                    add(st + x + 0.3, "thunder", f"{s['id']} thunder after the flash at {st + x:.2f} s")
        elif s.get("sky") == "night" and clouds >= 2:
            add(st, "storm_wind", f"{s['id']} storm bed", end=en)
            add(st, "rain", f"{s['id']} rain bed", end=en)
            add(st + (en - st) * 0.6, "thunder", f"{s['id']} thunder")
        if "fire" in pieces or "torch" in pieces:
            add(st, "fire_crackle", f"{s['id']} fire bed", end=en)
        riders = [c for c in s.get("cast", []) if c.get("rides")]
        if len(riders) >= 3:
            add(st + 0.3, "war_horn", f"{s['id']} an army of {len(riders)} riders")
        strikes = []
        for c in s.get("cast", []):
            animal = c.get("rides") or (c.get("type") if c.get("type") in ("horse", "elephant") else None)
            for a in c.get("actions", []):
                t = float(a["t"]) + (st if clock == "shot" else 0.0)
                d = a.get("do")
                who = f"{s['id']}/{c.get('id')}"
                if d in JOINT:
                    add(t, "wood_clack", f"{who} {d}")
                if d in BIG_ARM:
                    add(t, "swish", f"{who} {d}")
                if d == "strike":
                    add(t, "strike", f"{who} strike"); add(t + 0.06, "sword", f"{who} blade"); strikes.append(t)
                if d == "rear" and animal == "horse":
                    add(t, "horse_whinny", f"{who} horse rears"); add(t + 0.45, "thud", f"{who} hooves land")
                if d == "trunk_swing":
                    add(t, "elephant_trumpet", f"{who} trunk swing")
                if d in ("fall", "enter_drop"):
                    add(t + (0.35 if d == "enter_drop" else 0.25), "thud", f"{who} {d}")
                if d == "enter_rise":
                    add(t, "swish", f"{who} rises into view")
        if len(strikes) >= 2 and i not in battle_done:
            battle_done.add(i)
            add(min(strikes), "battle_low", f"{s['id']} battle")
            for t in sorted(strikes):
                add(t, "drums_low", f"{s['id']} battle drum")
        if i == len(shots) - 1 and len(shots) > 2:
            add(st + 0.15, "lesson", f"{s['id']} lesson line")
    if plan.get("end", {}).get("type") == "curtain_close":
        at = plan["end"].get("at")
        add(float(at) if at is not None else dur - curtain_len, "curtain", "curtain closes")
    cues.sort(key=lambda c: c["t"])
    return cues


def written_cues(plan, extra_cues=None):
    """Cues written by hand: a shot's "sfx" list (shot seconds), the plan's sfx.cues and --cues (film seconds)."""
    out = []

    def take(c, t0, where):
        if not c.get("kind"):
            sys.exit(f"{where}: an sfx cue needs a kind")
        d = dict(t=round(max(0.0, t0 + float(c.get("t", 0.0))), 3), kind=c["kind"], desc=c.get("desc") or f"{where} {c['kind']}", written=True)
        if c.get("end") is not None:
            d["end"] = round(t0 + float(c["end"]), 3)
        out.append(d)
    for s in plan["shots"]:
        for c in s.get("sfx", []) or []:
            take(c, float(s["start"]), s.get("id", "shot"))
    for c in (plan.get("sfx") or {}).get("cues", []) or []:
        take(c, 0.0, "plan")
    for c in extra_cues or []:
        take(c, 0.0, "--cues")
    return out


def all_cues(plan, clock, curtain_len, extra_cues=None, swap=None, drop=None):
    """Structural cues (swapped / dropped as asked) + written cues, in time order. Returns (cues, dropped)."""
    swap = dict((plan.get("sfx") or {}).get("swap") or {}, **(swap or {}))
    drop = set((plan.get("sfx") or {}).get("drop") or []) | set(drop or [])
    auto, dropped = [], []
    for c in build_cues(plan, clock, curtain_len):
        if c["kind"] in drop:
            dropped.append(c); continue
        if c["kind"] in swap:
            c["desc"] += f" ({c['kind']} -> {swap[c['kind']]})"; c["kind"] = swap[c["kind"]]
        auto.append(c)
    cues = auto + written_cues(plan, extra_cues)
    cues.sort(key=lambda c: c["t"])
    return cues, dropped


# ---------------------------------------------------------------- voice activity -> duck envelope
def speech_intervals(words_path, voice_at, pad_gap=0.3):
    with open(words_path, encoding="utf-8") as f:
        ws = json.load(f)["words"]
    iv = []
    for w in ws:
        s, e = w["start"] + voice_at, w["end"] + voice_at
        if iv and s - iv[-1][1] <= pad_gap:
            iv[-1][1] = max(iv[-1][1], e)
        else:
            iv.append([s, e])
    return iv


def speech_from_audio(voice, voice_at, thr_db=-40.0):
    mono = voice.mean(axis=1)
    hop = SR // 50
    n = len(mono) // hop
    rms = np.sqrt((mono[:n * hop].reshape(n, hop) ** 2).mean(axis=1)) + 1e-9
    on = 20 * np.log10(rms) > thr_db
    iv, cur = [], None
    for k, v in enumerate(on):
        t = k * hop / SR + voice_at
        if v and cur is None:
            cur = [t, t]
        elif v:
            cur[1] = t + hop / SR
        elif cur is not None and t - cur[1] > 0.3:
            iv.append(cur); cur = None
    if cur:
        iv.append(cur)
    return iv


def spoken_frames(voiced, mv):
    """Momentary frames (400 ms) that hold speech: inside a spoken interval and no more than 10 dB under the voice's
    own typical level, so a breath or a short pause inside a line is not counted as speech."""
    ref = mv[voiced & (mv > -70)]
    if not len(ref):
        return voiced & (mv > -70)
    return voiced & (mv >= float(np.median(ref)) - 10.0)


def duck_envelope(n, intervals, duck_db, attack=0.12, release=0.45):
    """1.0 outside speech, db2lin(-duck_db) inside, with smooth ramps (computed at 200 Hz, then upsampled)."""
    rate = 200
    m = int(np.ceil(n / SR * rate)) + 1
    tgt = np.zeros(m)
    for s, e in intervals:
        a, b = int(max(0, (s - attack) * rate)), int(min(m, (e + 0.05) * rate))
        tgt[a:b] = 1.0
    env = np.zeros(m)
    up, down = 1.0 / max(1, attack * rate), 1.0 / max(1, release * rate)
    for k in range(1, m):
        d = tgt[k] - env[k - 1]
        env[k] = env[k - 1] + (min(d, up) if d > 0 else max(d, -down))
    gain = 1.0 - env * (1.0 - db2lin(-duck_db))
    x = np.linspace(0, m - 1, n)
    return np.interp(x, np.arange(m), gain).astype(np.float32)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan")
    ap.add_argument("--video")
    ap.add_argument("--voice")
    ap.add_argument("--voice-at", type=float, default=0.0, help="film time where voice.wav starts")
    ap.add_argument("--words", help="words.json on the voice clock (for ducking); else voice level is used")
    ap.add_argument("--music")
    ap.add_argument("--music-start", type=float, default=0.0, help="where in the track the film's music begins, seconds")
    ap.add_argument("--music-source", default="")
    ap.add_argument("--music-license", default="")
    ap.add_argument("--extra")
    ap.add_argument("--cues", help="JSON list of more cues on the film clock [{t, kind, desc?, end?}]")
    ap.add_argument("--drop", action="append", default=[], help="leave planned cues of this kind out (repeatable)")
    ap.add_argument("--swap", action="append", default=[], help="A=B: planned cues of kind A play kind B (repeatable)")
    ap.add_argument("--voice-plr", type=float, default=None,
                    help="max voice peak-to-loudness ratio in dB before the voice limiter acts (default: tp - lufs - 1.0)")
    ap.add_argument("--action-clock", choices=["shot", "absolute"], default="shot")
    ap.add_argument("--curtain", type=float, default=2.4, help="the engine closes the curtain this many seconds before the end (1.4 s close + 1.0 s CTA); end.at overrides")
    ap.add_argument("--under", type=float, default=23.0, help="dB the music sits under the voice while it speaks")
    ap.add_argument("--floor", type=float, default=20.0, help="the music is never closer than this to the voice on a spoken frame")
    ap.add_argument("--strict", action="store_true", help="exit 1 (before mixing) when any cue has no sound")
    ap.add_argument("--duck", type=float, default=6.0, help="dB the music rises between lines")
    ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--tp", type=float, default=-1.5, help="true-peak ceiling before AAC (AAC adds a little)")
    ap.add_argument("--out")
    ap.add_argument("--work", required=True)
    ap.add_argument("--plan-only", action="store_true")
    a = ap.parse_args()

    os.makedirs(a.work, exist_ok=True)
    with open(a.plan, encoding="utf-8") as f:
        plan = json.load(f)
    dur = float(plan["duration"])
    smap = load_map(a.extra)
    extra_cues = None
    if a.cues:
        with open(a.cues, encoding="utf-8") as f:
            extra_cues = json.load(f)
        extra_cues = extra_cues.get("cues", []) if isinstance(extra_cues, dict) else extra_cues
    swap = {}
    for s_ in a.swap:
        if "=" not in s_:
            sys.exit(f"--swap {s_!r}: use A=B")
        k1, k2 = s_.split("=", 1); swap[k1.strip()] = k2.strip()
    cues, dropped = all_cues(plan, a.action_clock, a.curtain, extra_cues, swap, a.drop)
    unknown = sorted({c["kind"] for c in cues if c["kind"] not in smap})
    if unknown:
        sys.exit("unknown sound kind(s): " + ", ".join(unknown) + " (kinds are in assets/sfx/sfx_map.json or your --extra map)")

    # resolve each cue to a file (rotate takes within a kind; a kind with no file plays its fallback), or SILENT
    turn, last_t, missing, stand_ins = {}, {}, {}, {}
    for c in cues:
        kind, is_stand_in = resolve_kind(smap, c["kind"])
        if kind is None:
            c["file"] = None
            missing[c["kind"]] = missing.get(c["kind"], 0) + 1
            continue
        k = smap[kind]
        if is_stand_in:
            c["plays"] = kind
            stand_ins[c["kind"]] = kind
        if not k.get("bed") and c["t"] - last_t.get(kind, -9) < 0.25:
            # same sound again within 0.25 s: it is already sounding, so this cue rides on that one
            c["file"] = None; c["merged"] = f"heard in the {kind} at {last_t[kind]:.2f} s"
            continue
        last_t[kind] = c["t"]
        i = turn.get(kind, 0); turn[kind] = i + 1
        c["file"] = k["files"][i % len(k["files"])]
        c["gain_db"] = k.get("gain_db", -18)
        c["src_kind"] = kind
    with open(os.path.join(a.work, "cues.json"), "w", encoding="utf-8") as f:
        json.dump(cues, f, ensure_ascii=False, indent=1)
    placed = [c for c in cues if c.get("file")]
    merged = sum(1 for c in cues if c.get("merged"))
    silent = sum(missing.values())
    print(f"{len(cues)} cues: {len(placed)} play a sound, {merged} ride on the same sound a moment earlier, {silent} SILENT"
          + (" (no file: " + ", ".join(f"{k} x{v}" for k, v in sorted(missing.items())) + ")" if missing else ""))
    if stand_ins:
        print("stand-ins (no file of their own yet): " + ", ".join(f"{k} -> {v}" for k, v in sorted(stand_ins.items())))
    n_written = sum(1 for c_ in cues if c_.get("written"))
    if dropped or n_written:
        print(f"{n_written} cue(s) written in the plan or --cues; {len(dropped)} planned cue(s) dropped"
              + (" (" + ", ".join(sorted({c_['kind'] for c_ in dropped})) + ")" if dropped else ""))
    if a.plan_only:
        return
    if silent and a.strict:
        sys.exit(f"--strict: {silent} cue(s) have no sound; add files to the map (see assets/sfx/CREDITS.txt)")

    n = int(round(dur * SR))
    sfx = np.zeros((n, 2), np.float32)
    beds = np.zeros((n, 2), np.float32)
    cache = {}
    for c in placed:
        k = smap[c["src_kind"]]
        ck = (c["file"], c["src_kind"])
        if ck not in cache:
            x = decode(c["file"])
            if k.get("bed") or k.get("norm"):
                # beds, and "norm" kinds (takes of different loudness), are set to -23 LUFS first, then gain_db;
                # a one-shot is measured over the part that plays (its trim)
                li = ebur128(c["file"], dur=None if k.get("bed") else k.get("trim"))["I"]
                if li is not None and li > -70:
                    x = x * db2lin(-23.0 - li)
            cache[ck] = x
        snd = cache[ck] * db2lin(c["gain_db"])
        if k.get("bed"):
            t0, t1 = c["t"], float(c.get("end", c["t"] + 3))
            L = int((t1 - t0) * SR)
            reps = int(np.ceil(L / max(1, len(snd))))
            seg = np.tile(snd, (reps, 1))[:L].copy()
            f = min(int(0.5 * SR), L // 3)
            if f > 0:
                ramp = np.linspace(0, 1, f, dtype=np.float32)[:, None]
                seg[:f] *= ramp; seg[-f:] *= ramp[::-1]
            a0 = int(t0 * SR)
            beds[a0:a0 + len(seg)] += seg[:max(0, n - a0)]
            continue
        if k.get("trim") or c.get("end") is not None:  # a one-shot with an "end" stops there (with the fade)
            m = int(k["trim"] * SR) if k.get("trim") else len(snd)
            if c.get("end") is not None:
                m = min(m, int(max(0.1, float(c["end"]) - c["t"] + k.get("lead", 0.0)) * SR))
            snd = snd[:m].copy()
            fo = min(int(float(k.get("fade_out", 0.15)) * SR), len(snd) // 2)
            if fo > 0:
                snd[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32)[:, None]
        if k.get("fade_in"):  # music phrases come in softly
            snd = snd.copy()
            fi = min(int(float(k["fade_in"]) * SR), len(snd) // 2)
            if fi > 0:
                snd[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)[:, None]
        start = c["t"] - k.get("lead", 0.0)
        if k.get("ends_on_cue"):
            start = c["t"] - len(snd) / SR + 0.05
        a0 = int(round(start * SR))
        if a0 < 0:
            snd = snd[-a0:]; a0 = 0
        b0 = min(n, a0 + len(snd))
        if b0 > a0:
            # "duck": a music phrase (bansuri, sarangi) dips under the voice like the beds and the music
            (beds if k.get("duck") else sfx)[a0:b0] += snd[:b0 - a0]

    # voice on the film clock
    voice = np.zeros((n, 2), np.float32)
    voice_lim = None
    if a.voice:
        v = decode(a.voice)
        a0 = int(round(a.voice_at * SR))
        voice[a0:a0 + len(v)] += v[:max(0, n - a0)]
        max_plr = a.voice_plr if a.voice_plr is not None else (a.tp - a.lufs - 1.0)
        voice, voice_lim = limit_peaks(voice, a.work, max_plr, "voice")
    intervals = []
    if a.words:
        intervals = speech_intervals(a.words, a.voice_at)
    elif a.voice:
        intervals = speech_from_audio(voice, 0.0)
    env = duck_envelope(n, intervals, a.duck) if intervals else np.ones(n, np.float32)
    beds *= env[:, None]

    write_wav(os.path.join(a.work, "voice_film.wav"), voice)
    music = np.zeros((n, 2), np.float32)
    music_gain_db = None
    report_gap = None
    if a.music:
        mus = decode(a.music, start=a.music_start, dur=dur)
        L = min(n, len(mus))
        music[:L] = mus[:L]
        fi, fo = int(1.5 * SR), int(3.0 * SR)
        music[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)[:, None]
        music[n - fo:] *= np.linspace(1, 0, fo, dtype=np.float32)[:, None]
        music *= env[:, None]
        tmp_m = os.path.join(a.work, "_music_probe.wav")
        write_wav(tmp_m, music * 0.5)  # probe at -6 dB to keep headroom
        if a.voice and intervals:
            tv, mv = momentary(os.path.join(a.work, "voice_film.wav"))
            tm, mm = momentary(tmp_m)
            k = min(len(tv), len(tm))
            centers = tv[:k] - 0.2
            voiced = np.array([any(s + 0.2 <= t <= e - 0.2 for s, e in intervals) for t in centers])
            ok = voiced & (mv[:k] > -70) & (mm[:k] > -70)
            gap_now = float(np.median(mv[:k][ok] - mm[:k][ok])) if ok.any() else None
            if gap_now is not None:
                music_gain_db = -6.0 + (gap_now - a.under)
        if music_gain_db is None:
            music_gain_db = -24.0
        music *= db2lin(music_gain_db)
        os.remove(tmp_m)
        write_wav(os.path.join(a.work, "music.wav"), music)
        floor_cut_db = 0.0
        if a.voice and intervals:
            # FLOOR: on every spoken frame the music stays at least --floor dB under the voice. Where a swell in the
            # track comes closer, cut the music there only (a smooth extra dip), measure again, repeat.
            tv, mv = momentary(os.path.join(a.work, "voice_film.wav"))
            rate = 200
            m_len = int(np.ceil(n / SR * rate)) + 1
            cut = np.zeros(m_len)  # extra dB cut, 200 per second
            base = music.copy()
            for _ in range(6):
                tm, mm = momentary(os.path.join(a.work, "music.wav"))
                k = min(len(tv), len(tm))
                centers = tv[:k] - 0.2
                voiced = np.array([any(s + 0.2 <= t <= e - 0.2 for s, e in intervals) for t in centers])
                gap = mv[:k] - mm[:k]
                low = spoken_frames(voiced, mv[:k]) & (mm[:k] > -70) & (gap < a.floor + 0.5)
                if not low.any():
                    break
                want = cut.copy()
                for t_end, g in zip(tv[:k][low], gap[low]):  # momentary at t covers the 400 ms before t
                    i0, i1 = int(max(0, (t_end - 0.45) * rate)), int(min(m_len, (t_end + 0.05) * rate))
                    want[i0:i1] = np.maximum(want[i0:i1], cut[i0:i1] + (a.floor + 1.0 - g))
                for j in range(1, m_len):                 # release: give back 6 dB per 300 ms
                    want[j] = max(want[j], want[j - 1] - 6.0 / (0.3 * rate))
                for j in range(m_len - 2, -1, -1):        # attack: dip 6 dB per 80 ms ahead of it
                    want[j] = max(want[j], want[j + 1] - 6.0 / (0.08 * rate))
                cut = want
                g_curve = np.interp(np.linspace(0, m_len - 1, n), np.arange(m_len), db2lin(-cut)).astype(np.float32)
                music = base * g_curve[:, None]
                write_wav(os.path.join(a.work, "music.wav"), music)
            floor_cut_db = round(float(cut.max()), 1)
        if a.voice and intervals:  # verify the gap on the stems
            tv, mv = momentary(os.path.join(a.work, "voice_film.wav"))
            tm, mm = momentary(os.path.join(a.work, "music.wav"))
            k = min(len(tv), len(tm))
            centers = tv[:k] - 0.2
            voiced = np.array([any(s + 0.2 <= t <= e - 0.2 for s, e in intervals) for t in centers])
            ok = spoken_frames(voiced, mv[:k]) & (mm[:k] > -70)
            gaps_v = mv[:k][ok] - mm[:k][ok]
            unv = (~voiced) & (mm[:k] > -70) & (mv[:k] < -50)
            report_gap = {"median_db": round(float(np.median(gaps_v)), 1), "min_db": round(float(gaps_v.min()), 1),
                          "p10_db": round(float(np.percentile(gaps_v, 10)), 1), "floor_db": a.floor,
                          "p90_db": round(float(np.percentile(gaps_v, 90)), 1),
                          "music_between_lines_vs_voice_db": round(float(np.median(mv[:k][ok]) - np.median(mm[:k][unv])), 1) if unv.any() else None}
    write_wav(os.path.join(a.work, "sfx.wav"), sfx + beds)

    mix = voice + sfx + beds + music
    peak = float(np.abs(mix).max()) or 1.0
    if peak > 0.98:
        mix *= 0.98 / peak
    raw_mix = os.path.join(a.work, "mix_raw.wav")
    write_wav(raw_mix, mix)

    # master: two-pass loudnorm in LINEAR mode (one gain for the whole film) to the LUFS and true-peak targets.
    # Linear holds only when the gain fits under the true-peak ceiling: the voice was limited above for that; if an
    # effect still peaks too high, a light mix limiter takes just the excess. LRA target follows the film's own range.
    def measure(path):
        p = run(["ffmpeg", "-nostats", "-i", path, "-af", f"loudnorm=I={a.lufs}:TP={a.tp}:LRA=11:print_format=json", "-f", "null", "-"]).stderr
        return json.loads(p[p.rindex("{"):p.rindex("}") + 1])
    js = measure(raw_mix)
    mix_cut = 0.0
    for _ in range(3):
        over = float(js["input_tp"]) + (a.lufs - float(js["input_i"])) - (a.tp - 0.1)
        if over <= 0:
            break
        before = float(js["input_tp"])
        mix = alimit(mix, a.work, 20 * np.log10(float(np.abs(mix).max()) or 1e-9) - over - 0.3)
        write_wav(raw_mix, mix)
        js = measure(raw_mix)
        mix_cut += before - float(js["input_tp"])
    lra = max(11.0, min(50.0, float(js["input_lra"]) + 1.0))
    af = (f"loudnorm=I={a.lufs}:TP={a.tp}:LRA={lra:g}:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
          f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true:print_format=json")
    mix_path = os.path.join(a.work, "mix.wav")
    p2 = run(["ffmpeg", "-y", "-nostats", "-i", raw_mix, "-af", af + f",aresample={SR}", "-ar", str(SR), "-c:a", "pcm_s16le", mix_path]).stderr
    try:
        mode = json.loads(p2[p2.rindex("{"):p2.rindex("}") + 1]).get("normalization_type", "unknown")
    except ValueError:
        mode = "unknown"
    if mode != "linear":
        print(f"WARN: loudnorm used {mode} mode (expected linear): check the loudness range and peaks in SOUND.md")

    # linear loudnorm can land a tenth off on the EBU R128 meter that QA reads: one more plain gain (still linear)
    # puts it on the target when the peaks allow
    pi = run(["ffmpeg", "-nostats", "-i", mix_path, "-af", "ebur128=metadata=1:peak=true,ametadata=print:key=lavfi.r128.I",
              "-f", "null", "-"]).stderr
    vals = re.findall(r"lavfi\.r128\.I=(-?[\d.]+)", pi)
    tp_now = ebur128(mix_path)["TP"]
    trim_db = round(a.lufs - float(vals[-1]), 2) if vals else 0.0
    if abs(trim_db) >= 0.02 and tp_now is not None and tp_now + trim_db <= a.tp:
        tmp = os.path.join(a.work, "_mix_trim.wav")
        run(["ffmpeg", "-y", "-v", "error", "-i", mix_path, "-af", f"volume={trim_db}dB", "-c:a", "pcm_s16le", tmp])
        os.replace(tmp, mix_path)
    else:
        trim_db = 0.0
    result = {"mix_wav": ebur128(mix_path)}
    result["master"] = {"loudnorm_mode": mode, "voice_limiter": voice_lim, "mix_limiter_cut_db": round(mix_cut, 1),
                        "final_trim_db": trim_db}
    if a.video and a.out:
        run(["ffmpeg", "-y", "-v", "error", "-i", a.video, "-i", mix_path, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
             "-c:a", "aac", "-b:a", "256k", "-ar", str(SR), "-t", f"{dur:.3f}", "-movflags", "+faststart", a.out])
        result["mp4_stereo"] = ebur128(a.out)
        result["mp4_mono"] = ebur128(a.out, mono=True)
    result["voice_vs_music"] = report_gap
    result["music_gain_db"] = round(music_gain_db, 1) if music_gain_db is not None else None
    result["music_floor_cut_max_db"] = floor_cut_db if a.music else None
    result["cues"] = {"total": len(cues), "sounding": len(placed), "merged": merged, "silent": silent,
                      "silent_kinds": missing, "stand_ins": stand_ins, "written": sum(1 for c in cues if c.get("written")),
                      "dropped": [{"t": c["t"], "kind": c["kind"], "desc": c["desc"]} for c in dropped]}

    # ---- report
    used = {}
    for c in placed:
        used.setdefault(c["file"], set()).add(c["kind"])
    lines = ["# Sound pass", "", f"Plan: {os.path.abspath(a.plan)}", f"Output: {os.path.abspath(a.out) if a.out else '(no video given)'}", ""]
    m = result.get("mp4_stereo") or result["mix_wav"]
    lines += ["## Loudness (measured on the " + ("exported MP4" if a.out and a.video else "mix WAV") + ")",
              f"- Integrated: {m['I']} LUFS (target {a.lufs})", f"- True peak: {m['TP']} dBTP (ceiling -1.0)", f"- Loudness range: {m['LRA']} LU"]
    if result.get("mp4_mono"):
        mm_ = result["mp4_mono"]
        lines.append(f"- Mono fold-down: {mm_['I']} LUFS, true peak {mm_['TP']} dBTP")
    ms = result["master"]
    vl = ms["voice_limiter"] or {}
    lines.append(f"- Master: loudnorm {ms['loudnorm_mode']} mode; voice limiter took {vl.get('peak_cut_db', 0.0)} dB off the peaks "
                 f"(peak-to-loudness {vl.get('plr_before_db')} -> {vl.get('plr_after_db')} dB, max {vl.get('max_plr_db')}); "
                 f"mix limiter {ms['mix_limiter_cut_db']} dB; final linear trim {ms['final_trim_db']} dB")
    if report_gap:
        lines += [f"- Music under the voice while it speaks: median {report_gap['median_db']} dB, closest {report_gap['min_db']} dB on a speech frame "
                  f"(400 ms frames within 10 dB of the voice's own level; floor {a.floor}; p10 {report_gap['p10_db']}, p90 {report_gap['p90_db']}; target 20-26)",
                  f"- Extra dips under swells in the track: up to {floor_cut_db} dB",
                  f"- Between lines the music rises by up to {a.duck} dB (ducking)"]
    lines += ["", "## Music", f"- File: {a.music or 'none'} from {a.music_start:.1f} s",
              f"- Source: {a.music_source or 'NOT GIVEN'}", f"- Licence: {a.music_license or 'LICENCE NOT CONFIRMED'}", "",
              "## Cues", "| t (s) | kind | what | sound |", "|---|---|---|---|"]
    for c in cues:
        if c.get("file"):
            snd = os.path.basename(c["file"]) + (f" (stand-in: {c['plays']})" if c.get("plays") else "")
        else:
            snd = f"({c['merged']})" if c.get("merged") else "SILENT"
        lines.append(f"| {c['t']:.2f} | {c['kind']} | {c['desc']} | {snd} |")
    lines += ["", f"## Silent cues: {silent}"]
    lines += [f"- {k}: {v} cue(s) with no file and no fallback. {smap.get(k, {}).get('what', '')}" for k, v in sorted(missing.items())] or ["- none: every cue plays a sound"]
    lines += ["", "## Stand-ins (a kind with no file of its own plays another kind)"]
    lines += [f"- {k} plays {v}: add a real {k} file to replace it" for k, v in sorted(stand_ins.items())] or ["- none"]
    if dropped:
        lines += ["", "## Dropped cues (left out on purpose: --drop or the plan's sfx.drop)"]
        lines += [f"- {c['t']:.2f} s {c['kind']}: {c['desc']}" for c in dropped]
    lines += ["", "## Sounds used and their licences (per file: a stand-in shows the licence of the file it plays)"]
    for fpath, kinds in sorted(used.items()):
        lic = LIC.get(fpath, "UNKNOWN - check before publishing")
        lines.append(f"- {os.path.basename(fpath)} ({', '.join(sorted(kinds))}): {lic} {SRC.get(fpath, '')}".rstrip())
    risky = sorted([c for c in placed if c["kind"] in ("slit", "title", "battle_low", "curtain", "lesson", "storm_wind", "conch", "conch_dark", "bell", "dhol")], key=lambda c: c["t"])[:5]
    lines += ["", "## Check these 5 moments with headphones (Claude cannot listen)"]
    lines += [f"- {c['t']:.2f} s: {c['kind']} ({c['desc']})" for c in risky]
    with open(os.path.join(a.work, "SOUND.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    with open(os.path.join(a.work, "CREDITS.txt"), "w", encoding="utf-8") as f:
        f.write("Sounds in this video\n\n")
        for fpath, kinds in sorted(used.items()):
            f.write(f"{os.path.basename(fpath)}: {LIC.get(fpath, 'UNKNOWN - check before publishing')} {SRC.get(fpath, '')}".rstrip() + "\n")
        f.write(f"\nMusic: {a.music_source or 'not given'} ({a.music_license or 'licence not confirmed'})\n")
    with open(os.path.join(a.work, "loudness.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1)
    print(json.dumps(result, indent=1))
    print("report:", os.path.join(a.work, "SOUND.md"))


if __name__ == "__main__":
    main()
