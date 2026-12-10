"""Reusable animated 3-layer Neural Network & Bullseye target components."""
from __future__ import annotations

import math
from typing import List, Optional, Tuple

from PIL import Image, ImageDraw

from engine import (
    CORAL,
    CYAN,
    GOLD,
    TEXT_MUTED,
    TEXT_PRIMARY,
    VIOLET,
    WHITE,
    clamp,
    clamp_byte,
    draw_glow_circle,
    lerp,
    load_font,
)

# 3 layers: 3 -> 4 -> 2 nodes
LAYER_COUNTS = [3, 4, 2]

# Which connections are "good" (optimal path) vs "bad"
GOOD_EDGES_01 = {(0, 1), (1, 1), (1, 2), (2, 2)}
GOOD_EDGES_12 = {(1, 0), (2, 0)}


def get_layer_positions(
    cx: float = 540.0,
    cy: float = 690.0,
    width: float = 680.0,
    height: float = 400.0,
) -> List[List[Tuple[float, float]]]:
    """Return node coordinates for [layer0, layer1, layer2] left-to-right."""
    xs = [cx - width / 2, cx, cx + width / 2]
    layers: List[List[Tuple[float, float]]] = []
    for li, count in enumerate(LAYER_COUNTS):
        pts = []
        span = height * (0.72 if count == 3 else (0.95 if count == 4 else 0.48))
        for ni in range(count):
            frac = 0.5 if count == 1 else ni / (count - 1)
            ny = cy - span / 2 + frac * span
            pts.append((xs[li], ny))
        layers.append(pts)
    return layers


def draw_neural_network(
    canvas: Image.Image,
    t_local: float,
    alpha: float = 1.0,
    tuned: float = 0.0,
    backprop_wave: Optional[float] = None,
    forward_pulse: Optional[float] = None,
    cx: float = 540.0,
    cy: float = 690.0,
) -> List[List[Tuple[float, float]]]:
    """Draw the 3-layer network.

    tuned: 0.0 = random/chaotic, 1.0 = tuned/sharp
    backprop_wave: None or 0..1 sweeping right-to-left
    forward_pulse: None or 0..1 sweeping left-to-right
    """
    a = clamp(alpha)
    if a <= 0.01:
        return get_layer_positions(cx, cy)

    layers = get_layer_positions(cx, cy)
    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    # Draw edges
    for l_idx in range(2):
        good_set = GOOD_EDGES_01 if l_idx == 0 else GOOD_EDGES_12
        for i, p0 in enumerate(layers[l_idx]):
            for j, p1 in enumerate(layers[l_idx + 1]):
                is_good = (i, j) in good_set
                # Chaotic flicker when untuned
                chaos = 0.5 + 0.5 * math.sin(t_local * 5.0 + i * 2.1 + j * 1.7)
                if is_good:
                    w = int(lerp(2 + chaos * 2, 7, tuned))
                    col = (
                        int(lerp(100, CYAN[0], tuned)),
                        int(lerp(116, CYAN[1], tuned)),
                        int(lerp(139, CYAN[2], tuned)),
                    )
                    edge_a = clamp_byte(lerp(95, 240, tuned) * a)
                else:
                    w = int(lerp(2 + chaos * 2, 1, tuned))
                    col = (71, 85, 105)
                    edge_a = clamp_byte(lerp(90, 35, tuned) * a)

                d.line([p0, p1], fill=col + (edge_a,), width=w)

                # Backpropagation reverse wave (right -> left)
                if backprop_wave is not None:
                    # layer 1->2 is wave 0.0..0.5, layer 0->1 is wave 0.5..1.0
                    seg_t = (backprop_wave - (0.0 if l_idx == 1 else 0.45)) / 0.55
                    if 0.0 <= seg_t <= 1.0:
                        px = lerp(p1[0], p0[0], seg_t)
                        py = lerp(p1[1], p0[1], seg_t)
                        wave_col = GOLD if is_good else CORAL
                        r = 8 if is_good else 5
                        d.ellipse([px - r, py - r, px + r, py + r], fill=wave_col + (clamp_byte(230 * a),))

                # Forward pulse (left -> right)
                if forward_pulse is not None and is_good:
                    seg_t = (forward_pulse - (0.0 if l_idx == 0 else 0.5)) / 0.5
                    if 0.0 <= seg_t <= 1.0:
                        px = lerp(p0[0], p1[0], seg_t)
                        py = lerp(p0[1], p1[1], seg_t)
                        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=GOLD + (clamp_byte(245 * a),))

    # Draw nodes
    for l_idx, pts in enumerate(layers):
        for n_idx, (nx, ny) in enumerate(pts):
            is_top_out = l_idx == 2 and n_idx == 0
            node_col = GOLD if (is_top_out and tuned > 0.6) else (CYAN if l_idx == 0 else VIOLET)
            r = 24
            if tuned > 0.5 and (l_idx == 0 or (l_idx == 1 and n_idx in (1, 2)) or is_top_out):
                draw_glow_circle(overlay, nx, ny, 28, node_col, alpha=int(85 * a), blur=12)
            d.ellipse(
                [nx - r, ny - r, nx + r, ny + r],
                fill=(15, 23, 42, clamp_byte(255 * a)),
                outline=node_col + (clamp_byte(240 * a),),
                width=4,
            )
            d.ellipse(
                [nx - 8, ny - 8, nx + 8, ny + 8],
                fill=node_col + (clamp_byte(210 * a),),
            )

    canvas.alpha_composite(overlay)
    return layers


def draw_bullseye(
    canvas: Image.Image,
    cx: float,
    cy: float,
    radius: float = 78.0,
    hit_flash: float = 0.0,
    alpha: float = 1.0,
) -> None:
    """Draw a crisp target bullseye with optional golden hit flash."""
    a = clamp(alpha)
    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    if hit_flash > 0.01:
        draw_glow_circle(overlay, cx, cy, radius * (1.2 + hit_flash * 0.4), GOLD, alpha=int(150 * hit_flash * a), blur=24)

    rings = [
        (radius, CORAL),
        (radius * 0.66, TEXT_PRIMARY),
        (radius * 0.34, GOLD if hit_flash > 0.2 else CORAL),
    ]
    for r, col in rings:
        d.ellipse(
            [cx - r, cy - r, cx + r, cy + r],
            fill=(15, 23, 42, clamp_byte(210 * a)),
            outline=col + (clamp_byte(245 * a),),
            width=6,
        )
    d.ellipse(
        [cx - 10, cy - 10, cx + 10, cy + 10],
        fill=(GOLD if hit_flash > 0.2 else WHITE) + (clamp_byte(255 * a),),
    )
    canvas.alpha_composite(overlay)
