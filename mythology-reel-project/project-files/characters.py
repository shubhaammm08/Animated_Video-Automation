"""2D Paper-Cutout Character Rigs: Baal Hanuman & Surya Dev."""
from __future__ import annotations

import math
from typing import Tuple

from PIL import Image, ImageDraw

from paper_engine import (
    CREAM,
    CRIMSON,
    GOLD,
    GOLD_DEEP,
    SAFFRON,
    TEAL,
    WHITE,
    clamp,
    draw_glow,
)


def draw_surya_dev(
    canvas: Image.Image,
    cx: float,
    cy: float,
    radius: float = 135.0,
    t: float = 0.0,
    mood: str = "radiant",
    alpha: float = 1.0,
) -> None:
    """Draw radiant golden Surya Dev disc with rotating paper-cutout sun rays."""
    box = int(radius * 3.6)
    mid = box // 2
    sp = Image.new("RGBA", (box, box), (0, 0, 0, 0))
    d = ImageDraw.Draw(sp)

    draw_glow(sp, mid, mid, radius * 1.15, GOLD, alpha=int(150 * alpha), blur=30)

    # Rotating triangular sun rays
    num_rays = 12
    for i in range(num_rays):
        ang = t * 0.4 + i * (2 * math.pi / num_rays)
        r_in = radius * 0.96
        r_out = radius * 1.38
        a1 = ang - 0.16
        a2 = ang + 0.16
        pts = [
            (mid + math.cos(ang) * r_out, mid + math.sin(ang) * r_out),
            (mid + math.cos(a1) * r_in, mid + math.sin(a1) * r_in),
            (mid + math.cos(a2) * r_in, mid + math.sin(a2) * r_in),
        ]
        d.polygon(pts, fill=SAFFRON + (245,), outline=GOLD + (255,))

    # Drop shadow & main golden disc
    d.ellipse([mid - radius + 6, mid - radius + 8, mid + radius + 6, mid + radius + 8], fill=(0, 0, 0, 80))
    d.ellipse([mid - radius, mid - radius, mid + radius, mid + radius], fill=GOLD + (255,), outline=CREAM + (220,), width=5)
    d.ellipse([mid - radius * 0.82, mid - radius * 0.82, mid + radius * 0.82, mid + radius * 0.82], outline=GOLD_DEEP + (180,), width=3)

    # Expressive face
    ex = radius * 0.30
    ey = -radius * 0.08
    if mood == "surprised":
        for sx in (-ex, ex):
            d.ellipse([mid + sx - 13, mid + ey - 16, mid + sx + 13, mid + ey + 16], fill=(59, 24, 15, 255))
            d.ellipse([mid + sx - 5, mid + ey - 9, mid + sx + 3, mid + ey - 1], fill=WHITE + (230,))
        d.ellipse([mid - 14, mid + radius * 0.22, mid + 14, mid + radius * 0.44], fill=(59, 24, 15, 255))
    else:
        for sx in (-ex, ex):
            d.ellipse([mid + sx - 12, mid + ey - 14, mid + sx + 12, mid + ey + 14], fill=(59, 24, 15, 255))
            d.ellipse([mid + sx - 5, mid + ey - 8, mid + sx + 2, mid + ey - 1], fill=WHITE + (230,))
        d.arc([mid - 28, mid + radius * 0.12, mid + 28, mid + radius * 0.40], 10, 170, fill=(59, 24, 15, 255), width=5)

    # Red tilak
    d.polygon([(mid, mid - radius * 0.46), (mid - 7, mid - radius * 0.26), (mid + 7, mid - radius * 0.26)], fill=CRIMSON + (255,))
    canvas.alpha_composite(sp, (int(cx - mid), int(cy - mid)))


def draw_baal_hanuman(
    canvas: Image.Image,
    cx: float,
    cy: float,
    scale: float = 1.0,
    tilt_deg: float = 0.0,
    emotion: str = "curious",
    cheeks_puffed: bool = False,
    t: float = 0.0,
) -> None:
    """Draw cute 2D paper-cutout Baal Hanuman with golden mukut, tail, and saffron dhoti."""
    box = 560
    mid = box // 2
    sp = Image.new("RGBA", (box, box), (0, 0, 0, 0))
    d = ImageDraw.Draw(sp)

    # Warm divine aura
    draw_glow(sp, mid, mid + 10, 110, GOLD, alpha=70, blur=24)

    # Curly tail behind body
    tail_wave = math.sin(t * 5.0) * 14.0
    d.arc([mid + 45, mid - 20 + tail_wave, mid + 165, mid + 120 + tail_wave], 220, 95, fill=(180, 110, 72, 255), width=14)

    # Drop shadow
    d.ellipse([mid - 72, mid + 122, mid + 72, mid + 146], fill=(0, 0, 0, 95))

    # Saffron dhoti / torso
    d.rounded_rectangle([mid - 58, mid + 20, mid + 58, mid + 122], radius=34, fill=SAFFRON + (255,), outline=GOLD + (230,), width=4)
    # Golden necklace
    d.arc([mid - 42, mid + 14, mid + 42, mid + 52], 10, 170, fill=GOLD + (255,), width=7)

    # Ears
    for ex in (-76, 76):
        d.ellipse([mid + ex - 22, mid - 45, mid + ex + 22, mid - 1], fill=(224, 158, 116, 255), outline=(146, 86, 52, 255), width=3)
        d.ellipse([mid + ex - 10, mid - 33, mid + ex + 10, mid - 13], fill=(244, 188, 152, 255))

    # Head (warm peach-tan paper cutout)
    hx = 78 if cheeks_puffed else 70
    hy = 68 if cheeks_puffed else 66
    d.ellipse([mid - hx, mid - 25 - hy, mid + hx, mid - 25 + hy], fill=(238, 176, 134, 255), outline=(146, 86, 52, 255), width=4)
    # Cute muzzle/chin highlight
    d.ellipse([mid - 48, mid - 18, mid + 48, mid + 34], fill=(249, 206, 174, 255))

    # Golden Mukut (Crown) with Teal jewel
    d.polygon([(mid - 52, mid - 72), (mid + 52, mid - 72), (mid + 38, mid - 118), (mid, mid - 138), (mid - 38, mid - 118)], fill=GOLD + (255,), outline=GOLD_DEEP + (255,), width=4)
    d.ellipse([mid - 11, mid - 108, mid + 11, mid - 86], fill=TEAL + (255,), outline=CREAM + (255,), width=2)

    # Expressive eyes
    ey = mid - 36
    for sx in (-28, 28):
        if emotion == "happy":
            d.arc([mid + sx - 15, ey - 10, mid + sx + 15, ey + 14], 190, 350, fill=(45, 22, 12, 255), width=6)
        else:
            d.ellipse([mid + sx - 13, ey - 15, mid + sx + 13, ey + 15], fill=(45, 22, 12, 255))
            d.ellipse([mid + sx - 5, ey - 9, mid + sx + 3, ey - 1], fill=WHITE + (240,))
            if emotion == "excited":
                # Golden sparkle in eyes
                d.ellipse([mid + sx - 3, ey + 2, mid + sx + 3, ey + 8], fill=GOLD + (255,))

    # Tilak
    d.line([(mid, mid - 62), (mid, mid - 46)], fill=CRIMSON + (255,), width=5)

    # Mouth / Cheeks
    if cheeks_puffed:
        d.ellipse([mid - 58, mid - 8, mid - 26, mid + 24], fill=(244, 152, 132, 210))
        d.ellipse([mid + 26, mid - 8, mid + 58, mid + 24], fill=(244, 152, 132, 210))
        d.line([(mid - 10, mid + 10), (mid + 10, mid + 10)], fill=(90, 42, 22, 255), width=4)
    elif emotion == "excited":
        d.pieslice([mid - 18, mid - 2, mid + 18, mid + 26], 0, 180, fill=(140, 35, 35, 255))
    else:
        d.arc([mid - 18, mid - 4, mid + 18, mid + 20], 10, 170, fill=(90, 42, 22, 255), width=4)

    # Hands
    lh_y = mid + 52 + math.sin(t * 4.0) * 6
    rh_y = mid + (18 if emotion == "excited" else 52) - math.sin(t * 4.0) * 6
    for hx_p, hy_p in ((mid - 74, lh_y), (mid + 74, rh_y)):
        d.ellipse([hx_p - 16, hy_p - 16, hx_p + 16, hy_p + 16], fill=(238, 176, 134, 255), outline=(146, 86, 52, 255), width=3)

    if abs(tilt_deg) > 0.1:
        sp = sp.rotate(tilt_deg, resample=Image.Resampling.BICUBIC, expand=False)
    if abs(scale - 1.0) > 0.01:
        ns = max(16, int(box * scale))
        sp = sp.resize((ns, ns), resample=Image.Resampling.LANCZOS)
    else:
        ns = box

    canvas.alpha_composite(sp, (int(cx - ns // 2), int(cy - ns // 2)))
