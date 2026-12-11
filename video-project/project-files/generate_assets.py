"""Generate Nia's 2D character sheet for visual review and documentation."""
from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))

from engine import (
    BG_DEEP,
    CORAL,
    CYAN,
    GOLD,
    TEXT_MUTED,
    TEXT_PRIMARY,
    VIOLET,
    create_base_background,
    load_font,
)
from character import draw_nia

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "characters" / "nia_character_sheet.png"


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    w, h = 1600, 1000
    img = create_base_background(w, h)
    d = ImageDraw.Draw(img)

    font_h1 = load_font("bold", 44)
    font_sub = load_font("regular", 24)
    font_label = load_font("mono", 22)

    d.text((60, 48), "CHARACTER SHEET — NIA (NEURAL BOT)", font=font_h1, fill=TEXT_PRIMARY + (255,))
    d.text(
        (60, 102),
        "2D Rigged Guide • Expressions, Antenna States & Color Tokens",
        font=font_sub,
        fill=TEXT_MUTED + (255,),
    )

    poses = [
        ("CURIOUS", "curious", CYAN, (0.2, -0.1), (-118, 20), (118, 20), 6.0),
        ("CONFUSED", "confused", CORAL, (-0.3, 0.2), (-115, 30), (105, -35), -8.0),
        ("FOCUSED", "focused", VIOLET, (0.3, 0.0), (-110, 10), (110, 10), 3.0),
        ("TUNING", "focused", CYAN, (0.0, -0.2), (-128, -28), (128, 28), -4.0),
        ("EUREKA!", "happy", GOLD, (0.0, 0.0), (-125, -55), (125, -55), 5.0),
        ("WINK / CTA", "wink", GOLD, (0.0, 0.0), (-118, 25), (125, -55), -5.0),
    ]

    cols = 3
    cell_w = 480
    cell_h = 340
    start_x = 80
    start_y = 175

    for idx, (label, emo, col, look, lh, rh, tilt) in enumerate(poses):
        r = idx // cols
        c = idx % cols
        x0 = start_x + c * cell_w
        y0 = start_y + r * cell_h
        d.rounded_rectangle(
            [x0, y0, x0 + cell_w - 30, y0 + cell_h - 25],
            radius=24,
            fill=(19, 27, 51, 210),
            outline=(45, 62, 102, 255),
            width=2,
        )
        cx = x0 + (cell_w - 30) // 2
        cy = y0 + 150
        draw_nia(
            img,
            cx,
            cy,
            scale=0.68,
            tilt_deg=tilt,
            emotion=emo,
            eye_look=look,
            antenna_color=col,
            antenna_lag_x=-tilt * 1.4,
            left_hand=lh,
            right_hand=rh,
        )
        d.text((cx, y0 + cell_h - 55), label, font=font_label, fill=col + (255,), anchor="mm")

    # Palette swatches bar
    swatches = [
        ("BG_DEEP", BG_DEEP),
        ("CYAN", CYAN),
        ("GOLD", GOLD),
        ("CORAL", CORAL),
        ("VIOLET", VIOLET),
    ]
    sx = 60
    sy = 890
    for name, col in swatches:
        d.rounded_rectangle([sx, sy, sx + 48, sy + 48], radius=10, fill=col + (255,), outline=TEXT_PRIMARY + (180,), width=2)
        d.text((sx + 62, sy + 24), name, font=font_label, fill=TEXT_PRIMARY + (255,), anchor="lm")
        sx += 260

    img.save(OUT)
    print(f"Saved character sheet: {OUT}")


if __name__ == "__main__":
    main()
