"""Slice and cleanly remove textured parchment background from uploaded Tholu Bommalata sheet."""
from __future__ import annotations

from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

SRC = Path(r"C:\Users\admin\.gemini\antigravity\brain\e687d284-1718-478b-b3b6-45621b8e7ee5\.user_uploaded\media_1796983882719_047d5564.jpg")
OUT_DIR = Path(r"c:\Users\admin\Desktop\Video\bhikshatana-hindi-reel\assets\sprites")

BOXES = {
    "shiva": (8, 4, 244, 420),
    "lead_sage": (250, 35, 428, 422),
    "sage_green": (420, 48, 544, 422),
    "sage_orange": (544, 52, 655, 422),
    "sage_red": (655, 50, 770, 422),
    "forest_tree_deer": (774, 4, 1008, 424),
    "ashram": (2, 464, 254, 636),
    "tree_bush": (258, 474, 404, 636),
    "yagya_kund": (402, 492, 536, 636),
    "kalash": (534, 514, 622, 636),
    "trishul": (634, 474, 694, 632),
    "damaru": (706, 474, 780, 560),
    "bowl": (680, 565, 755, 622),
    "mountains": (818, 474, 1018, 636),
}


def cutout_parchment(crop: Image.Image, bg_ref: np.ndarray, clean_interior: bool = False) -> Image.Image:
    rgb = np.array(crop.convert("RGB"), dtype=np.float32)
    h, w, _ = rgb.shape
    dist = np.linalg.norm(rgb - bg_ref[None, None, :], axis=2)
    bright = rgb.mean(axis=2) > 186
    low_sat = (rgb.max(axis=2) - rgb.min(axis=2)) < 75
    is_bg = (dist < 65.0) | (bright & low_sat)

    visited = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if is_bg[y, x] and not visited[y, x]:
                visited[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if is_bg[y, x] and not visited[y, x]:
                visited[y, x] = True
                q.append((y, x))

    while q:
        cy, cx = q.popleft()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_bg[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    if clean_interior:
        # Remove enclosed cream parchment pockets without touching white beards/eyes (y < 140 on sages)
        interior_mask = is_bg.copy()
        if h > 160:
            interior_mask[:145, :] = False
        visited = visited | interior_mask

    alpha = np.where(visited, 0, 255).astype(np.uint8)
    alpha_img = Image.fromarray(alpha, mode="L").filter(ImageFilter.GaussianBlur(radius=0.5))
    rgba = crop.convert("RGBA")
    rgba.putalpha(alpha_img)
    return rgba


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    sheet = Image.open(SRC).convert("RGB")
    bg_ref = np.median(np.array(sheet.crop((0, 0, 24, 24)), dtype=np.float32), axis=(0, 1))
    print("Parchment bg_ref:", bg_ref)

    thumbs = []
    for name, box in BOXES.items():
        sp = cutout_parchment(sheet.crop(box), bg_ref, clean_interior=(name in ("lead_sage", "damaru", "shiva")))
        bbox = sp.getbbox()
        if bbox:
            sp = sp.crop(bbox)
        sp.save(OUT_DIR / f"{name}.png")
        thumbs.append((name, sp))

    check = Image.new("RGBA", (1400, 760), (28, 16, 10, 255))
    for i, (name, sp) in enumerate(thumbs):
        r, c = i // 7, i % 7
        s = sp.copy()
        s.thumbnail((170, 320), Image.Resampling.LANCZOS)
        check.alpha_composite(s, (20 + c * 195, 20 + r * 370))
    check.save(OUT_DIR.parent / "sprites_check.png")
    print("Updated sprites_check.png")


if __name__ == "__main__":
    main()
