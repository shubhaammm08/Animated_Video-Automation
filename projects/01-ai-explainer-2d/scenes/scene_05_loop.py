"""Scene 5: Repeat x 1,000,000 — Mastery & Bullseye Hits."""
from __future__ import annotations

import math
from PIL import Image, ImageDraw

from character import draw_nia
from engine import (
    CYAN,
    GOLD,
    TEXT_MUTED,
    TEXT_PRIMARY,
    clamp,
    clamp_byte,
    draw_glow_circle,
    draw_header_badge,
    ease_out_cubic,
    lerp,
    load_font,
)
from scenes.neural_net import draw_bullseye, draw_neural_network


def render_scene_05(canvas: Image.Image, t_local: float, duration: float) -> None:
    draw_header_badge(canvas, "ITERATION", "REPEAT × 1,000,000", GOLD, enter_t=t_local / 0.5)

    # Rapid forward pulses through fully tuned network
    pulse_cycle = (t_local * 1.45) % 1.0
    draw_neural_network(
        canvas,
        t_local,
        alpha=1.0,
        tuned=1.0,
        forward_pulse=pulse_cycle,
        cx=450.0,
        cy=630.0,
    )

    # Bullseye hit flash every cycle!
    hit_flash = max(0.0, 1.0 - ((pulse_cycle - 0.85) % 1.0) * 4.5) if pulse_cycle > 0.82 or pulse_cycle < 0.2 else 0.0
    tx, ty = 925.0, 630.0
    draw_bullseye(canvas, tx, ty, radius=68.0, hit_flash=hit_flash)

    # Orbs hitting dead center
    if pulse_cycle > 0.72:
        op = clamp((pulse_cycle - 0.72) / 0.25)
        ox = lerp(790.0, tx, op)
        draw_glow_circle(canvas, ox, ty, 18, GOLD, alpha=200, blur=10)
        d = ImageDraw.Draw(canvas)
        d.ellipse([ox - 11, ty - 11, ox + 11, ty + 11], fill=GOLD + (255,))

    # Exponential iteration counter
    prog = clamp(t_local / max(0.1, duration - 1.0))
    iters = int(10 ** lerp(1.0, 6.0, ease_out_cubic(prog)))
    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    font_lbl = load_font("mono", 24)
    font_num = load_font("bold", 54)
    d.rounded_rectangle([430, 910, 960, 1045], radius=22, fill=(19, 27, 51, 225), outline=GOLD + (230,), width=3)
    d.text((695, 945), "TRAINING STEPS", font=font_lbl, fill=TEXT_MUTED + (255,), anchor="mm")
    d.text((695, 1002), f"{iters:,}", font=font_num, fill=GOLD + (255,), anchor="mm")
    canvas.alpha_composite(overlay)

    # Nia cheering with happy eyes and golden antenna!
    jump = abs(math.sin(t_local * 5.2)) * 24.0
    sq_y = 1.0 + 0.08 * math.sin(t_local * 10.4)
    draw_nia(
        canvas,
        220.0,
        1060.0 - jump,
        scale=0.88,
        squash_x=1.0 / sq_y,
        squash_y=sq_y,
        tilt_deg=math.sin(t_local * 5.2) * 7.0,
        emotion="happy",
        antenna_color=GOLD,
        left_hand=(-125.0, -52.0),
        right_hand=(125.0, -52.0),
    )
