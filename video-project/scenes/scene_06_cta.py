"""Scene 6: Payoff & CTA — 'Guess. Measure. Adjust. Follow for more!'"""
from __future__ import annotations

import math
from PIL import Image, ImageDraw

from character import draw_nia
from engine import (
    CORAL,
    CYAN,
    GOLD,
    TEXT_PRIMARY,
    VIOLET,
    WIDTH,
    clamp,
    clamp_byte,
    draw_glow_circle,
    draw_header_badge,
    ease_out_back,
    load_font,
)


def render_scene_06(canvas: Image.Image, t_local: float, duration: float) -> None:
    draw_header_badge(canvas, "THE AI LOOP", "GUESS • MEASURE • ADJUST", GOLD, enter_t=t_local / 0.55)

    cx, cy = WIDTH // 2, 760
    orbit_r = 300.0
    enter_p = ease_out_back(clamp((t_local - 0.3) / 0.6))

    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    # Orbiting ring
    ring_a = clamp_byte(110 * enter_p)
    d.ellipse(
        [cx - orbit_r, cy - orbit_r, cx + orbit_r, cy + orbit_r],
        outline=CYAN + (ring_a,),
        width=4,
    )

    badges = [
        ("1. GUESS", CYAN, -math.pi / 2),
        ("2. MEASURE", CORAL, -math.pi / 2 + 2 * math.pi / 3),
        ("3. ADJUST", VIOLET, -math.pi / 2 + 4 * math.pi / 3),
    ]
    font_b = load_font("bold", 30)
    spin = t_local * 0.45
    for label, col, base_ang in badges:
        ang = base_ang + spin
        bx = cx + math.cos(ang) * orbit_r * enter_p
        by = cy + math.sin(ang) * orbit_r * enter_p
        draw_glow_circle(overlay, bx, by, 44, col, alpha=int(80 * enter_p), blur=16)
        bw, bh = 210, 64
        d.rounded_rectangle(
            [bx - bw // 2, by - bh // 2, bx + bw // 2, by + bh // 2],
            radius=32,
            fill=(15, 23, 42, clamp_byte(240 * enter_p)),
            outline=col + (clamp_byte(255 * enter_p),),
            width=4,
        )
        d.text((bx, by), label, font=font_b, fill=col + (clamp_byte(255 * enter_p),), anchor="mm")

    # Follow for more pill
    cta_p = ease_out_back(clamp((t_local - 1.8) / 0.55))
    if cta_p > 0.02:
        ca = clamp_byte(255 * cta_p)
        font_cta = load_font("bold", 38)
        d.rounded_rectangle(
            [WIDTH // 2 - 230, 1145, WIDTH // 2 + 230, 1225],
            radius=40,
            fill=GOLD + (ca,),
        )
        d.text((WIDTH // 2, 1185), "FOLLOW FOR MORE →", font=font_cta, fill=(11, 16, 32, ca), anchor="mm")

    canvas.alpha_composite(overlay)

    # Nia waving & winking in center
    bob = math.sin(t_local * 3.5) * 10.0
    wave_y = -48.0 + math.sin(t_local * 9.0) * 18.0
    draw_nia(
        canvas,
        cx,
        cy + bob,
        scale=1.0,
        tilt_deg=-5.0,
        emotion="wink" if t_local > 1.2 else "happy",
        antenna_color=GOLD,
        right_hand=(126.0, wave_y),
    )
