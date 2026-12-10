"""Scene 4: Step 3 — Backpropagation & Tuning Weights."""
from __future__ import annotations

import math
from PIL import Image, ImageDraw

from character import draw_nia
from engine import (
    CORAL,
    CYAN,
    GOLD,
    TEXT_MUTED,
    TEXT_PRIMARY,
    VIOLET,
    clamp,
    clamp_byte,
    draw_header_badge,
    ease_in_out_cubic,
    lerp,
    load_font,
)
from scenes.neural_net import draw_neural_network


def render_scene_04(canvas: Image.Image, t_local: float, duration: float) -> None:
    draw_header_badge(canvas, "STEP 03", "TUNE CONNECTIONS", VIOLET, enter_t=t_local / 0.55)

    # Backpropagation wave sweeps right-to-left twice, while network transitions tuned 0 -> 1
    tuned = ease_in_out_cubic(clamp((t_local - 1.0) / (duration - 2.0)))
    wave = ((t_local * 0.45) % 1.2)
    wave_arg = wave if wave <= 1.0 else None

    draw_neural_network(
        canvas,
        t_local,
        alpha=1.0,
        tuned=tuned,
        backprop_wave=wave_arg,
        cx=540.0,
        cy=620.0,
    )

    # Animated Weight Sliders below network
    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    font_s = load_font("mono", 24)
    sliders = [
        ("BAD PATH", CORAL, lerp(0.75, 0.15, tuned), 560, 910),
        ("GOOD PATH", CYAN, lerp(0.30, 0.92, tuned), 560, 985),
    ]
    for lbl, col, val, sx, sy in sliders:
        d.text((sx - 180, sy), lbl, font=font_s, fill=col + (240,), anchor="lm")
        d.rounded_rectangle([sx, sy - 10, sx + 300, sy + 10], radius=10, fill=(30, 42, 74, 255))
        fill_w = int(300 * val)
        d.rounded_rectangle([sx, sy - 10, sx + fill_w, sy + 10], radius=10, fill=col + (255,))
        kx = sx + fill_w
        d.ellipse([kx - 16, sy - 16, kx + 16, sy + 16], fill=TEXT_PRIMARY + (255,), outline=col + (255,), width=4)

    canvas.alpha_composite(overlay)

    # Nia adjusting dials on lower left
    bob = math.sin(t_local * 3.4) * 8.0
    hand_osc = math.sin(t_local * 5.0) * 18.0
    draw_nia(
        canvas,
        210.0,
        1060.0 + bob,
        scale=0.82,
        tilt_deg=-4.0,
        emotion="focused",
        eye_look=(0.25, -0.2),
        antenna_color=VIOLET if tuned < 0.7 else CYAN,
        left_hand=(-110.0, 20.0 + hand_osc),
        right_hand=(125.0, -18.0 - hand_osc),
    )
