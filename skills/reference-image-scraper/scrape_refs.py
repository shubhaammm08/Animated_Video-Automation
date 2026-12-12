"""
Free, zero-API-key reference image scraper using Wikimedia Commons API
(with fallback to Openverse API) to gather real visual guidance for characters
and backgrounds before generating video assets.
"""
import argparse
import os
import urllib.parse
import urllib.request
import json
from PIL import Image


HEADERS = {"User-Agent": "AnimatedVideoAutomation/1.0 (https://github.com/shubhaammm08/Animated_Video-Automation)"}


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def search_wikimedia(query: str, limit: int) -> list:
    q = urllib.parse.quote(query)
    url = (
        f"https://commons.wikimedia.org/w/api.php?action=query&generator=search"
        f"&gsrsearch={q}%20filetype:bitmap&gsrnamespace=6&gsrlimit={limit * 3}"
        f"&prop=imageinfo&iiprop=url|mime&iiurlwidth=800&format=json"
    )
    data = fetch_json(url)
    pages = data.get("query", {}).get("pages", {})
    urls = []
    for p in pages.values():
        info = (p.get("imageinfo") or [{}])[0]
        mime = info.get("mime", "")
        if mime in ("image/jpeg", "image/png"):
            u = info.get("thumburl") or info.get("url")
            if u:
                urls.append(u)
        if len(urls) >= limit:
            break
    return urls


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("query", help="Search query for reference images")
    parser.add_argument("out_dir", help="Directory to save downloaded references")
    parser.add_argument("--limit", type=int, default=3)
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    urls = search_wikimedia(args.query, args.limit)
    saved = []
    for i, url in enumerate(urls, 1):
        ext = ".png" if url.lower().endswith(".png") else ".jpg"
        out_path = os.path.join(args.out_dir, f"ref_{i:02d}{ext}")
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=20) as resp:
                with open(out_path, "wb") as f:
                    f.write(resp.read())
            im = Image.open(out_path).convert("RGB")
            im.save(out_path)
            saved.append(out_path)
            print(f"Saved {out_path} ({im.size})")
        except Exception as exc:
            print(f"Skipped {url}: {exc}")

    if saved:
        tw, th = 320, 320
        sheet = Image.new("RGB", (tw * len(saved), th), (18, 18, 22))
        for idx, p in enumerate(saved):
            im = Image.open(p).convert("RGB")
            im.thumbnail((tw, th), Image.Resampling.LANCZOS)
            ox = idx * tw + (tw - im.width) // 2
            oy = (th - im.height) // 2
            sheet.paste(im, (ox, oy))
        sheet_path = os.path.join(args.out_dir, "refs_sheet.png")
        sheet.save(sheet_path)
        print("Contact sheet:", sheet_path)


if __name__ == "__main__":
    main()
