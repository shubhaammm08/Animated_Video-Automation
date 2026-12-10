"""Scene 2: Step 1 — Random Guesses."""
from __future__ import annotations

import math
from PIL import Image, ImageDraw

from character import draw_nia
from engine import (
    CORAL,
    CYAN,
    TEXT_MUTED,
    clamp,
    clamp_byte,
    draw_glow_circle,
    draw_header_badge,
    ease_out_cubic,
    lerp,
    load_font,
)
from scenes.neural_net import draw_bullseye, draw_neural_network


def render_scene_02(canvas: Image.Image, t_local: float, duration: float) -> None:
    draw_header_badge(canvas, "STEP 01", "RANDOM GUESSES", CYAN, enter_t=t_local / 0.55)

    net_alpha = clamp(t_local / 0.6)
    draw_neural_network(canvas, t_local, alpha=net_alpha, tuned=0.0, cx=470.0, cy=650.0)

    # Bullseye on right
    tx, ty = 925.0, 650.0
    draw_bullseye(canvas, tx, ty, radius=62.0, alpha=net_alpha)

    # Fire 3 random-path orbs that miss target
    miss_offsets = [-170.0, +160.0, -110.0]
    for idx in range(3):
        start_t = 0.8 + idx * 1.3
        p = clamp((t_local - start_t) / 1.15)
        if 0.0 < p < 1.0:
            ep = ease_out_cubic(p)
            ox = lerp(130.0, 980.0, ep)
            oy = lerp(650.0 + (idx - 1) * 95, ty + miss_offsets[idx], ep) + math.sin(ep * math.pi * 2) * 45
            draw_glow_circle(canvas, ox, oy, 20, CORAL, alpha=160, blur=12)
            od = ImageDraw.Draw(canvas)
            od.ellipse([ox - 12, oy - 12, ox + 12, oy + 12], fill=CORAL + (255,))

    # Label
    font_sub = load_font("mono", 28)
    d = ImageDraw.Draw(canvas)
    d.text((540, 920), "WEIGHTS: RANDOMIZED", font=font_sub, fill=TEXT_MUTED + (clamp_byte(220 * net_alpha),), anchor="mm")

    # Nia at lower left watching
    bob = math.sin(t_local * 3.0) * 8.0
    draw_nia(
        canvas,
        240.0,
        1120.0 + bob,
        scale=0.82,
        tilt_deg=math.sin(t_local * 2.0) * 4.0,
        emotion="confused" if t_local > 2.2 else "curious",
        eye_look=(0.3, -0.3),
        antenna_color=CORAL if t_local > 2.2 else CYAN,
    )
