"""2D rigged character 'Nia' (Neural Bot) with expressions, squash/stretch, and follow-through."""
from __future__ import annotations

import math
from typing import Tuple

from PIL import Image, ImageDraw

from engine import (
    CYAN,
    CYAN_DARK,
    CORAL,
    GOLD,
    VISOR_DARK,
    WHITE,
    clamp,
    clamp_byte,
    draw_glow_circle,
)


def draw_nia(
    canvas: Image.Image,
    cx: float,
    cy: float,
    scale: float = 1.0,
    squash_x: float = 1.0,
    squash_y: float = 1.0,
    tilt_deg: float = 0.0,
    emotion: str = "curious",
    eye_look: Tuple[float, float] = (0.0, 0.0),
    blink: float = 0.0,
    antenna_color: Tuple[int, int, int] = CYAN,
    antenna_lag_x: float = 0.0,
    left_hand: Tuple[float, float] = (-118.0, 22.0),
    right_hand: Tuple[float, float] = (118.0, 22.0),
) -> None:
    """Render Nia at (cx, cy) onto an RGBA canvas with squash/stretch and rotation."""
    # Draw onto a local supersampled sprite (520x520) then rotate & composite
    box = 520
    mid = box // 2
    sprite = Image.new("RGBA", (box, box), (0, 0, 0, 0))
    d = ImageDraw.Draw(sprite)

    # Soft aura behind Nia
    draw_glow_circle(sprite, mid, mid + 10, 95, antenna_color, alpha=65, blur=28)

    # Drop shadow beneath body
    d.ellipse([mid - 75, mid + 115, mid + 75, mid + 142], fill=(0, 0, 0, 95))

    # Spring antenna (with follow-through lag)
    ant_base = (mid, mid - 92)
    ant_tip = (mid + antenna_lag_x, mid - 148)
    d.line([ant_base, ant_tip], fill=(148, 163, 184, 255), width=7)
    draw_glow_circle(sprite, ant_tip[0], ant_tip[1], 18, antenna_color, alpha=140, blur=10)
    d.ellipse(
        [ant_tip[0] - 13, ant_tip[1] - 13, ant_tip[0] + 13, ant_tip[1] + 13],
        fill=antenna_color + (255,),
        outline=WHITE + (220,),
        width=3,
    )

    # Torso / Head unified rounded pill
    bw = int(96 * squash_x)
    bh = int(96 * squash_y)
    body_rect = [mid - bw, mid - bh, mid + bw, mid + bh]

    # Outer shell
    d.rounded_rectangle(
        body_rect,
        radius=68,
        fill=(226, 232, 240, 255),
        outline=antenna_color + (230,),
        width=5,
    )
    # Subtle lower shading crescent
    d.rounded_rectangle(
        [mid - bw + 6, mid - bh + 18, mid + bw - 6, mid + bh - 4],
        radius=62,
        fill=(203, 213, 225, 110),
    )

    # Dark visor face
    vw = int(74 * squash_x)
    vh = int(50 * squash_y)
    visor_y = mid - int(6 * squash_y)
    d.rounded_rectangle(
        [mid - vw, visor_y - vh, mid + vw, visor_y + vh],
        radius=38,
        fill=VISOR_DARK + (255,),
        outline=(51, 65, 85, 255),
        width=3,
    )

    # Visor subtle top-left highlight
    d.arc(
        [mid - vw + 10, visor_y - vh + 8, mid + vw - 10, visor_y + vh - 8],
        start=195,
        end=260,
        fill=(148, 163, 184, 90),
        width=4,
    )

    # Eyes
    eye_col = GOLD if emotion in ("happy", "excited") else (CORAL if emotion == "confused" else CYAN)
    lx = mid - int(28 * squash_x) + eye_look[0] * 10
    rx = mid + int(28 * squash_x) + eye_look[0] * 10
    ey = visor_y + eye_look[1] * 8

    blink_open = clamp(1.0 - blink)
    if emotion in ("happy", "excited"):
        # Happy curved arc eyes ^ ^
        for ex in (lx, rx):
            d.arc([ex - 16, ey - 10, ex + 16, ey + 14], start=190, end=350, fill=eye_col + (255,), width=7)
    elif emotion == "wink":
        # Left eye open, right eye winking arc
        d.ellipse([lx - 13, ey - 16, lx + 13, ey + 16], fill=eye_col + (255,))
        d.ellipse([lx - 5, ey - 9, lx + 3, ey - 1], fill=WHITE + (220,))
        d.arc([rx - 15, ey - 8, rx + 15, ey + 12], start=190, end=350, fill=eye_col + (255,), width=7)
    elif emotion == "focused":
        # Squinted determined eyes
        for ex in (lx, rx):
            d.rounded_rectangle([ex - 15, ey - 7, ex + 15, ey + 7], radius=6, fill=eye_col + (255,))
    elif emotion == "confused":
        # One big eye, one smaller tilted eye
        d.ellipse([lx - 15, ey - 17, lx + 15, ey + 17], fill=eye_col + (255,))
        d.ellipse([rx - 11, ey - 10, rx + 11, ey + 10], fill=eye_col + (255,))
        d.line([(rx - 14, ey - 18), (rx + 14, ey - 12)], fill=eye_col + (255,), width=4)
    else:
        # Standard expressive glowing eyes with blink
        eh = max(2, int(17 * blink_open))
        for ex in (lx, rx):
            d.ellipse([ex - 13, ey - eh, ex + 13, ey + eh], fill=eye_col + (255,))
            if eh > 8:
                d.ellipse([ex - 5, ey - eh + 4, ex + 3, ey - eh + 12], fill=WHITE + (230,))

    # Floating hands
    for hx, hy in (left_hand, right_hand):
        px = mid + hx * squash_x
        py = mid + hy * squash_y
        d.ellipse(
            [px - 17, py - 17, px + 17, py + 17],
            fill=(241, 245, 249, 255),
            outline=antenna_color + (230,),
            width=4,
        )

    # Apply tilt and scale
    if abs(tilt_deg) > 0.1:
        sprite = sprite.rotate(tilt_deg, resample=Image.Resampling.BICUBIC, expand=False)
    if abs(scale - 1.0) > 0.01:
        new_sz = max(16, int(box * scale))
        sprite = sprite.resize((new_sz, new_sz), resample=Image.Resampling.LANCZOS)
    else:
        new_sz = box

    canvas.alpha_composite(sprite, (int(cx - new_sz // 2), int(cy - new_sz // 2)))
