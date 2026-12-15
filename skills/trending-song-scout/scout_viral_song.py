"""
Scout top-viewed YouTube Shorts for a topic via yt-dlp, identify the viral
background track they use (via track/artist metadata or top viral BGM),
and download it as assets/audio/bgm_viral.mp3.
"""
import json
import os
import subprocess
import sys


def scout_and_download(query: str, out_mp3: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(out_mp3)), exist_ok=True)
    cmd = [
        sys.executable, "-m", "yt_dlp",
        f"ytsearch8:{query}",
        "--dump-json", "--flat-playlist", "--no-warnings",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    candidates = []
    for line in res.stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            candidates.append(json.loads(line))
        except json.JSONDecodeError:
            pass

    candidates.sort(key=lambda x: x.get("view_count") or 0, reverse=True)
    print(f"Found {len(candidates)} Shorts for query: {query}")

    chosen_track = None
    for item in candidates[:4]:
        url = item.get("url") or f"https://www.youtube.com/watch?v={item.get('id')}"
        meta_res = subprocess.run(
            [sys.executable, "-m", "yt_dlp", url, "--dump-single-json", "--no-warnings"],
            capture_output=True, text=True,
        )
        if meta_res.returncode != 0 or not meta_res.stdout.strip():
            continue
        meta = json.loads(meta_res.stdout)
        vc = meta.get("view_count") or 0
        trk = meta.get("track")
        art = meta.get("artist")
        print(f"  [{vc:,} views] {meta.get('title', '')[:60]} | track={trk} | artist={art}")
        if trk:
            chosen_track = f"{trk} {art or ''} official audio".strip()
            break

    if not chosen_track:
        chosen_track = "viral instagram reels trending background music tech"
    print(f"Downloading viral track: {chosen_track}")

    out_tmpl = os.path.splitext(out_mp3)[0] + ".%(ext)s"
    if os.path.exists(out_mp3):
        os.remove(out_mp3)

    # Try ytsearch3 with --js-runtimes node so a single 403 never fails the run
    search_res = subprocess.run(
        [sys.executable, "-m", "yt_dlp", "--js-runtimes", "node", f"ytsearch4:{chosen_track}", "--dump-json", "--flat-playlist", "--no-warnings"],
        capture_output=True, text=True,
    )
    dl_ok = False
    for line in search_res.stdout.splitlines():
        if not line.strip():
            continue
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue
        url = entry.get("url") or f"https://www.youtube.com/watch?v={entry.get('id')}"
        dl = subprocess.run(
            [
                sys.executable, "-m", "yt_dlp",
                "--js-runtimes", "node",
                url, "-x", "--audio-format", "mp3", "--max-filesize", "25M",
                "-o", out_tmpl, "--no-playlist",
            ],
        )
        if dl.returncode == 0 and os.path.exists(out_mp3):
            dl_ok = True
            break
    if not dl_ok:
        raise RuntimeError(f"Failed to download any viral track for: {chosen_track}")
    print(f"Saved viral song -> {out_mp3}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python scout_viral_song.py <topic_query> <output_mp3_path>")
        sys.exit(2)
    scout_and_download(sys.argv[1], sys.argv[2])
