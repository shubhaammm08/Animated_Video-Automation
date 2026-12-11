"""5 animated 2D paper-cutout scenes for Baal Hanuman & Surya."""
from __future__ import annotations

import math
from PIL import Image, ImageDraw

from characters import draw_baal_hanuman, draw_surya_dev
from paper_engine import (
    CREAM,
    CRIMSON,
    GOLD,
    HEIGHT,
    INDIGO_DEEP,
    PLUM_DAWN,
    SAFFRON,
    TEAL,
    WIDTH,
    clamp,
    clamp_byte,
    draw_callout_badge,
    draw_diya_row,
    draw_glow,
    draw_palace_silhouette,
    draw_sky_gradient,
    ease_out_back,
    ease_out_cubic,
    lerp,
    load_font,
)


def _draw_clouds(canvas: Image.Image, t: float, scroll_y: float = 0.0, dark: float = 0.0) -> None:
    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    col = (
        int(lerp(245, 48, dark)),
        int(lerp(225, 42, dark)),
        int(lerp(215, 78, dark)),
        220,
    )
    clouds = [(180, 420, 140), (880, 560, 160), (260, 880, 150), (820, 1020, 130)]
    for i, (cx, cy, r) in enumerate(clouds):
        ny = (cy + scroll_y + math.sin(t + i) * 12) % (HEIGHT + 200) - 100
        nx = cx + math.sin(t * 0.6 + i * 1.5) * 20
        d.ellipse([nx - r, ny - r * 0.45, nx + r, ny + r * 0.45], fill=col)
        d.ellipse([nx - r * 0.6, ny - r * 0.7, nx + r * 0.2, ny + r * 0.3], fill=col)
        d.ellipse([nx - r * 0.1, ny - r * 0.65, nx + r * 0.7, ny + r * 0.35], fill=col)
    canvas.alpha_composite(overlay)


def render_scene_01(canvas: Image.Image, t_local: float, dur: float) -> None:
    # Dawn palace courtyard
    sky = draw_sky_gradient(WIDTH, HEIGHT, (36, 22, 68), (110, 44, 62))
    canvas.alpha_composite(sky)

    pan_x = math.sin(t_local * 0.5) * 20.0
    draw_palace_silhouette(canvas, offset_x=pan_x, gold_lit=0.9)
    draw_diya_row(canvas, t_local)

    draw_callout_badge(canvas, "BAAL HANUMAN", 540, 235, bg_col=TEAL, enter_t=(t_local - 0.3) / 0.5)

    pop = ease_out_back(clamp(t_local / 0.6))
    bob = math.sin(t_local * 3.5) * 10.0
    draw_baal_hanuman(
        canvas,
        540,
        lerp(1350, 920, pop) + bob,
        scale=1.18,
        tilt_deg=math.sin(t_local * 2.5) * 4.0,
        emotion="curious",
        t=t_local,
    )


def render_scene_02(canvas: Image.Image, t_local: float, dur: float) -> None:
    sky = draw_sky_gradient(WIDTH, HEIGHT, (48, 22, 74), (168, 72, 42))
    canvas.alpha_composite(sky)
    _draw_clouds(canvas, t_local, scroll_y=t_local * 15, dark=0.0)

    # Radiant Surya Dev in upper sky
    sun_p = ease_out_back(clamp(t_local / 0.6))
    draw_surya_dev(canvas, 540, 560, radius=145.0 * sun_p, t=t_local, mood="radiant")
    draw_callout_badge(canvas, "SURYA DEV", 540, 235, bg_col=SAFFRON, enter_t=(t_local - 0.4) / 0.5)

    # Excited Baal Hanuman looking up at the "mango/fruit"
    bob = math.sin(t_local * 4.5) * 12.0
    draw_baal_hanuman(canvas, 540, 1020 + bob, scale=1.05, tilt_deg=-6.0, emotion="excited", t=t_local)


def render_scene_03(canvas: Image.Image, t_local: float, dur: float) -> None:
    sky = draw_sky_gradient(WIDTH, HEIGHT, (28, 24, 72), (195, 92, 38))
    canvas.alpha_composite(sky)

    # Fast upward parallax clouds
    _draw_clouds(canvas, t_local, scroll_y=t_local * 340.0, dark=0.0)

    # Speed lines
    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for i in range(10):
        lx = 90 + i * 105
        ly = ((t_local * 900 + i * 190) % (HEIGHT + 200)) - 200
        d.line([(lx, ly), (lx, ly + 160)], fill=GOLD + (95,), width=4)
    canvas.alpha_composite(overlay)

    # Surya at top, Hanuman rocketing upward
    draw_surya_dev(canvas, 540, 380, radius=105.0, t=t_local, mood="surprised")
    p = ease_out_cubic(clamp(t_local / dur))
    hy = lerp(1180, 680, p)
    draw_glow(canvas, 540, hy + 80, 75, GOLD, alpha=125, blur=24)
    draw_baal_hanuman(canvas, 540, hy, scale=1.0, tilt_deg=math.sin(t_local * 8) * 5.0, emotion="excited", t=t_local)


def render_scene_04(canvas: Image.Image, t_local: float, dur: float) -> None:
    # Transition from golden sky to deep dark cosmic indigo
    dark_t = ease_out_cubic(clamp((t_local - 0.6) / 1.4))
    top_c = (int(lerp(48, 8, dark_t)), int(lerp(24, 8, dark_t)), int(lerp(74, 24, dark_t)))
    bot_c = (int(lerp(140, 18, dark_t)), int(lerp(56, 16, dark_t)), int(lerp(42, 42, dark_t)))
    sky = draw_sky_gradient(WIDTH, HEIGHT, top_c, bot_c)
    canvas.alpha_composite(sky)

    # Stars fade in as darkness falls
    if dark_t > 0.1:
        ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(ov)
        for i in range(32):
            sx = (i * 193 + 57) % WIDTH
            sy = (i * 271 + 90) % 1100
            sa = clamp_byte(220 * dark_t * (0.6 + 0.4 * math.sin(t_local * 3 + i)))
            sd.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=CREAM + (sa,))
        canvas.alpha_composite(ov)

    draw_palace_silhouette(canvas, gold_lit=1.0 - dark_t * 0.85)
    draw_diya_row(canvas, t_local)

    draw_callout_badge(canvas, "ANDHERA!", 540, 235, bg_col=CRIMSON, enter_t=(t_local - 1.0) / 0.5)

    # Shrinking sun before Hanuman swallows it
    if t_local < 1.1:
        sp = 1.0 - clamp(t_local / 1.0)
        draw_surya_dev(canvas, 540, lerp(520, 880, 1.0 - sp), radius=max(12.0, 110.0 * sp), t=t_local, mood="surprised")

    draw_baal_hanuman(
        canvas,
        540,
        890 + math.sin(t_local * 3) * 8,
        scale=1.15,
        emotion="happy" if dark_t > 0.5 else "curious",
        cheeks_puffed=(dark_t > 0.35),
        t=t_local,
    )


def render_scene_05(canvas: Image.Image, t_local: float, dur: float) -> None:
    sky = draw_sky_gradient(WIDTH, HEIGHT, (28, 16, 56), (92, 34, 62))
    canvas.alpha_composite(sky)
    draw_palace_silhouette(canvas, gold_lit=1.0)
    draw_diya_row(canvas, t_local)

    # Smiling Surya & happy Baal Hanuman side-by-side / stacked
    draw_surya_dev(canvas, 540, 490, radius=115.0, t=t_local, mood="radiant")
    draw_baal_hanuman(canvas, 540, 910 + math.sin(t_local * 4) * 10, scale=1.08, emotion="happy", t=t_local)

    # Follow CTA pill
    cta_p = ease_out_back(clamp((t_local - 0.8) / 0.6))
    if cta_p > 0.05:
        ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        font = load_font("bold", 38)
        ca = clamp_byte(255 * cta_p)
        d.rounded_rectangle([270, 1140, 810, 1220], radius=40, fill=GOLD + (ca,), outline=CREAM + (ca,), width=4)
        d.text((540, 1180), "FOLLOW FOR MORE →", font=font, fill=INDIGO_DEEP + (ca,), anchor="mm")
        canvas.alpha_composite(ov)


SCENE_MAP = {
    1: render_scene_01,
    2: render_scene_02,
    3: render_scene_03,
    4: render_scene_04,
    5: render_scene_05,
}
