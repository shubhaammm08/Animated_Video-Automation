"""Scene 1: Hook — 'Ever wonder how an AI goes from clueless... to genius?'"""
from __future__ import annotations

import math
from PIL import Image, ImageDraw

from character import draw_nia
from engine import (
    CORAL,
    CYAN,
    GOLD,
    TEXT_PRIMARY,
    WIDTH,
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


def render_scene_01(canvas: Image.Image, t_local: float, duration: float) -> None:
    # Header
    draw_header_badge(canvas, "HOW AI LEARNS", "CLUELESS → GENIUS?", CYAN, enter_t=t_local / 0.6)

    # Target bullseye appears upper-right
    target_enter = ease_out_back(clamp((t_local - 0.5) / 0.5))
    tx, ty = 780.0, 620.0
    if target_enter > 0.02:
        draw_bullseye(canvas, tx, ty, radius=74.0 * target_enter, alpha=clamp(target_enter))

    # Nia pops in from bottom-left
    pop_t = ease_out_back(clamp(t_local / 0.65))
    bob = math.sin(t_local * 3.4) * 10.0
    nia_x = lerp(240.0, 340.0, pop_t)
    nia_y = lerp(1380.0, 950.0, pop_t) + bob

    # Squash & stretch on pop
    sq_x = 1.0 + 0.14 * math.sin(clamp(t_local / 0.65) * math.pi)
    sq_y = 1.0 / sq_x

    # Throw animation between 1.6s and 2.5s
    throw_p = clamp((t_local - 1.6) / 0.8)
    orb_fly = clamp((t_local - 2.0) / 1.3)

    if t_local < 1.6:
        emotion = "curious"
        ant_col = CYAN
        tilt = math.sin(t_local * 2.5) * 6.0
        rh = (118.0, 22.0)
    elif t_local < 2.9:
        emotion = "focused"
        ant_col = CYAN
        tilt = -12.0 * math.sin(throw_p * math.pi)
        rh = (128.0, lerp(22.0, -58.0, math.sin(throw_p * math.pi)))
    else:
        emotion = "confused"
        ant_col = CORAL
        tilt = -9.0
        rh = (112.0, -25.0)

    # Floating '?' before throw
    if 0.6 < t_local < 1.85:
        q_alpha = clamp_byte(255 * math.sin(clamp((t_local - 0.6) / 1.25) * math.pi))
        overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        qd = ImageDraw.Draw(overlay)
        font_q = load_font("bold", 82)
        qd.text((nia_x + 125, nia_y - 165 + math.sin(t_local * 6) * 8), "?", font=font_q, fill=GOLD + (q_alpha,), anchor="mm")
        canvas.alpha_composite(overlay)

    # Thrown cyan orb that misses wildly downward-right
    if 1.95 <= t_local <= 3.9:
        op = ease_out_cubic(orb_fly)
        ox = lerp(nia_x + 95, 1140.0, op)
        oy = lerp(nia_y - 40, 1080.0, op) - math.sin(op * math.pi) * 260.0
        draw_glow_circle(canvas, ox, oy, 26, CORAL if orb_fly > 0.55 else CYAN, alpha=170, blur=14)
        od = ImageDraw.Draw(canvas)
        od.ellipse([ox - 16, oy - 16, ox + 16, oy + 16], fill=(CORAL if orb_fly > 0.55 else CYAN) + (255,))

    # "MISS!" tag after orb flies past
    if t_local > 2.9:
        m_p = ease_out_back(clamp((t_local - 2.9) / 0.4))
        overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        md = ImageDraw.Draw(overlay)
        font_m = load_font("bold", 44)
        md.text((tx, ty + 125), "MISS!", font=font_m, fill=CORAL + (clamp_byte(255 * m_p),), anchor="mm")
        canvas.alpha_composite(overlay)

    blink = 1.0 if (2.6 < t_local < 2.75) else 0.0
    draw_nia(
        canvas,
        nia_x,
        nia_y,
        scale=1.08,
        squash_x=sq_x,
        squash_y=sq_y,
        tilt_deg=tilt,
        emotion=emotion,
        eye_look=(0.35, -0.2),
        blink=blink,
        antenna_color=ant_col,
        antenna_lag_x=-tilt * 1.4,
        right_hand=rh,
    )
