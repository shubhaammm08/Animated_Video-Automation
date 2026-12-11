"""Measure music candidates so the pick is not a guess (Claude cannot listen).

    python -I -X utf8 music_pick.py "D:\\Music\\*.mp3" --min-length 45

For each track: length, loudness (LUFS) and loudness range (LRA), spectral centroid (brightness),
onset rate (hits per second = busyness), and how much the level swings over time.
A calm bed under a voice wants: low onset rate, low-ish centroid, small level swings, and a length longer
than the film. "Epic-leaning" shows as a higher LRA with a slow build. The table is a SHORTLIST for the
user's ears, never the final word.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

import numpy as np

SR = 22050


def loudness(path):
    p = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    tail = p.stderr[-1500:]
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", tail)
    lra = re.search(r"LRA:\s+([\d.]+) LU", tail)
    return (float(i.group(1)) if i else None), (float(lra.group(1)) if lra else None)


def analyse(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    dur = len(x) / SR
    n, hop = 2048, 512
    frames = np.lib.stride_tricks.sliding_window_view(x, n)[::hop] * np.hanning(n)
    mag = np.abs(np.fft.rfft(frames, axis=1))
    freqs = np.fft.rfftfreq(n, 1 / SR)
    energy = mag.sum(axis=1) + 1e-9
    centroid = float(np.median((mag * freqs).sum(axis=1) / energy))
    flux = np.maximum(0, np.diff(np.log1p(mag), axis=0)).sum(axis=1)
    thr = np.median(flux) + 2.5 * np.std(flux)
    peaks = np.where((flux[1:-1] > thr) & (flux[1:-1] >= flux[:-2]) & (flux[1:-1] >= flux[2:]))[0]
    onset_rate = len(peaks) / dur
    rms = np.sqrt((frames ** 2).mean(axis=1)) + 1e-9
    db = 20 * np.log10(rms)
    sec = int(SR / hop)
    per_s = np.array([db[i:i + sec].mean() for i in range(0, len(db) - sec, sec)])
    swing = float(np.percentile(per_s, 90) - np.percentile(per_s, 10)) if len(per_s) > 3 else 0.0
    first_half, second_half = per_s[:len(per_s) // 2].mean(), per_s[len(per_s) // 2:].mean()
    return dur, centroid, onset_rate, swing, float(second_half - first_half)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("patterns", nargs="+")
    ap.add_argument("--min-length", type=float, default=0.0, help="film length in seconds; shorter tracks are marked")
    ap.add_argument("--json")
    a = ap.parse_args()
    files = sorted({f for p in a.patterns for f in glob.glob(p)})
    if not files:
        sys.exit("no files")
    rows = []
    for f in files:
        lufs, lra = loudness(f)
        dur, cen, ons, swing, build = analyse(f)
        calm = ons * 10 + cen / 400 + swing / 2  # lower = calmer (a rough ranking only)
        rows.append(dict(file=os.path.basename(f), path=f, length=round(dur, 1), lufs=lufs, lra=lra, centroid_hz=round(cen),
                         onsets_per_s=round(ons, 2), swing_db=round(swing, 1), build_db=round(build, 1), calm_score=round(calm, 2),
                         long_enough=dur >= a.min_length))
    rows.sort(key=lambda r: r["calm_score"])
    print(f"{'track':42} {'len':>6} {'LUFS':>6} {'LRA':>5} {'cent':>6} {'ons/s':>6} {'swing':>6} {'build':>6} {'calm':>6}")
    for r in rows:
        flag = "" if r["long_enough"] else "  (shorter than the film)"
        print(f"{r['file'][:42]:42} {r['length']:6.1f} {r['lufs'] if r['lufs'] is not None else 0:6.1f} {r['lra'] or 0:5.1f} "
              f"{r['centroid_hz']:6d} {r['onsets_per_s']:6.2f} {r['swing_db']:6.1f} {r['build_db']:6.1f} {r['calm_score']:6.2f}{flag}")
    print("\ncalm = onsets x10 + centroid/400 + swing/2 (lower is calmer). build > 0 = the second half is louder (epic lift).")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(rows, fh, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
