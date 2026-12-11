"""Core animation engine, palette, easing, typography, and background helpers."""
from __future__ import annotations

import math
from pathlib import Path
from typing import Tuple

from PIL import Image, ImageDraw, ImageFilter, ImageFont

WIDTH = 1080
HEIGHT = 1920
FPS = 30

# Palette (matching brief/visual-bible.md)
BG_DEEP = (11, 16, 32)       # #0B1020
BG_MID = (19, 27, 51)        # #131B33
GRID_COLOR = (30, 42, 74)    # #1E2A4A
CYAN = (34, 211, 238)        # #22D3EE
CYAN_DARK = (14, 116, 144)   # #0E7490
GOLD = (251, 191, 36)        # #FBBF24
CORAL = (251, 113, 133)      # #FB7185
VIOLET = (167, 139, 250)     # #A78BFA
TEXT_PRIMARY = (248, 250, 252)  # #F8FAFC
TEXT_MUTED = (148, 163, 184)    # #94A3B8
VISOR_DARK = (15, 23, 42)       # #0F172A
WHITE = (255, 255, 255)

FONT_DIR = Path("C:/Windows/Fonts")


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def ease_out_cubic(t: float) -> float:
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_cubic(t: float) -> float:
    t = clamp(t)
    if t < 0.5:
        return 4.0 * t * t * t
    return 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


def ease_out_back(t: float, s: float = 1.70158) -> float:
    t = clamp(t)
    t1 = t - 1.0
    return 1.0 + (s + 1.0) * (t1 ** 3) + s * (t1 ** 2)


def ease_in_out_sine(t: float) -> float:
    t = clamp(t)
    return -(math.cos(math.pi * t) - 1.0) / 2.0


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    candidates = {
        "bold": FONT_DIR / "segoeuib.ttf",
        "semibold": FONT_DIR / "segoeuisl.ttf",
        "regular": FONT_DIR / "segoeui.ttf",
        "mono": FONT_DIR / "consolab.ttf",
    }
    path = candidates.get(name, FONT_DIR / "segoeui.ttf")
    if path.exists():
        return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def create_base_background(width: int = WIDTH, height: int = HEIGHT) -> Image.Image:
    """Pre-render static midnight-navy gradient + subtle vignette."""
    img = Image.new("RGBA", (width, height), BG_DEEP + (255,))
    draw = ImageDraw.Draw(img)
    for y in range(0, height, 4):
        frac = y / max(1, height - 1)
        # Subtle vertical radial-like blend
        mid_weight = math.sin(frac * math.pi) * 0.85
        r = int(lerp(BG_DEEP[0], BG_MID[0], mid_weight))
        g = int(lerp(BG_DEEP[1], BG_MID[1], mid_weight))
        b = int(lerp(BG_DEEP[2], BG_MID[2], mid_weight))
        draw.rectangle([0, y, width, y + 4], fill=(r, g, b, 255))
    return img


def draw_ambient_grid_and_particles(
    canvas: Image.Image,
    t_global: float,
    accent: Tuple[int, int, int] = CYAN,
) -> None:
    """Draw subtle drifting grid lines and bokeh particles onto RGBA canvas."""
    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    w, h = canvas.size

    # Subtle tech grid
    spacing = 90
    offset_y = int((t_global * 12) % spacing)
    for x in range(0, w, spacing):
        draw.line([(x, 0), (x, h)], fill=GRID_COLOR + (55,), width=1)
    for y in range(-spacing + offset_y, h, spacing):
        draw.line([(0, y), (w, y)], fill=GRID_COLOR + (55,), width=1)

    # Deterministic floating ambient particles
    for i in range(18):
        px = int(((i * 197 + 83) % w + math.sin(t_global * 0.6 + i) * 24) % w)
        py = int(((i * 313 + 140 - t_global * (18 + (i % 4) * 6)) % h))
        rad = 3 + (i % 4) * 2
        alpha = int(35 + 25 * math.sin(t_global * 1.4 + i * 0.9))
        col = accent if i % 3 != 0 else VIOLET
        draw.ellipse([px - rad, py - rad, px + rad, py + rad], fill=col + (alpha,))

    canvas.alpha_composite(overlay)


def draw_glow_circle(
    canvas: Image.Image,
    cx: float,
    cy: float,
    radius: float,
    color: Tuple[int, int, int],
    alpha: int = 120,
    blur: float = 24.0,
) -> None:
    """Composite a soft radial glow circle onto canvas."""
    pad = int(radius + blur * 2 + 4)
    x0 = int(cx - pad)
    y0 = int(cy - pad)
    size = pad * 2
    glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse(
        [pad - radius, pad - radius, pad + radius, pad + radius],
        fill=color + (clamp_byte(alpha),),
    )
    glow = glow.filter(ImageFilter.GaussianBlur(radius=blur))
    canvas.alpha_composite(glow, (x0, y0))


def clamp_byte(v: float) -> int:
    return max(0, min(255, int(v)))


def draw_header_badge(
    canvas: Image.Image,
    badge_text: str,
    title_text: str,
    accent: Tuple[int, int, int],
    enter_t: float = 1.0,
) -> None:
    """Draw step pill badge + kinetic title in the top safe zone (y=190..350)."""
    p = ease_out_back(clamp(enter_t))
    y_offset = int((1.0 - p) * -40)
    alpha = clamp_byte(255 * clamp(enter_t * 1.5))

    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    font_badge = load_font("mono", 28)
    font_title = load_font("bold", 56)

    # Badge pill
    bbox = draw.textbbox((0, 0), badge_text, font=font_badge)
    bw = bbox[2] - bbox[0] + 48
    bh = 52
    bx = (WIDTH - bw) // 2
    by = 195 + y_offset
    draw.rounded_rectangle(
        [bx, by, bx + bw, by + bh],
        radius=26,
        fill=(20, 30, 56, int(alpha * 0.9)),
        outline=accent + (alpha,),
        width=3,
    )
    draw.text(
        (WIDTH // 2, by + bh // 2),
        badge_text,
        font=font_badge,
        fill=accent + (alpha,),
        anchor="mm",
    )

    # Title
    ty = 295 + y_offset
    draw.text(
        (WIDTH // 2 + 2, ty + 3),
        title_text,
        font=font_title,
        fill=(0, 0, 0, int(alpha * 0.45)),
        anchor="mm",
    )
    draw.text(
        (WIDTH // 2, ty),
        title_text,
        font=font_title,
        fill=TEXT_PRIMARY + (alpha,),
        anchor="mm",
    )

    canvas.alpha_composite(overlay)


def draw_caption_bar(
    canvas: Image.Image,
    text: str,
    accent: Tuple[int, int, int] = CYAN,
) -> None:
    """Draw clean, high-contrast burned-in captions in the 9:16 safe zone."""
    if not text.strip():
        return
    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    font = load_font("bold", 42)

    # Word wrap to max ~840px width
    words = text.split()
    lines = []
    current = ""
    for w in words:
        trial = f"{current} {w}".strip()
        bbox = draw.textbbox((0, 0), trial, font=font)
        if bbox[2] - bbox[0] <= 840:
            current = trial
        else:
            if current:
                lines.append(current)
            current = w
    if current:
        lines.append(current)

    line_h = 54
    pad_y = 22
    pad_x = 36
    max_w = 0
    for ln in lines:
        bb = draw.textbbox((0, 0), ln, font=font)
        max_w = max(max_w, bb[2] - bb[0])

    box_w = max_w + pad_x * 2
    box_h = len(lines) * line_h + pad_y * 2
    cx = WIDTH // 2
    cy = 1430  # Safe zone above Shorts/Reels bottom UI
    x0 = cx - box_w // 2
    y0 = cy - box_h // 2

    draw.rounded_rectangle(
        [x0, y0, x0 + box_w, y0 + box_h],
        radius=24,
        fill=(8, 12, 24, 215),
        outline=accent + (110,),
        width=2,
    )

    for idx, ln in enumerate(lines):
        ly = y0 + pad_y + idx * line_h + line_h // 2
        draw.text((cx, ly), ln, font=font, fill=TEXT_PRIMARY + (255,), anchor="mm")

    canvas.alpha_composite(overlay)
