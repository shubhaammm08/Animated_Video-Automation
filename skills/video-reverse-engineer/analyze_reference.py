"""
Download and reverse-engineer a reference YouTube Short / Reel into:
- style_blueprint.json (scene cuts, avg shot duration, hex color palettes, audio stats)
- keyframes_sheet.png (contact sheet across the video for visual inspection)
"""
import argparse
import json
import os
import re
import subprocess
import numpy as np
from PIL import Image


def run(cmd: list) -> str:
    return subprocess.check_output(cmd, stderr=subprocess.STDOUT, text=True)


def extract_palette(img: Image.Image, k: int = 5) -> list:
    small = img.resize((96, 96), Image.Resampling.BILINEAR).convert("RGB")
    arr = np.asarray(small).reshape(-1, 3)
    # Quantize to 32-step buckets and take top-k distinct frequent colors
    q = (arr // 32) * 32 + 16
    vals, counts = np.unique(q, axis=0, return_counts=True)
    order = np.argsort(-counts)
    return [f"#{vals[i][0]:02x}{vals[i][1]:02x}{vals[i][2]:02x}" for i in order[:k]]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("url", help="YouTube Short / video URL")
    parser.add_argument("out_dir", help="Output directory")
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    mp4 = os.path.join(args.out_dir, "reference.mp4")

    print("Downloading reference video via yt-dlp...")
    subprocess.run([
        "python", "-m", "yt_dlp",
        "-f", "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b",
        "--merge-output-format", "mp4",
        "-o", mp4,
        "--force-overwrites",
        args.url,
    ], check=True)

    probe = json.loads(run([
        "ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate,duration",
        "-of", "json", mp4
    ]))
    vstream = next(s for s in probe["streams"] if s["codec_type"] == "video")
    dur = float(vstream.get("duration", 30.0))

    print("Detecting scene cuts via FFmpeg...")
    log = run([
        "ffmpeg", "-v", "info", "-i", mp4,
        "-vf", "select='gt(scene,0.22)',showinfo",
        "-f", "null", "-"
    ])
    cuts = [0.0]
    for m in re.finditer(r"pts_time:([0-9.]+)", log):
        t = round(float(m.group(1)), 2)
        if t - cuts[-1] >= 0.8:
            cuts.append(t)
    if dur - cuts[-1] >= 0.5:
        cuts.append(round(dur, 2))

    shot_durs = [round(cuts[i + 1] - cuts[i], 2) for i in range(len(cuts) - 1)]
    avg_shot = round(sum(shot_durs) / max(1, len(shot_durs)), 2)

    # Extract up to 8 representative keyframes + color palettes
    sample_times = [round(cuts[i] + 0.35, 2) for i in range(min(8, len(cuts) - 1))]
    if not sample_times:
        sample_times = [round(dur * f, 2) for f in (0.1, 0.3, 0.5, 0.7, 0.9)]

    tw, th = 270, 480
    sheet = Image.new("RGB", (tw * len(sample_times), th), (12, 12, 18))
    shots_info = []
    for idx, ts in enumerate(sample_times):
        tmp = os.path.join(args.out_dir, f"_kf_{idx}.png")
        subprocess.run([
            "ffmpeg", "-y", "-ss", str(ts), "-i", mp4, "-frames:v", "1", tmp
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        im = Image.open(tmp).convert("RGB")
        pal = extract_palette(im)
        shots_info.append({"shot": idx + 1, "timestamp": ts, "palette": pal})
        sheet.paste(im.resize((tw, th), Image.Resampling.LANCZOS), (idx * tw, 0))
        os.remove(tmp)

    sheet_path = os.path.join(args.out_dir, "keyframes_sheet.png")
    sheet.save(sheet_path)

    # Audio loudness stats
    alog = run(["ffmpeg", "-v", "info", "-i", mp4, "-af", "volumedetect", "-f", "null", "-"])
    mean_v = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", alog)
    max_v = re.search(r"max_volume:\s*([-\d.]+)\s*dB", alog)

    blueprint = {
        "url": args.url,
        "duration": round(dur, 2),
        "width": vstream.get("width"),
        "height": vstream.get("height"),
        "cuts": cuts,
        "shot_durations": shot_durs,
        "avg_shot_duration": avg_shot,
        "audio_mean_db": float(mean_v.group(1)) if mean_v else None,
        "audio_max_db": float(max_v.group(1)) if max_v else None,
        "shots": shots_info,
    }
    bp_path = os.path.join(args.out_dir, "style_blueprint.json")
    with open(bp_path, "w", encoding="utf-8") as f:
        json.dump(blueprint, f, indent=2)

    print(f"Blueprint saved: {bp_path} (avg_shot={avg_shot}s, cuts={len(cuts)-1})")
    print(f"Keyframes sheet saved: {sheet_path}")


if __name__ == "__main__":
    main()
