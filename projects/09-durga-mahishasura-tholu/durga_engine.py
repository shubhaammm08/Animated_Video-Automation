"""Pure-code Tholu Bommalata perforated leather puppet rigs for Maa Durga, Simha, & Mahishasura."""
from __future__ import annotations

import math
from pathlib import Path
from typing import List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

WIDTH, HEIGHT, FPS = 1080, 1920, 30
LEATHER = (24, 14, 10)
BRASS = (245, 178, 42)
GOLD = (255, 206, 98)
CRIMSON = (185, 28, 28)
TURMERIC = (234, 179, 8)
GREEN = (21, 128, 61)
DURGA_SKIN = (232, 168, 86)
ASURA_SKIN = (58, 64, 92)
CREAM = (255, 248, 225)


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def draw_perfs(d: ImageDraw.ImageDraw, pts: List[Tuple[float, float]], r: int = 3, col: Tuple[int, int, int] = GOLD) -> None:
    for px, py in pts:
        d.ellipse([px - r, py - r, px + r, py + r], fill=col + (235,))


def draw_pin(d: ImageDraw.ImageDraw, x: float, y: float, r: int = 6) -> None:
    d.ellipse([x - r, y - r, x + r, y + r], fill=BRASS + (255,), outline=LEATHER + (255,), width=2)


def draw_top_arch_and_lamps(canvas: Image.Image, t: float) -> None:
    ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rectangle([0, 0, WIDTH, 118], fill=LEATHER + (248,))
    for bx in range(36, WIDTH, 72):
        d.pieslice([bx - 36, 82, bx + 36, 154], 0, 180, fill=CRIMSON + (235,), outline=LEATHER + (255,), width=3)
        draw_perfs(d, [(bx, 118)], r=4)
    for lx in (175, 905):
        sway = math.sin(t * 2.0 + lx) * 8.0
        bx, by = lx + sway, 285
        d.line([(lx, 118), (bx, by)], fill=LEATHER + (235,), width=4)
        d.pieslice([bx - 28, by - 6, bx + 28, by + 30], 0, 180, fill=BRASS + (255,), outline=LEATHER + (255,), width=3)
        fh = 28 + 6 * math.sin(t * 8.5 + lx)
        d.polygon([(bx, by - 6 - fh), (bx - 10, by - 2), (bx + 10, by - 2)], fill=GOLD + (255,))
        d.ellipse([bx - 34, by - 44, bx + 34, by + 18], fill=GOLD + (55,))
    canvas.alpha_composite(ov)


def draw_durga_puppet(canvas: Image.Image, cx: float, cy: float, t: float, speaking: bool = False, scale: float = 1.0) -> None:
    """Draw perforated Tholu Bommalata Maa Durga with 4 arms, Trishul, Chakra, Lotus & Simha."""
    box = 780
    mid = box // 2
    sp = Image.new("RGBA", (box, box), (0, 0, 0, 0))
    d = ImageDraw.Draw(sp)

    # Divine perforated golden mandala behind Maa Durga
    hr = 205 if speaking else 180
    d.ellipse([mid - hr, mid - 70 - hr, mid + hr, mid - 70 + hr], fill=TURMERIC + (75,), outline=GOLD + (230,), width=5)
    draw_perfs(d, [(mid + math.cos(a) * (hr - 22), mid - 70 + math.sin(a) * (hr - 22)) for a in [i * 0.35 for i in range(18)]], r=4)

    # Lion (Simha) behind-left of Maa Durga
    lx, ly = mid - 125, mid + 135
    d.rounded_rectangle([lx - 90, ly - 45, lx + 75, ly + 45], radius=34, fill=TURMERIC + (235,), outline=LEATHER + (255,), width=5)
    d.ellipse([lx - 115, ly - 95, lx - 25, ly - 5], fill=CRIMSON + (230,), outline=LEATHER + (255,), width=5)  # mane
    d.ellipse([lx - 98, ly - 78, lx - 42, ly - 22], fill=GOLD + (245,), outline=LEATHER + (255,), width=4)
    d.ellipse([lx - 82, ly - 60, lx - 68, ly - 48], fill=LEATHER + (255,))

    # Crimson & Gold Sari skirt with punched perforations
    d.polygon([(mid - 58, mid + 15), (mid + 58, mid + 15), (mid + 88, mid + 210), (mid - 88, mid + 210)], fill=CRIMSON + (245,), outline=LEATHER + (255,), width=5)
    d.polygon([(mid - 88, mid + 180), (mid + 88, mid + 180), (mid + 88, mid + 210), (mid - 88, mid + 210)], fill=TURMERIC + (245,), outline=LEATHER + (255,), width=4)
    draw_perfs(d, [(mid - 64 + i * 26, mid + 195) for i in range(6)], r=4, col=LEATHER)

    # Torso & blouse
    d.rounded_rectangle([mid - 48, mid - 85, mid + 48, mid + 20], radius=24, fill=CRIMSON + (245,), outline=LEATHER + (255,), width=5)
    d.arc([mid - 34, mid - 78, mid + 34, mid - 22], 10, 170, fill=GOLD + (245,), width=7)

    # Head & Tall Golden Mukuta Crown
    hy = mid - 142
    d.polygon([(mid - 42, hy - 32), (mid + 42, hy - 32), (mid + 26, hy - 108), (mid, hy - 135), (mid - 26, hy - 108)], fill=TURMERIC + (250,), outline=LEATHER + (255,), width=5)
    draw_perfs(d, [(mid - 22 + i * 15, hy - 48) for i in range(4)], r=3, col=CRIMSON)
    d.ellipse([mid - 44, hy - 44, mid + 44, hy + 44], fill=DURGA_SKIN + (245,), outline=LEATHER + (255,), width=5)
    # Eyes + red bindi
    for ex in (mid - 16, mid + 16):
        d.ellipse([ex - 9, hy - 8, ex + 9, hy + 6], fill=CREAM + (255,), outline=LEATHER + (255,), width=3)
        d.ellipse([ex - 3, hy - 4, ex + 4, hy + 3], fill=LEATHER + (255,))
    d.ellipse([mid - 5, hy - 22, mid + 5, hy - 12], fill=CRIMSON + (255,))

    # 4 Brass-Pin Articulated Arms (Trishul, Chakra, Lotus, Conch)
    sway = math.sin(t * 3.0) * (10.0 if speaking else 4.0)
    arms = [
        ((mid - 42, mid - 65), (mid - 125, mid - 135 + sway), "chakra"),
        ((mid - 44, mid - 40), (mid - 115, mid + 10 - sway * 0.5), "lotus"),
        ((mid + 42, mid - 65), (mid + 128, mid - 125 - sway), "trishul"),
        ((mid + 44, mid - 40), (mid + 118, mid + 12 + sway * 0.5), "conch"),
    ]
    for sh, ha, prop in arms:
        el = ((sh[0] + ha[0]) * 0.5, (sh[1] + ha[1]) * 0.5 + 14)
        d.line([sh, el], fill=DURGA_SKIN + (245,), width=14)
        d.line([el, ha], fill=DURGA_SKIN + (245,), width=12)
        d.ellipse([ha[0] - 11, ha[1] - 11, ha[0] + 11, ha[1] + 11], fill=DURGA_SKIN + (245,), outline=LEATHER + (255,), width=3)
        draw_pin(d, *sh)
        draw_pin(d, *el)
        if prop == "chakra":
            d.ellipse([ha[0] - 28, ha[1] - 28, ha[0] + 28, ha[1] + 28], outline=GOLD + (255,), width=6)
        elif prop == "trishul":
            tx, ty = ha
            d.line([(tx, ty + 230), (tx, ty - 95)], fill=BRASS + (255,), width=8)
            d.arc([tx - 34, ty - 75, tx + 34, ty - 15], 0, 180, fill=GOLD + (255,), width=8)
        elif prop == "lotus":
            d.ellipse([ha[0] - 18, ha[1] - 24, ha[0] + 18, ha[1] + 4], fill=CRIMSON + (235,), outline=GOLD + (255,), width=3)

    ns = int(box * scale)
    sp = sp.resize((ns, ns), Image.Resampling.LANCZOS)
    canvas.alpha_composite(sp, (int(cx - ns // 2), int(cy - ns // 2)))


def draw_mahishasura_puppet(canvas: Image.Image, cx: float, cy: float, t: float, speaking: bool = False, defeated: float = 0.0, scale: float = 0.95) -> None:
    """Draw perforated Tholu Bommalata Mahishasura with buffalo horns & crimson armor."""
    box = 680
    mid = box // 2
    sp = Image.new("RGBA", (box, box), (0, 0, 0, 0))
    d = ImageDraw.Draw(sp)

    # Legs & Crimson Armored Dhoti
    for lx in (mid - 28, mid + 28):
        d.line([(lx, mid + 145), (lx, mid + 225)], fill=ASURA_SKIN + (245,), width=20)
        draw_pin(d, lx, mid + 145)
    d.polygon([(mid - 60, mid + 25), (mid + 60, mid + 25), (mid + 76, mid + 165), (mid - 76, mid + 165)], fill=CRIMSON + (240,), outline=LEATHER + (255,), width=5)
    draw_perfs(d, [(mid - 45 + i * 22, mid + 145) for i in range(5)], r=3, col=GOLD)

    # Broad Torso + Gold Armor Chestplate
    d.rounded_rectangle([mid - 62, mid - 85, mid + 62, mid + 30], radius=26, fill=ASURA_SKIN + (245,), outline=LEATHER + (255,), width=5)
    d.polygon([(mid - 50, mid - 75), (mid + 50, mid - 75), (mid + 34, mid + 10), (mid - 34, mid + 10)], fill=TURMERIC + (210,), outline=LEATHER + (255,), width=4)

    # Head + Curved Buffalo Horns
    hy = mid - 140
    d.arc([mid - 115, hy - 95, mid - 15, hy - 5], 120, 320, fill=LEATHER + (255,), width=16)
    d.arc([mid + 15, hy - 95, mid + 115, hy - 5], 220, 60, fill=LEATHER + (255,), width=16)
    d.ellipse([mid - 48, hy - 46, mid + 48, hy + 46], fill=ASURA_SKIN + (245,), outline=LEATHER + (255,), width=5)
    for ex in (mid - 18, mid + 18):
        d.ellipse([ex - 10, hy - 10, ex + 10, hy + 6], fill=GOLD + (255,), outline=LEATHER + (255,), width=3)
        d.ellipse([ex - 4, hy - 5, ex + 4, hy + 2], fill=CRIMSON + (255,))

    # Sword arm
    sway = math.sin(t * 4.5) * (12.0 if speaking else 4.0)
    sh = (mid - 58, mid - 58)
    el = (mid - 110, mid - 20)
    ha = (mid - 135, mid - 75 + sway)
    d.line([sh, el], fill=ASURA_SKIN + (245,), width=18)
    d.line([el, ha], fill=ASURA_SKIN + (245,), width=15)
    d.line([ha, (ha[0] - 48, ha[1] - 95)], fill=(210, 215, 225, 255), width=10)
    draw_pin(d, *sh)
    draw_pin(d, *el)

    if defeated > 0.1:
        sp = sp.rotate(-18.0 * defeated, resample=Image.Resampling.BICUBIC, expand=False)
    ns = int(box * scale)
    sp = sp.resize((ns, ns), Image.Resampling.LANCZOS)
    canvas.alpha_composite(sp, (int(cx - ns // 2), int(cy - ns // 2)))
