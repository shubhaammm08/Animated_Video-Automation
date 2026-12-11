"""Tholu Bommalata (Andhra Pradesh Leather Shadow Puppetry) 2D Vector/Perforated-Leather Engine."""
from __future__ import annotations

import math
from pathlib import Path
from typing import List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

WIDTH, HEIGHT, FPS = 1080, 1920, 30
FONTS_DIR = Path(r"c:\Users\admin\Desktop\Video\puppet-skill\engine\fonts")

# Traditional Tholu Bommalata natural pigments + backlit parchment tones
LEATHER_OUTLINE = (24, 14, 10)
BRASS_PIN = (245, 178, 42)
PIGMENT_RED = (185, 28, 28)
PIGMENT_YELLOW = (234, 179, 8)
PIGMENT_GREEN = (21, 128, 61)
PIGMENT_BLUE = (29, 78, 216)
PIGMENT_SKIN_SHIVA = (56, 108, 178)   # Traditional blue-indigo translucent leather for Shiva
PIGMENT_SKIN_SAGE = (214, 152, 82)   # Warm ochre leather for sages
LAMP_GOLD = (255, 206, 98)
CREAM = (255, 248, 225)


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    mapping = {
        "deva": FONTS_DIR / "PoppinsDeva-Bold.ttf",
        "title": FONTS_DIR / "Cinzel-Black.ttf",
        "sub": FONTS_DIR / "Cormorant.ttf",
    }
    p = mapping.get(name, FONTS_DIR / "Cormorant.ttf")
    return ImageFont.truetype(str(p), size=size) if p.exists() else ImageFont.load_default()


def create_parchment_grain() -> Image.Image:
    """Subtle organic leather/parchment fiber texture."""
    rng = np.random.default_rng(77)
    noise = rng.integers(-16, 17, size=(HEIGHT // 2, WIDTH // 2), dtype=np.int16)
    arr = np.zeros((HEIGHT // 2, WIDTH // 2, 4), dtype=np.uint8)
    arr[..., 0] = np.clip(140 + noise, 0, 255).astype(np.uint8)
    arr[..., 1] = np.clip(108 + noise, 0, 255).astype(np.uint8)
    arr[..., 2] = np.clip(68 + noise, 0, 255).astype(np.uint8)
    arr[..., 3] = 36
    return Image.fromarray(arr, mode="RGBA").resize((WIDTH, HEIGHT), Image.Resampling.NEAREST)


def draw_backlit_screen(canvas: Image.Image, t: float, illumination: float) -> None:
    """Render warm oil-lamp backlit leather screen (0.0=dark forest, 1.0=radiant golden)."""
    d = ImageDraw.Draw(canvas)
    # Vertical gradient from dark burnt umber edges to warm golden center
    flicker = 0.94 + 0.06 * math.sin(t * 7.3) + 0.03 * math.sin(t * 13.1)
    illum = clamp(illumination * flicker)
    edge_c = (int(lerp(18, 52, illum)), int(lerp(10, 28, illum)), int(lerp(6, 12, illum)))
    mid_c = (int(lerp(68, 224, illum)), int(lerp(38, 148, illum)), int(lerp(16, 48, illum)))

    for y in range(0, HEIGHT, 8):
        fy = math.sin((y / HEIGHT) * math.pi)
        r = int(lerp(edge_c[0], mid_c[0], fy))
        g = int(lerp(edge_c[1], mid_c[1], fy))
        b = int(lerp(edge_c[2], mid_c[2], fy))
        d.rectangle([0, y, WIDTH, y + 8], fill=(r, g, b, 255))

    # Central oil-lamp radial glow
    glow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    rad = int(lerp(320, 560, illum))
    gd.ellipse([WIDTH // 2 - rad, 760 - rad, WIDTH // 2 + rad, 760 + rad], fill=LAMP_GOLD + (int(lerp(65, 165, illum)),))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=95))
    canvas.alpha_composite(glow)


def draw_perforations(d: ImageDraw.ImageDraw, pts: List[Tuple[float, float]], r: int = 3, color: Tuple[int, int, int] = LAMP_GOLD) -> None:
    """Draw punched leather pinholes so backlight shines through."""
    for px, py in pts:
        d.ellipse([px - r, py - r, px + r, py + r], fill=color + (230,))


def draw_brass_pin(d: ImageDraw.ImageDraw, x: float, y: float, r: int = 6) -> None:
    d.ellipse([x - r, y - r, x + r, y + r], fill=BRASS_PIN + (255,), outline=LEATHER_OUTLINE + (255,), width=2)


def draw_forest_backdrop(canvas: Image.Image, t: float, cam_x: float, show_hermitage: bool = True, illumination: float = 0.3) -> None:
    """Handcrafted Tholu Bommalata forest silhouettes, perforated leaves, and hermitage."""
    ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # Dark ground stage
    d.rectangle([0, 1340, WIDTH, HEIGHT], fill=LEATHER_OUTLINE + (245,))
    d.line([(0, 1340), (WIDTH, 1340)], fill=PIGMENT_YELLOW + (160,), width=4)

    # Forest tree trunks & perforated canopies on left/right edges
    for side, tx in [(-1, 80 + cam_x * 0.4), (1, 1000 + cam_x * 0.4)]:
        d.rectangle([tx - 38, 380, tx + 38, 1340], fill=(28, 18, 12, 240), outline=LEATHER_OUTLINE + (255,), width=4)
        # Canopy cluster
        cx = tx - side * 40
        d.ellipse([cx - 190, 220, cx + 190, 560], fill=(22, 68, 34, 225), outline=LEATHER_OUTLINE + (255,), width=5)
        holes = [(cx + math.cos(a) * rr, 390 + math.sin(a) * rr * 0.8) for rr in (70, 125) for a in [i * 0.55 for i in range(11)]]
        draw_perforations(d, holes, r=4, color=LAMP_GOLD)

    # Traditional thatched hermitage (ashram) on right-back
    if show_hermitage:
        hx = 790 + cam_x * 0.25
        d.polygon([(hx - 150, 1050), (hx, 880), (hx + 150, 1050)], fill=(138, 72, 28, 230), outline=LEATHER_OUTLINE + (255,), width=5)
        d.rectangle([hx - 120, 1050, hx + 120, 1340], fill=(92, 48, 22, 230), outline=LEATHER_OUTLINE + (255,), width=5)
        d.pieslice([hx - 45, 1140, hx + 45, 1260], 180, 360, fill=LAMP_GOLD + (int(lerp(90, 210, illumination)),))
        d.rectangle([hx - 45, 1200, hx + 45, 1340], fill=LAMP_GOLD + (int(lerp(90, 210, illumination)),))

    # Hanging oil lamps (deepam)
    for lx in (230, 850):
        sway = math.sin(t * 2.2 + lx) * 5.0
        d.line([(lx, 120), (lx + sway, 250)], fill=LEATHER_OUTLINE + (230,), width=3)
        d.pieslice([lx + sway - 24, 245, lx + sway + 24, 278], 0, 180, fill=BRASS_PIN + (255,), outline=LEATHER_OUTLINE + (255,), width=3)
        fh = 26 + 5 * math.sin(t * 9.0 + lx)
        d.polygon([(lx + sway, 245 - fh), (lx + sway - 9, 248), (lx + sway + 9, 248)], fill=LAMP_GOLD + (255,))

    # Decorative Tholu Bommalata top arch border
    d.rectangle([0, 0, WIDTH, 125], fill=LEATHER_OUTLINE + (250,))
    for bx in range(30, WIDTH, 60):
        d.pieslice([bx - 30, 95, bx + 30, 155], 0, 180, fill=PIGMENT_RED + (230,), outline=LEATHER_OUTLINE + (255,), width=3)
        draw_perforations(d, [(bx, 125)], r=4, color=LAMP_GOLD)

    canvas.alpha_composite(ov)


def draw_sage_puppet(
    canvas: Image.Image,
    cx: float,
    cy: float,
    t: float,
    facing: int = 1,
    pose: str = "proud",
    scale: float = 0.85,
) -> None:
    """Draw a perforated translucent leather Darukavana Sage puppet with brass-pin joints."""
    box = 560
    mid = box // 2
    sp = Image.new("RGBA", (box, box), (0, 0, 0, 0))
    d = ImageDraw.Draw(sp)

    # Lower dhoti (turmeric yellow / green border)
    d.polygon([(mid - 52, mid + 30), (mid + 52, mid + 30), (mid + 68, mid + 185), (mid - 68, mid + 185)], fill=PIGMENT_YELLOW + (235,), outline=LEATHER_OUTLINE + (255,), width=5)
    draw_perforations(d, [(mid - 35 + i * 18, mid + 165) for i in range(5)], r=3)

    # Torso
    d.rounded_rectangle([mid - 46, mid - 70, mid + 46, mid + 35], radius=24, fill=PIGMENT_SKIN_SAGE + (235,), outline=LEATHER_OUTLINE + (255,), width=5)
    # Sacred thread & rudraksha
    d.line([(mid - 36, mid - 64), (mid + 36, mid + 28)], fill=CREAM + (220,), width=4)

    # Head in traditional profile/3-quarter Tholu style + topknot + white beard
    hx = mid + facing * 6
    hy = mid - 125
    d.ellipse([hx - 42, hy - 44, hx + 42, hy + 44], fill=PIGMENT_SKIN_SAGE + (240,), outline=LEATHER_OUTLINE + (255,), width=5)
    # Jata bun
    d.ellipse([hx - facing * 18 - 22, hy - 72, hx - facing * 18 + 22, hy - 32], fill=LEATHER_OUTLINE + (245,))
    # White beard
    d.polygon([(hx, hy + 20), (hx + facing * 34, hy + 22), (hx + facing * 16, hy + 78), (hx - facing * 12, hy + 68)], fill=CREAM + (235,), outline=LEATHER_OUTLINE + (255,), width=4)
    # Expressive eye
    ex = hx + facing * 18
    d.ellipse([ex - 9, hy - 12, ex + 9, hy + 4], fill=CREAM + (255,), outline=LEATHER_OUTLINE + (255,), width=3)
    d.ellipse([ex - 3, hy - 7, ex + 4, hy], fill=LEATHER_OUTLINE + (255,))

    # Jointed arms with brass pins
    arm_sway = math.sin(t * 2.5 + cx) * 8.0
    if pose == "shocked":
        ang_f = -facing * 0.9
    elif pose == "bow":
        ang_f = facing * 0.5
    else:
        ang_f = facing * 0.35 + arm_sway * 0.02

    sh_x, sh_y = mid + facing * 32, mid - 50
    el_x = sh_x + math.sin(ang_f) * 58
    el_y = sh_y + math.cos(ang_f) * 58
    ha_x = el_x + facing * 42
    ha_y = el_y - (35 if pose == "shocked" else 12)
    d.line([(sh_x, sh_y), (el_x, el_y)], fill=PIGMENT_SKIN_SAGE + (240,), width=16)
    d.line([(el_x, el_y), (ha_x, ha_y)], fill=PIGMENT_SKIN_SAGE + (240,), width=13)
    d.ellipse([ha_x - 12, ha_y - 12, ha_x + 12, ha_y + 12], fill=PIGMENT_SKIN_SAGE + (245,), outline=LEATHER_OUTLINE + (255,), width=3)
    draw_brass_pin(d, sh_x, sh_y)
    draw_brass_pin(d, el_x, el_y)

    # Legs
    for lx in (mid - 24, mid + 24):
        d.line([(lx, mid + 185), (lx, mid + 230)], fill=PIGMENT_SKIN_SAGE + (240,), width=16)
        draw_brass_pin(d, lx, mid + 185)

    ns = int(box * scale)
    sp = sp.resize((ns, ns), Image.Resampling.LANCZOS)
    canvas.alpha_composite(sp, (int(cx - ns // 2), int(cy - ns // 2)))


def draw_shiva_puppet(
    canvas: Image.Image,
    cx: float,
    cy: float,
    t: float,
    revealed: float = 0.0,
    walk_phase: float = 0.0,
    scale: float = 1.0,
) -> None:
    """Draw the EXACT same Shiva / Bhikshatana Tholu Bommalata leather puppet throughout.

    revealed=0.0 -> silent ascetic with begging bowl & staff
    revealed=1.0 -> Bhikshatana Mahadev with crescent moon, glowing third eye, & perforated golden Trishul
    """
    box = 720
    mid = box // 2
    sp = Image.new("RGBA", (box, box), (0, 0, 0, 0))
    d = ImageDraw.Draw(sp)

    # 1. Divine perforated golden mandala + Trishul behind Shiva when revealed > 0.1
    if revealed > 0.05:
        alpha = int(235 * clamp(revealed))
        hr = int(175 * clamp(revealed))
        d.ellipse([mid - hr, mid - 70 - hr, mid + hr, mid - 70 + hr], fill=PIGMENT_YELLOW + (int(alpha * 0.35),), outline=LAMP_GOLD + (alpha,), width=5)
        ring_pts = [(mid + math.cos(a) * (hr - 22), mid - 70 + math.sin(a) * (hr - 22)) for a in [i * 0.35 for i in range(18)]]
        draw_perforations(d, ring_pts, r=4, color=LAMP_GOLD)

        # Magnificent Trishul emerging behind right shoulder
        tx = mid + 125
        ty_top = mid - 265
        d.line([(tx, mid + 210), (tx, ty_top - 36)], fill=LEATHER_OUTLINE + (alpha,), width=16)
        d.line([(tx, mid + 210), (tx, ty_top - 36)], fill=BRASS_PIN + (alpha,), width=10)
        # Trident U-prongs
        d.arc([tx - 46, ty_top - 10, tx + 46, ty_top + 78], 0, 180, fill=LEATHER_OUTLINE + (alpha,), width=15)
        d.arc([tx - 46, ty_top - 10, tx + 46, ty_top + 78], 0, 180, fill=LAMP_GOLD + (alpha,), width=9)
        # Damaru tied below prongs
        d.polygon([(tx - 24, ty_top + 95), (tx + 24, ty_top + 95), (tx, ty_top + 115)], fill=PIGMENT_RED + (alpha,), outline=LEATHER_OUTLINE + (alpha,), width=3)
        d.polygon([(tx - 24, ty_top + 135), (tx + 24, ty_top + 135), (tx, ty_top + 115)], fill=PIGMENT_RED + (alpha,), outline=LEATHER_OUTLINE + (alpha,), width=3)

    # 2. Legs (with subtle puppet walk swing)
    swing = math.sin(walk_phase) * 22.0
    for side, sw in [(-1, swing), (1, -swing)]:
        hip_x, hip_y = mid + side * 24, mid + 120
        foot_x, foot_y = hip_x + sw, mid + 245
        d.line([(hip_x, hip_y), (foot_x, foot_y)], fill=PIGMENT_SKIN_SHIVA + (245,), width=18)
        d.ellipse([foot_x - 14, foot_y - 8, foot_x + 18, foot_y + 10], fill=PIGMENT_SKIN_SHIVA + (245,), outline=LEATHER_OUTLINE + (255,), width=3)
        draw_brass_pin(d, hip_x, hip_y)

    # 3. Draped Crimson & Turmeric Dhoti with punched perforations
    d.polygon([(mid - 58, mid + 25), (mid + 58, mid + 25), (mid + 76, mid + 165), (mid - 76, mid + 165)], fill=PIGMENT_RED + (240,), outline=LEATHER_OUTLINE + (255,), width=5)
    d.polygon([(mid - 52, mid + 25), (mid + 52, mid + 25), (mid + 26, mid + 120), (mid - 26, mid + 120)], fill=PIGMENT_YELLOW + (225,), outline=LEATHER_OUTLINE + (255,), width=4)
    draw_perforations(d, [(mid - 54 + i * 22, mid + 148) for i in range(6)], r=4)

    # 4. Torso (consistent indigo-blue leather + rudraksha garland)
    d.rounded_rectangle([mid - 50, mid - 80, mid + 50, mid + 32], radius=26, fill=PIGMENT_SKIN_SHIVA + (245,), outline=LEATHER_OUTLINE + (255,), width=5)
    d.arc([mid - 36, mid - 72, mid + 36, mid - 12], 10, 170, fill=PIGMENT_YELLOW + (240,), width=7)

    # 5. Head + Jata Hair Bun + Crescent Moon + Third Eye
    hy = mid - 140
    # Jata crown bun
    d.ellipse([mid - 34, hy - 92, mid + 34, hy - 34], fill=LEATHER_OUTLINE + (250,), outline=PIGMENT_YELLOW + (180,), width=3)
    # Face
    d.ellipse([mid - 46, hy - 48, mid + 46, hy + 48], fill=PIGMENT_SKIN_SHIVA + (245,), outline=LEATHER_OUTLINE + (255,), width=5)
    # Serene eyes
    for ex in (mid - 18, mid + 18):
        d.ellipse([ex - 10, hy - 8, ex + 10, hy + 6], fill=CREAM + (255,), outline=LEATHER_OUTLINE + (255,), width=3)
        d.ellipse([ex - 4, hy - 4, ex + 4, hy + 3], fill=LEATHER_OUTLINE + (255,))

    # Crescent moon & Third Eye glow when revealed
    if revealed > 0.1:
        ca = int(255 * clamp(revealed))
        # Crescent moon on jata
        d.arc([mid + 6, hy - 96, mid + 46, hy - 56], 110, 290, fill=CREAM + (ca,), width=7)
        # Glowing third eye (trinetra)
        d.ellipse([mid - 7, hy - 34, mid + 7, hy - 14], fill=LAMP_GOLD + (ca,), outline=PIGMENT_RED + (ca,), width=3)

    # 6. Articulated Brass-Pin Arms + Begging Bowl (Bhiksha-patra)
    # Left arm holds begging bowl forward
    l_sh = (mid - 44, mid - 58)
    l_el = (mid - 88, mid - 8)
    l_ha = (mid - 118, mid - 32 + math.sin(t * 2.2) * 5)
    d.line([l_sh, l_el], fill=PIGMENT_SKIN_SHIVA + (245,), width=16)
    d.line([l_el, l_ha], fill=PIGMENT_SKIN_SHIVA + (245,), width=14)
    # Begging bowl (kapala / bhiksha-patra)
    d.pieslice([l_ha[0] - 28, l_ha[1] - 12, l_ha[0] + 28, l_ha[1] + 24], 0, 180, fill=BRASS_PIN + (255,), outline=LEATHER_OUTLINE + (255,), width=4)
    draw_brass_pin(d, *l_sh)
    draw_brass_pin(d, *l_el)

    # Right arm (blessing / abhaya mudra when revealed, relaxed/staff when disguised)
    r_sh = (mid + 44, mid - 58)
    r_el = (mid + 88, mid - 12)
    r_ha = (mid + 102, mid - (72 if revealed > 0.5 else 10))
    d.line([r_sh, r_el], fill=PIGMENT_SKIN_SHIVA + (245,), width=16)
    d.line([r_el, r_ha], fill=PIGMENT_SKIN_SHIVA + (245,), width=14)
    d.ellipse([r_ha[0] - 12, r_ha[1] - 12, r_ha[0] + 12, r_ha[1] + 12], fill=PIGMENT_SKIN_SHIVA + (245,), outline=LEATHER_OUTLINE + (255,), width=3)
    draw_brass_pin(d, *r_sh)
    draw_brass_pin(d, *r_el)

    ns = int(box * scale)
    sp = sp.resize((ns, ns), Image.Resampling.LANCZOS)
    canvas.alpha_composite(sp, (int(cx - ns // 2), int(cy - ns // 2)))


def draw_english_subtitle(canvas: Image.Image, text: str, font: ImageFont.FreeTypeFont) -> None:
    if not text.strip():
        return
    ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if d.textbbox((0, 0), trial, font=font)[2] <= 880:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)

    for i, ln in enumerate(lines):
        ly = 1545 + i * 54
        for ox, oy in [(-2, -2), (2, -2), (-2, 2), (2, 2), (0, 3)]:
            d.text((WIDTH // 2 + ox, ly + oy), ln, font=font, fill=(10, 6, 4, 240), anchor="mm")
        d.text((WIDTH // 2, ly), ln, font=font, fill=CREAM + (255,), anchor="mm")
    canvas.alpha_composite(ov)
