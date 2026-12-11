"""2D Paper-Cutout / Felt-Textured animation engine, captions, and mythological environment helpers."""
from __future__ import annotations

import math
from pathlib import Path
from typing import List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

WIDTH = 1080
HEIGHT = 1920
FPS = 30

INDIGO_DEEP = (18, 16, 38)
PLUM_DAWN = (59, 24, 55)
GOLD = (251, 191, 36)
GOLD_DEEP = (217, 119, 6)
SAFFRON = (234, 88, 12)
TEAL = (13, 148, 136)
CRIMSON = (153, 27, 27)
CREAM = (255, 251, 235)
WHITE = (255, 255, 255)

FONT_DIR = Path("C:/Windows/Fonts")


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def clamp_byte(v: float) -> int:
    return max(0, min(255, int(v)))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def ease_out_cubic(t: float) -> float:
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_out_back(t: float, s: float = 1.70158) -> float:
    t = clamp(t)
    t1 = t - 1.0
    return 1.0 + (s + 1.0) * (t1 ** 3) + s * (t1 ** 2)


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    candidates = {
        "bold": FONT_DIR / "segoeuib.ttf",
        "semibold": FONT_DIR / "segoeuisl.ttf",
        "regular": FONT_DIR / "segoeui.ttf",
    }
    path = candidates.get(name, FONT_DIR / "segoeuib.ttf")
    if path.exists():
        return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def create_felt_grain_overlay(width: int = WIDTH, height: int = HEIGHT) -> Image.Image:
    """Create a subtle paper/felt grain texture overlay once and reuse every frame."""
    rng = np.random.default_rng(108)
    noise = rng.integers(-14, 15, size=(height // 2, width // 2), dtype=np.int16)
    base = np.zeros((height // 2, width // 2, 4), dtype=np.uint8)
    base[..., 0] = np.clip(128 + noise, 0, 255).astype(np.uint8)
    base[..., 1] = np.clip(128 + noise, 0, 255).astype(np.uint8)
    base[..., 2] = np.clip(128 + noise, 0, 255).astype(np.uint8)
    base[..., 3] = 28  # subtle tactile grain
    img = Image.fromarray(base, mode="RGBA")
    return img.resize((width, height), Image.Resampling.NEAREST)


def draw_sky_gradient(
    width: int = WIDTH,
    height: int = HEIGHT,
    top_col: Tuple[int, int, int] = INDIGO_DEEP,
    bot_col: Tuple[int, int, int] = PLUM_DAWN,
) -> Image.Image:
    img = Image.new("RGBA", (width, height), top_col + (255,))
    d = ImageDraw.Draw(img)
    for y in range(0, height, 6):
        f = y / max(1, height - 1)
        r = int(lerp(top_col[0], bot_col[0], f))
        g = int(lerp(top_col[1], bot_col[1], f))
        b = int(lerp(top_col[2], bot_col[2], f))
        d.rectangle([0, y, width, y + 6], fill=(r, g, b, 255))
    return img


def draw_glow(
    canvas: Image.Image,
    cx: float,
    cy: float,
    radius: float,
    color: Tuple[int, int, int],
    alpha: int = 120,
    blur: float = 28.0,
) -> None:
    pad = int(radius + blur * 2 + 4)
    glow = Image.new("RGBA", (pad * 2, pad * 2), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse(
        [pad - radius, pad - radius, pad + radius, pad + radius],
        fill=color + (clamp_byte(alpha),),
    )
    glow = glow.filter(ImageFilter.GaussianBlur(radius=blur))
    canvas.alpha_composite(glow, (int(cx - pad), int(cy - pad)))


def draw_palace_silhouette(
    canvas: Image.Image,
    offset_x: float = 0.0,
    offset_y: float = 0.0,
    gold_lit: float = 1.0,
) -> None:
    """Draw a layered paper-cutout temple/palace silhouette with golden domes & diyas."""
    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    base_y = 1480 + offset_y
    wall_col = (
        int(lerp(28, 86, gold_lit)),
        int(lerp(24, 58, gold_lit)),
        int(lerp(56, 36, gold_lit)),
        255,
    )
    dome_col = (
        int(lerp(42, 217, gold_lit)),
        int(lerp(36, 155, gold_lit)),
        int(lerp(78, 38, gold_lit)),
        255,
    )

    # Distant domes
    towers = [
        (230 + offset_x, base_y - 240, 150, 240),
        (540 + offset_x, base_y - 360, 220, 360),
        (850 + offset_x, base_y - 260, 160, 260),
    ]
    for tx, ty, tw, th in towers:
        # Shadow
        d.rectangle([tx - tw // 2 + 8, ty + 8, tx + tw // 2 + 8, base_y + 100], fill=(0, 0, 0, 75))
        # Spire/dome
        d.polygon([(tx, ty - 110), (tx - tw // 2, ty + 20), (tx + tw // 2, ty + 20)], fill=dome_col)
        # Body
        d.rectangle([tx - tw // 2, ty + 20, tx + tw // 2, base_y + 120], fill=wall_col, outline=GOLD + (110,), width=2)
        # Arch window
        d.pieslice([tx - 28, ty + 70, tx + 28, ty + 140], 180, 360, fill=GOLD + (clamp_byte(200 * gold_lit + 30),))
        d.rectangle([tx - 28, ty + 105, tx + 28, ty + 170], fill=GOLD + (clamp_byte(200 * gold_lit + 30),))

    # Foreground courtyard floor
    d.rectangle([0, base_y + 30, WIDTH, HEIGHT], fill=(48, 22, 42, 255))
    d.line([(0, base_y + 30), (WIDTH, base_y + 30)], fill=GOLD + (160,), width=4)
    canvas.alpha_composite(overlay)


def draw_diya_row(canvas: Image.Image, t: float, y: float = 1525.0) -> None:
    """Draw flickering temple diyas along the foreground."""
    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for i, dx in enumerate(range(140, 1000, 180)):
        flick = 0.85 + 0.15 * math.sin(t * 11.0 + i * 2.3)
        draw_glow(overlay, dx, y - 16, 26 * flick, GOLD, alpha=110, blur=14)
        # Clay bowl
        d.pieslice([dx - 24, y - 10, dx + 24, y + 18], 0, 180, fill=SAFFRON + (255,), outline=GOLD + (200,), width=2)
        # Flame
        fh = 26 * flick
        d.polygon([(dx, y - 12 - fh), (dx - 8, y - 8), (dx + 8, y - 8)], fill=GOLD + (255,))
    canvas.alpha_composite(overlay)


def draw_callout_badge(
    canvas: Image.Image,
    text: str,
    cx: float,
    cy: float,
    bg_col: Tuple[int, int, int] = TEAL,
    enter_t: float = 1.0,
) -> None:
    """Draw a bordered callout label badge (like DAKSHIN DISHA / NAAG RAJKUMARI)."""
    p = ease_out_back(clamp(enter_t))
    if p <= 0.02:
        return
    a = clamp_byte(255 * clamp(enter_t * 2))
    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    font = load_font("bold", 34)
    bb = draw_bbox = d.textbbox((0, 0), text, font=font)
    bw = int((bb[2] - bb[0] + 56) * p)
    bh = int(60 * p)
    x0, y0 = int(cx - bw // 2), int(cy - bh // 2)
    d.rounded_rectangle([x0 + 4, y0 + 6, x0 + bw + 4, y0 + bh + 6], radius=18, fill=(0, 0, 0, int(a * 0.45)))
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=18, fill=bg_col + (a,), outline=GOLD + (a,), width=4)
    if p > 0.5:
        d.text((cx, cy), text, font=font, fill=CREAM + (a,), anchor="mm")
    canvas.alpha_composite(overlay)


def draw_word_captions(canvas: Image.Image, words: List[dict], t_global: float) -> None:
    """Draw 2-4 word Hinglish captions with the currently spoken word highlighted in Gold."""
    if not words:
        return
    # Group into 3-word chunks
    chunk_size = 3
    chunks = [words[i : i + chunk_size] for i in range(0, len(words), chunk_size)]
    active_chunk = None
    for ch in chunks:
        if ch[0]["start"] - 0.08 <= t_global <= ch[-1]["end"] + 0.18:
            active_chunk = ch
            break
    if not active_chunk:
        return

    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    font = load_font("bold", 54)

    # Measure total width of chunk
    spaces = "   "
    widths = []
    for item in active_chunk:
        bb = d.textbbox((0, 0), item["word"], font=font)
        widths.append(bb[2] - bb[0])
    sp_bb = d.textbbox((0, 0), spaces, font=font)
    sp_w = sp_bb[2] - sp_bb[0]
    total_w = sum(widths) + sp_w * (len(active_chunk) - 1)

    x_cursor = (WIDTH - total_w) / 2.0
    cy = 1320.0

    for idx, item in enumerate(active_chunk):
        is_active = item["start"] - 0.04 <= t_global <= item["end"] + 0.06
        col = GOLD if is_active else WHITE
        # Crisp dark outline/shadow for readability over any background
        for ox, oy in [(-3, -3), (3, -3), (-3, 3), (3, 3), (0, 4)]:
            d.text((x_cursor + ox, cy + oy), item["word"], font=font, fill=(10, 8, 22, 235), anchor="lm")
        d.text((x_cursor, cy), item["word"], font=font, fill=col + (255,), anchor="lm")
        x_cursor += widths[idx] + sp_w

    canvas.alpha_composite(overlay)
