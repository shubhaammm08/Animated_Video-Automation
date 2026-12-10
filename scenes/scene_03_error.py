"""Scene 3: Step 2 — Measure the Error (Loss Signal)."""
from __future__ import annotations

import math
from PIL import Image, ImageDraw

from character import draw_nia
from engine import (
    CORAL,
    CYAN,
    GOLD,
    TEXT_PRIMARY,
    clamp,
    clamp_byte,
    draw_glow_circle,
    draw_header_badge,
    ease_out_back,
    ease_out_cubic,
    lerp,
    load_font,
)
from scenes.neural_net import draw_bullseye


def render_scene_03(canvas: Image.Image, t_local: float, duration: float) -> None:
    draw_header_badge(canvas, "STEP 02", "MEASURE THE ERROR", CORAL, enter_t=t_local / 0.55)

    # Target at top-center-right, missed orb below it
    tx, ty = 640.0, 520.0
    mx, my = 640.0, 820.0
    draw_bullseye(canvas, tx, ty, radius=74.0)

    # Missed orb
    draw_glow_circle(canvas, mx, my, 24, CORAL, alpha=165, blur=14)
    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    d.ellipse([mx - 16, my - 16, mx + 16, my + 16], fill=CORAL + (255,))

    # Animated measurement caliper line between target & missed orb
    meas_p = ease_out_cubic(clamp((t_local - 0.5) / 0.8))
    cur_y = lerp(ty + 80, my - 22, meas_p)
    if meas_p > 0.02:
        d.line([(tx, ty + 80), (tx, cur_y)], fill=CORAL + (255,), width=6)
        # End ticks
        d.line([(tx - 24, ty + 80), (tx + 24, ty + 80)], fill=CORAL + (255,), width=5)
        d.line([(tx - 24, cur_y), (tx + 24, cur_y)], fill=CORAL + (255,), width=5)

    # Expanding error ripples
    for r_idx in range(3):
        rp = ((t_local * 0.85 + r_idx * 0.33) % 1.0)
        rad = 24 + rp * 110
        ra = clamp_byte((1.0 - rp) * 160)
        d.ellipse([mx - rad, my - rad, mx + rad, my + rad], outline=CORAL + (ra,), width=3)

    # Loss meter card on left
    card_p = ease_out_back(clamp((t_local - 0.9) / 0.55))
    if card_p > 0.02:
        ca = clamp_byte(255 * card_p)
        d.rounded_rectangle([90, 600, 440, 740], radius=22, fill=(19, 27, 51, int(ca * 0.92)), outline=CORAL + (ca,), width=3)
        font_lbl = load_font("mono", 26)
        font_val = load_font("bold", 54)
        d.text((265, 638), "ERROR / LOSS", font=font_lbl, fill=CORAL + (ca,), anchor="mm")
        loss_val = lerp(0.00, 0.84, ease_out_cubic(clamp((t_local - 0.9) / 1.1)))
        d.text((265, 695), f"{loss_val:.2f}", font=font_val, fill=TEXT_PRIMARY + (ca,), anchor="mm")

    canvas.alpha_composite(overlay)

    # Nia observing & taking notes
    bob = math.sin(t_local * 3.2) * 8.0
    draw_nia(
        canvas,
        290.0,
        1060.0 + bob,
        scale=0.92,
        tilt_deg=5.0,
        emotion="focused",
        eye_look=(0.35, -0.25),
        antenna_color=CORAL,
        right_hand=(122.0, -24.0 + math.sin(t_local * 6) * 8.0),
    )
