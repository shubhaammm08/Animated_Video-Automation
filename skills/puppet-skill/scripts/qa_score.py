"""Final QA score of the exported MP4 against our ranges (references/look_rules.md).

    python -I -X utf8 qa_score.py final.mp4 --plan plan.json [--sound sound/loudness.json] [--json qa.json]

Checks (PASS / WARN / FAIL), all measured on the MP4 itself:
  format      size 1080x1920 or 1920x1080, 30 fps, length = plan duration (+-0.15 s), has an audio track
  loudness    integrated -14 LUFS (+-1), true peak <= -1.0 dBTP, mono fold-down within 1.5 LU of stereo
  voice/music music 20-26 dB under the voice while it speaks, and never closer than 20 dB on any speech frame
  cues        every planned sound cue plays a sound (FAIL if any is silent); stand-ins are a WARN
              (both from the sound pass's loudness.json)
  picture     mean brightness in the lit-stage range, corners darker than the centre (vignette),
              no black stretch over 0.5 s outside the curtains, no frozen picture over 7 s
  pacing      picture changes per minute (scene cuts measured by ffmpeg) against the plan
Score = PASS 1, WARN 0.5, FAIL 0, as a percentage. Any FAIL means fix before handing over.
"""
import argparse
import json
import re
import subprocess
import sys

import numpy as np

RANGES = {
    "lufs": (-15.0, -13.0), "tp_max": -1.0, "mono_diff": 1.5, "under": (20.0, 26.0),
    "luma": (38.0, 105.0),          # mean 8-bit luma of the frame: a lit stage in a dark room
    "corner_ratio_max": 0.80,       # corner luma / centre luma (lower = stronger vignette)
    "black_max": 0.5, "freeze_max": 7.0,
}


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def probe(path):
    p = run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration", "-of", "json", path])
    return json.loads(p.stdout)


def ebur(path, mono=False):
    cmd = ["ffmpeg", "-nostats", "-i", path] + (["-ac", "1"] if mono else []) + ["-af", "ebur128=peak=true", "-f", "null", "-"]
    tail = run(cmd).stderr[-1800:]
    g = lambda pat: (float(m.group(1)) if (m := re.search(pat, tail)) else None)
    return g(r"I:\s+(-?[\d.]+) LUFS"), g(r"Peak:\s+(-?[\d.]+) dBFS"), g(r"LRA:\s+([\d.]+) LU")


def frames_gray(path, w=108, h=192, fps=2):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={fps},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                       capture_output=True)
    a = np.frombuffer(p.stdout, dtype=np.uint8)
    return a.reshape(-1, h, w).astype(np.float32) if len(a) >= w * h else np.zeros((0, h, w), np.float32)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mp4")
    ap.add_argument("--plan")
    ap.add_argument("--sound", help="loudness.json written by sfx_cues.py")
    ap.add_argument("--json")
    a = ap.parse_args()
    res = []

    def add(level, name, msg):
        res.append({"level": level, "check": name, "detail": msg})

    plan = json.load(open(a.plan, encoding="utf-8")) if a.plan else None
    info = probe(a.mp4)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    au = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    dur = float(info["format"]["duration"])
    if v:
        size = f"{v['width']}x{v['height']}"
        num, den = map(int, v["r_frame_rate"].split("/"))
        fps = num / den
        add("PASS" if size in ("1080x1920", "1920x1080") else "FAIL", "size", size)
        add("PASS" if abs(fps - 30) < 0.01 else "WARN", "fps", f"{fps:.2f}")
    else:
        add("FAIL", "video", "no video stream")
    add("PASS" if au else "FAIL", "audio", "audio track present" if au else "no audio track")
    if plan:
        d = abs(dur - float(plan["duration"]))
        add("PASS" if d <= 0.15 else "FAIL", "length", f"{dur:.2f} s (plan {plan['duration']} s)")

    if au:
        i, tp, lra = ebur(a.mp4)
        im, tpm, _ = ebur(a.mp4, mono=True)
        lo, hi = RANGES["lufs"]
        add("PASS" if i is not None and lo <= i <= hi else "FAIL", "loudness", f"{i} LUFS (target -14, range {lo} to {hi}); LRA {lra} LU")
        add("PASS" if tp is not None and tp <= RANGES["tp_max"] else "FAIL", "true peak", f"{tp} dBTP (ceiling {RANGES['tp_max']})")
        if im is not None and i is not None:
            add("PASS" if abs(im - i) <= RANGES["mono_diff"] else "WARN", "mono", f"mono {im} LUFS, true peak {tpm} dBTP")
    if a.sound:
        with open(a.sound, encoding="utf-8") as f:
            snd = json.load(f)
        s = snd.get("voice_vs_music")
        if s:
            lo, hi = RANGES["under"]
            add("PASS" if lo <= s["median_db"] <= hi else "WARN", "music under voice", f"median {s['median_db']} dB while speaking (range {lo}-{hi})")
            if s.get("min_db") is not None:  # every spoken frame, not just the median
                add("PASS" if s["min_db"] >= lo else "FAIL", "music floor",
                    f"closest {s['min_db']} dB under the voice on any speech frame (400 ms frames within 10 dB of the voice's own level; must be >= {lo})")
        cq = snd.get("cues")
        if cq is None:
            add("WARN", "cues", "loudness.json has no cue count (run the current sfx_cues.py)")
        else:
            add("PASS" if cq["silent"] == 0 else "FAIL", "silent cues",
                f"{cq['silent']} of {cq['total']} planned cues have no sound"
                + (" (" + ", ".join(f"{k} x{v}" for k, v in sorted(cq["silent_kinds"].items())) + ")" if cq["silent"] else ""))
            si = cq.get("stand_ins") or {}
            add("PASS" if not si else "WARN", "stand-in sounds",
                "every kind plays its own file" if not si else "no file of their own yet: " + ", ".join(f"{k} plays {v}" for k, v in sorted(si.items())))

    fr = frames_gray(a.mp4)
    if len(fr):
        h, w = fr.shape[1:]
        cur_s = float(plan["end"].get("curtain_s", 2.6)) if plan else 2.6
        t = np.arange(len(fr)) / 2.0
        body = fr[(t > 1.2) & (t < dur - cur_s)] if len(fr) > 8 else fr
        luma = float(body.mean())
        lo, hi = RANGES["luma"]
        add("PASS" if lo <= luma <= hi else "WARN", "brightness", f"mean luma {luma:.1f} (range {lo}-{hi})")
        cy, cx = slice(int(h * .35), int(h * .65)), slice(int(w * .3), int(w * .7))
        ch, cw = int(h * .12), int(w * .15)
        corners = np.concatenate([body[:, :ch, :cw].ravel(), body[:, :ch, -cw:].ravel(), body[:, -ch:, :cw].ravel(), body[:, -ch:, -cw:].ravel()])
        ratio = float(corners.mean() / max(1.0, body[:, cy, cx].mean()))
        add("PASS" if ratio <= RANGES["corner_ratio_max"] else "WARN", "vignette", f"corners at {ratio:.2f} of the centre (want <= {RANGES['corner_ratio_max']})")

    bl = run(["ffmpeg", "-nostats", "-i", a.mp4, "-vf", "blackdetect=d=0.2:pic_th=0.96", "-an", "-f", "null", "-"]).stderr
    blacks = [(float(m.group(1)), float(m.group(2))) for m in re.finditer(r"black_start:([\d.]+) black_end:([\d.]+)", bl)]
    inner = [(s, e) for s, e in blacks if min(e, dur - 3.0) - max(s, 1.0) > RANGES["black_max"]]  # curtains excluded
    add("PASS" if not inner else "FAIL", "black frames", "none inside the film" if not inner else f"{inner}")
    fz = run(["ffmpeg", "-nostats", "-i", a.mp4, "-vf", f"freezedetect=n=0.002:d={RANGES['freeze_max']}", "-an", "-f", "null", "-"]).stderr
    freezes = re.findall(r"freeze_start: ([\d.]+)", fz)
    add("PASS" if not freezes else "FAIL", "frozen picture", "no still stretch over 7 s" if not freezes else f"frozen from {freezes} s")
    # The proscenium (curtain top, side drapes, stage floor, caption band) stays put on every shot, so the scene metric
    # is taken on the stage area only (middle 70 % wide, 12-62 % high): there a hard cut scores 0.10-0.30 in both
    # 9:16 and 16:9 against a ~0.001 floor, so 0.08 catches every cut. Dissolves and the slit are gradual and are
    # not expected to register; a lightning flash may add a change.
    sc = run(["ffmpeg", "-nostats", "-i", a.mp4, "-vf", "crop=iw*0.7:ih*0.5:iw*0.15:ih*0.12,scale=240:-2,select='gt(scene,0.08)',showinfo",
              "-an", "-f", "null", "-"]).stderr
    found = [float(t) for t in re.findall(r"pts_time:([\d.]+)", sc)]
    if plan:
        shots = plan["shots"]
        planned_cuts = [float(s["start"]) for s in shots[1:] if s.get("transition_in", "cut") == "cut"]
        hit = sum(any(abs(f - c) <= 0.12 for f in found) for c in planned_cuts)
        joins_per_min = (len(shots) - 1) / dur * 60 if dur else 0
        ok = (hit >= 0.8 * len(planned_cuts)) and joins_per_min >= 8
        add("PASS" if ok else "WARN", "pacing",
            f"{hit}/{len(planned_cuts)} planned cuts found in the picture; {len(shots) - 1} joins = {joins_per_min:.0f} per minute")
    else:
        per_min = len(found) / dur * 60 if dur else 0
        add("PASS" if per_min >= 8 else "WARN", "pacing", f"{len(found)} hard cuts detected ({per_min:.0f} per minute)")

    pts = {"PASS": 1.0, "WARN": 0.5, "FAIL": 0.0}
    score = round(100 * sum(pts[r["level"]] for r in res) / len(res))
    for r in res:
        print(f"{r['level']:4}  {r['check']:18} {r['detail']}")
    fails = sum(r["level"] == "FAIL" for r in res)
    print(f"\nQA SCORE {score}/100, {fails} FAIL")
    if a.json:
        json.dump({"score": score, "checks": res}, open(a.json, "w", encoding="utf-8"), indent=1)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
