"""B9 Whiteboard Live-Sketch Renderer v2 (organic wobble, richer props, tactile SFX, 46px captions)."""
from __future__ import annotations

import json
import math
import subprocess
import wave
from pathlib import Path
from typing import List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
TIMING_JSON = ROOT / "assets" / "audio" / "timing.json"
SFX_DIR = ROOT / "assets" / "audio" / "sfx"
STROKES_JSON = ROOT / "strokes.json"
SCHEDULE_REPORT = ROOT / "stroke-schedule-review.json"
MASTER_WAV = ROOT / "assets" / "audio" / "master_mix_v2.wav"
PREVIEW_SHEET = ROOT / "renders" / "previews" / "b9_sheet_v2.png"
FINAL_MP4 = ROOT / "renders" / "final" / "procrastination-b9-whiteboard-v2-9x16.mp4"
CHECKER = Path(r"c:\Users\admin\Desktop\Video\stickman-video-director\skills\directing-stickman-videos\scripts\b9_check_stroke_schedule.py")

WIDTH, HEIGHT, FPS = 1080, 1920, 30
BG_WHITE = (252, 251, 248)
INK_BLACK = (28, 28, 30)
INK_RED = (196, 48, 43)
INK_GRAY = (86, 86, 86)
SEL_BLUE = (37, 99, 235)

FONT_HAND = Path("C:/Windows/Fonts/segoeprb.ttf")
FONT_CAP = Path("C:/Windows/Fonts/segoepr.ttf")


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def ease_in_out(t: float) -> float:
    t = clamp(t)
    return -(math.cos(math.pi * t) - 1.0) / 2.0


def wobble_pts(pts: List[Tuple[float, float]], seed: int = 1, amp: float = 2.8) -> List[Tuple[float, float]]:
    """Subdivide polylines and add deterministic hand-drawn pen micro-wobble."""
    if len(pts) < 2:
        return pts
    out: List[Tuple[float, float]] = []
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(2, int(dist / 28))
        for s in range(steps):
            f = s / steps
            px = x0 + (x1 - x0) * f
            py = y0 + (y1 - y0) * f
            if 0 < s < steps:
                px += math.sin(f * math.pi * 2.0 + seed + i * 1.7) * amp
                py += math.cos(f * math.pi * 2.5 + seed * 1.3 + i) * amp
            out.append((px, py))
    out.append(pts[-1])
    return out


def circle_pts(cx: float, cy: float, r: float, n: int = 24, seed: int = 5) -> List[Tuple[float, float]]:
    pts = []
    for i in range(n + 1):
        ang = 2 * math.pi * i / n
        rr = r + math.sin(ang * 3 + seed) * 2.2
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    return pts


def box_pts(x0: float, y0: float, x1: float, y1: float, seed: int = 3) -> List[Tuple[float, float]]:
    return wobble_pts([(x0 - 4, y0), (x1 + 3, y0 + 2), (x1, y1 + 3), (x0 - 2, y1 - 1), (x0, y0 - 3)], seed=seed, amp=2.5)


def brain_pts(cx: float, cy: float, r: float = 105.0) -> List[Tuple[float, float]]:
    """Lobed brain outline."""
    pts = []
    for i in range(37):
        ang = 2 * math.pi * i / 36
        lobe = 1.0 + 0.10 * math.sin(ang * 5.0)
        rx = r * 1.15 * lobe
        ry = r * 0.88 * lobe
        pts.append((cx + rx * math.cos(ang), cy + ry * math.sin(ang)))
    return pts


def stickman_strokes(gid: str, cx: float, cy: float, pose: str = "sit") -> List[dict]:
    s = [{"gid": gid, "pts": circle_pts(cx, cy - 110, 46, seed=int(cx)), "color": INK_BLACK, "w": 7}]
    if pose == "panic":
        s.append({"gid": gid, "pts": circle_pts(cx - 15, cy - 118, 6, 10), "color": INK_BLACK, "w": 5})
        s.append({"gid": gid, "pts": circle_pts(cx + 15, cy - 118, 6, 10), "color": INK_BLACK, "w": 5})
        s.append({"gid": gid, "pts": circle_pts(cx, cy - 92, 10, 12), "color": INK_RED, "w": 5})
        # Sweat drops
        s.append({"gid": gid, "pts": [(cx - 58, cy - 140), (cx - 66, cy - 125)], "color": SEL_BLUE, "w": 5})
        s.append({"gid": gid, "pts": [(cx + 58, cy - 140), (cx + 66, cy - 125)], "color": SEL_BLUE, "w": 5})
    elif pose == "happy":
        s.append({"gid": gid, "pts": [(cx - 18, cy - 118), (cx - 12, cy - 125), (cx - 6, cy - 118)], "color": INK_BLACK, "w": 5})
        s.append({"gid": gid, "pts": [(cx + 6, cy - 118), (cx + 12, cy - 125), (cx + 18, cy - 118)], "color": INK_BLACK, "w": 5})
        s.append({"gid": gid, "pts": [(cx - 18, cy - 96), (cx, cy - 82), (cx + 18, cy - 96)], "color": INK_BLACK, "w": 5})
    else:
        s.append({"gid": gid, "pts": [(cx - 15, cy - 120), (cx - 15, cy - 112)], "color": INK_BLACK, "w": 6})
        s.append({"gid": gid, "pts": [(cx + 15, cy - 120), (cx + 15, cy - 112)], "color": INK_BLACK, "w": 6})
        s.append({"gid": gid, "pts": [(cx - 14, cy - 92), (cx + 14, cy - 92)], "color": INK_BLACK, "w": 5})

    s.append({"gid": gid, "pts": wobble_pts([(cx, cy - 64), (cx, cy + 55)], seed=2, amp=2.0), "color": INK_BLACK, "w": 8})
    if pose == "panic":
        s.append({"gid": gid, "pts": wobble_pts([(cx, cy - 42), (cx - 58, cy - 98)], seed=3), "color": INK_BLACK, "w": 7})
        s.append({"gid": gid, "pts": wobble_pts([(cx, cy - 42), (cx + 58, cy - 98)], seed=4), "color": INK_BLACK, "w": 7})
    elif pose == "happy":
        s.append({"gid": gid, "pts": wobble_pts([(cx, cy - 42), (cx - 64, cy - 82)], seed=5), "color": INK_BLACK, "w": 7})
        s.append({"gid": gid, "pts": wobble_pts([(cx, cy - 42), (cx + 64, cy - 82)], seed=6), "color": INK_BLACK, "w": 7})
    else:
        s.append({"gid": gid, "pts": wobble_pts([(cx, cy - 42), (cx - 48, cy + 5), (cx - 22, cy + 25)], seed=7), "color": INK_BLACK, "w": 7})
        s.append({"gid": gid, "pts": wobble_pts([(cx, cy - 42), (cx + 52, cy + 12)], seed=8), "color": INK_BLACK, "w": 7})
    s.append({"gid": gid, "pts": wobble_pts([(cx, cy + 55), (cx - 38, cy + 145)], seed=9, amp=2.0), "color": INK_BLACK, "w": 8})
    s.append({"gid": gid, "pts": wobble_pts([(cx, cy + 55), (cx + 38, cy + 145)], seed=10, amp=2.0), "color": INK_BLACK, "w": 8})
    return s


def schedule_scene_strokes(scene_id: int, t0: float, t1: float, raw: List[dict]) -> List[dict]:
    """Finish drawing ~0.65s before scene end so every label is 100% readable."""
    dur = max(1.0, (t1 - t0) - 0.65)
    gap = 0.025
    n = len(raw)
    per = max(0.06, (dur - gap * n) / max(1, n))
    cur = t0 + 0.10
    out = []
    for idx, item in enumerate(raw, start=1):
        st = round(cur, 4)
        en = round(cur + per, 4)
        out.append({"scene": f"S{scene_id:02d}", "id": f"S{scene_id:02d}_{idx:03d}", "gid": item["gid"], "start": st, "end": en, **item})
        cur = en + gap
    return out


def build_all_strokes(timing: dict) -> dict:
    sc = {s["id"]: s for s in timing["scenes"]}

    # Scene 1: Stickman sweating at desk + BIG TASK + thought bubble with broom
    s1_raw = (
        stickman_strokes("stickman", 260, 1040, "sit")
        + [
            {"gid": "sweat", "pts": [(195, 900), (185, 920)], "color": SEL_BLUE, "w": 5},
            {"gid": "desk", "pts": wobble_pts([(130, 1160), (430, 1160)], seed=11), "color": INK_BLACK, "w": 8},
            {"gid": "task_box", "pts": box_pts(520, 440, 940, 1160, seed=12), "color": INK_BLACK, "w": 8},
            {"gid": "task_bang", "pts": wobble_pts([(730, 520), (730, 625)], seed=13), "color": INK_RED, "w": 11},
            {"gid": "task_dot", "pts": circle_pts(730, 660, 8, 12), "color": INK_RED, "w": 8},
            {"gid": "task_lbl", "kind": "label", "text": "BIG TASK", "pos": (730, 770), "color": INK_BLACK, "size": 56},
            # Thought bubble with broom ("clean room?")
            {"gid": "bubble_d1", "pts": circle_pts(260, 810, 10, 10), "color": INK_GRAY, "w": 4},
            {"gid": "bubble_d2", "pts": circle_pts(250, 755, 16, 12), "color": INK_GRAY, "w": 4},
            {"gid": "bubble", "pts": circle_pts(260, 590, 118, 28, seed=14), "color": INK_GRAY, "w": 5},
            {"gid": "broom_h", "pts": [(225, 520), (285, 625)], "color": INK_BLACK, "w": 6},
            {"gid": "broom_b", "pts": [(260, 635), (320, 605), (335, 650), (270, 670), (260, 635)], "color": INK_RED, "w": 5},
            {"gid": "clean_lbl", "kind": "label", "text": "CLEAN?", "pos": (260, 495), "color": INK_GRAY, "size": 30},
        ]
    )

    # Scene 2: Lobed brain + THREAT arrow -> red PANIC button + stickman jumping back
    s2_raw = (
        [
            {"gid": "brain", "pts": brain_pts(310, 510, 105), "color": INK_BLACK, "w": 8},
            {"gid": "brain_mid", "pts": wobble_pts([(310, 425), (310, 595)], seed=20), "color": INK_GRAY, "w": 5},
            {"gid": "brain_lbl", "kind": "label", "text": "BRAIN", "pos": (310, 650), "color": INK_GRAY, "size": 38},
            {"gid": "arrow", "pts": wobble_pts([(450, 510), (635, 510)], seed=21), "color": INK_RED, "w": 8},
            {"gid": "arrow_h", "pts": [(605, 485), (642, 510), (605, 535)], "color": INK_RED, "w": 8},
            {"gid": "threat_lbl", "kind": "label", "text": "THREAT", "pos": (540, 455), "color": INK_RED, "size": 30},
            {"gid": "panic_box", "pts": box_pts(665, 430, 965, 590, seed=22), "color": INK_RED, "w": 8},
            {"gid": "panic_lbl", "kind": "label", "text": "PANIC!", "pos": (815, 510), "color": INK_RED, "size": 50},
        ]
        + stickman_strokes("stickman2", 540, 1030, "panic")
    )

    # Scene 3: Shrink BIG TASK -> 2-MIN STEP -> Live Editor Drag onto left side of desk (clear of stickman)
    s3 = sc[3]
    s3_draw_end = s3["scene_start"] + s3["scene_dur"] * 0.52
    s3_raw = (
        stickman_strokes("stickman3", 820, 1040, "sit")
        + [
            {"gid": "desk3", "pts": wobble_pts([(360, 1150), (960, 1150)], seed=30), "color": INK_BLACK, "w": 8},
            {"gid": "desk_lbl", "kind": "label", "text": "DESK", "pos": (820, 1205), "color": INK_GRAY, "size": 34},
            {"gid": "mini_big", "pts": box_pts(130, 360, 390, 465, seed=31), "color": INK_GRAY, "w": 5},
            {"gid": "mini_lbl", "kind": "label", "text": "BIG TASK", "pos": (260, 412), "color": INK_GRAY, "size": 30},
            {"gid": "shrink_arr", "pts": [(260, 475), (260, 520)], "color": INK_RED, "w": 6},
            {"gid": "step_card", "pts": box_pts(110, 535, 410, 700, seed=32), "color": INK_BLACK, "w": 8, "draggable": True},
            {"gid": "step_lbl", "kind": "label", "text": "2-MIN STEP", "pos": (260, 617), "color": INK_RED, "size": 38, "draggable": True},
        ]
    )

    # Scene 4: 2 MIN -> Rising Staircase Curve -> MOMENTUM + happy stickman + checkmark
    s4_raw = (
        [
            {"gid": "min_box", "pts": box_pts(130, 460, 390, 600, seed=40), "color": INK_BLACK, "w": 8},
            {"gid": "min_lbl", "kind": "label", "text": "2 MIN", "pos": (260, 530), "color": INK_BLACK, "size": 44},
            {"gid": "stairs", "pts": [(415, 580), (465, 580), (465, 540), (515, 540), (515, 500), (575, 500)], "color": INK_RED, "w": 8},
            {"gid": "arr4h", "pts": [(550, 480), (582, 500), (550, 520)], "color": INK_RED, "w": 8},
            {"gid": "mom_box", "pts": box_pts(600, 430, 955, 570, seed=41), "color": INK_RED, "w": 8},
            {"gid": "mom_lbl", "kind": "label", "text": "MOMENTUM", "pos": (777, 500), "color": INK_RED, "size": 42},
        ]
        + stickman_strokes("stickman4", 450, 1020, "happy")
        + [
            {"gid": "check", "pts": wobble_pts([(690, 960), (748, 1028), (865, 870)], seed=42, amp=2.0), "color": INK_RED, "w": 12},
        ]
    )

    strokes = (
        schedule_scene_strokes(1, sc[1]["scene_start"], sc[1]["scene_end"], s1_raw)
        + schedule_scene_strokes(2, sc[2]["scene_start"], sc[2]["scene_end"], s2_raw)
        + schedule_scene_strokes(3, sc[3]["scene_start"], s3_draw_end, s3_raw)
        + schedule_scene_strokes(4, sc[4]["scene_start"], sc[4]["scene_end"], s4_raw)
    )

    drag_start = s3_draw_end + 0.20
    drag_end = sc[3]["scene_end"] - 0.50
    return {
        "strokes": strokes,
        "drag_op": {
            "scene": 3,
            "acquire_t": drag_start,
            "move_start": drag_start + 0.30,
            "move_end": drag_end - 0.30,
            "release_t": drag_end,
            "dx": 280.0,
            "dy": 425.0,
        },
    }


def draw_progressive_polyline(draw: ImageDraw.ImageDraw, pts: List[Tuple[float, float]], frac: float, color: Tuple[int, int, int], width: int) -> Tuple[float, float] | None:
    if frac <= 0.0 or len(pts) < 2:
        return None
    segs = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    total = sum(segs)
    if total <= 0:
        return None
    target = total * clamp(frac)
    acc = 0.0
    drawn = [pts[0]]
    tip = pts[0]
    for i, slen in enumerate(segs):
        if acc + slen <= target:
            drawn.append(pts[i + 1])
            tip = pts[i + 1]
            acc += slen
        else:
            rem = (target - acc) / max(1e-6, slen)
            tip = (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * rem, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * rem)
            drawn.append(tip)
            break
    if len(drawn) >= 2:
        draw.line(drawn, fill=color, width=width, joint="curve")
        for p in (drawn[0], drawn[-1]):
            r = width // 2
            draw.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=color)
    return tip if frac < 1.0 else None


def mix_audio(timing: dict, data: dict) -> Path:
    sr = 44100
    n_total = int(float(timing["total_duration"]) * sr)

    def load_w(p: Path) -> np.ndarray:
        with wave.open(str(p), "rb") as wf:
            return np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0

    music = load_w(Path(timing["music_wav"]))
    music = music[:n_total] if len(music) >= n_total else np.pad(music, (0, n_total - len(music)))
    vo_track = np.zeros(n_total, dtype=np.float64)
    duck = np.ones(n_total, dtype=np.float64)
    for sc in timing["scenes"]:
        vo = load_w(Path(sc["vo_wav"]))
        i0 = int(sc["vo_start"] * sr)
        i1 = min(n_total, i0 + len(vo))
        if i1 > i0:
            vo_track[i0:i1] += vo[: i1 - i0] * 1.05
            duck[max(0, i0 - int(0.1 * sr)) : min(n_total, i1 + int(0.1 * sr))] = 0.35
    duck = np.clip(np.convolve(duck, np.ones(int(0.1 * sr)) / int(0.1 * sr), mode="same"), 0.34, 1.0)

    sfx = np.zeros(n_total, dtype=np.float64)

    def place(name: str, at_s: float, gain: float) -> None:
        p = SFX_DIR / f"{name}.wav"
        if not p.exists():
            return
        w = load_w(p)
        i0 = int(at_s * sr)
        i1 = min(n_total, i0 + len(w))
        if i1 > i0 and i0 >= 0:
            sfx[i0:i1] += w[: i1 - i0] * gain

    for sc in timing["scenes"]:
        place("tap", sc["scene_start"] + 0.12, 0.38)
    drag = data["drag_op"]
    place("select_click", drag["acquire_t"], 0.45)
    place("slide_whoosh", drag["move_start"], 0.38)
    place("pop", drag["release_t"], 0.48)
    place("ding", timing["scenes"][3]["scene_end"] - 0.85, 0.45)

    master = np.tanh((music * 0.36 * duck + vo_track + sfx) * 0.92) / 0.92
    pcm = (np.clip(master, -0.98, 0.98) * 32767.0).astype(np.int16)
    with wave.open(str(MASTER_WAV), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    return MASTER_WAV


def render_frame(t: float, timing: dict, data: dict, font_hand: ImageFont.FreeTypeFont, font_cap: ImageFont.FreeTypeFont) -> Image.Image:
    scenes = timing["scenes"]
    active = scenes[-1]
    for sc in scenes:
        if sc["scene_start"] <= t < sc["scene_end"]:
            active = sc
            break
    sid = f"S{active['id']:02d}"
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_WHITE)
    d = ImageDraw.Draw(img)

    drag = data["drag_op"]
    dx_off, dy_off = 0.0, 0.0
    show_sel = False
    if active["id"] == 3 and t >= drag["acquire_t"]:
        if t < drag["move_start"]:
            show_sel = True
        elif t < drag["move_end"]:
            show_sel = True
            p = ease_in_out((t - drag["move_start"]) / max(0.01, drag["move_end"] - drag["move_start"]))
            dx_off = drag["dx"] * p
            dy_off = drag["dy"] * p
        elif t < drag["release_t"]:
            show_sel = True
            dx_off, dy_off = drag["dx"], drag["dy"]
        else:
            dx_off, dy_off = drag["dx"], drag["dy"]

    active_tip = None
    for st in data["strokes"]:
        if st["scene"] != sid or t < st["start"]:
            continue
        frac = clamp((t - st["start"]) / max(0.01, st["end"] - st["start"]))
        ox = dx_off if st.get("draggable") else 0.0
        oy = dy_off if st.get("draggable") else 0.0
        if st.get("kind") == "label":
            if frac > 0.12:
                f = ImageFont.truetype(str(FONT_HAND), st["size"]) if FONT_HAND.exists() else font_hand
                txt = st["text"]
                vis = txt[: max(1, int(len(txt) * min(1.0, frac * 1.25)))]
                d.text((st["pos"][0] + ox, st["pos"][1] + oy), vis, font=f, fill=tuple(st["color"]), anchor="mm")
        else:
            pts = [(p[0] + ox, p[1] + oy) for p in st["pts"]]
            tip = draw_progressive_polyline(d, pts, frac, tuple(st["color"]), st["w"])
            if tip is not None:
                active_tip = tip

    if show_sel:
        bx0, by0, bx1, by1 = 95 + dx_off, 520 + dy_off, 425 + dx_off, 715 + dy_off
        d.rectangle([bx0, by0, bx1, by1], outline=SEL_BLUE, width=4)
        for hx, hy in [(bx0, by0), (bx1, by0), (bx0, by1), (bx1, by1)]:
            d.rectangle([hx - 8, hy - 8, hx + 8, hy + 8], fill=BG_WHITE, outline=SEL_BLUE, width=3)
        cx_c, cy_c = bx1 - 35, by1 - 20
        d.polygon([(cx_c, cy_c), (cx_c, cy_c + 38), (cx_c + 12, cy_c + 28), (cx_c + 26, cy_c + 34)], fill=INK_BLACK, outline=BG_WHITE)

    if active_tip is not None:
        d.ellipse([active_tip[0] - 6, active_tip[1] - 6, active_tip[0] + 6, active_tip[1] + 6], fill=INK_RED)

    for cap in active["captions"]:
        if cap["start"] <= t <= cap["end"]:
            words = cap["text"].split()
            lines, cur = [], ""
            for w in words:
                trial = f"{cur} {w}".strip()
                if d.textbbox((0, 0), trial, font=font_cap)[2] <= 900:
                    cur = trial
                else:
                    if cur:
                        lines.append(cur)
                    cur = w
            if cur:
                lines.append(cur)
            for li, ln in enumerate(lines):
                d.text((WIDTH // 2, 1520 + li * 58), ln, font=font_cap, fill=INK_GRAY, anchor="mm")
            break

    return img


def main() -> None:
    timing = json.loads(TIMING_JSON.read_text(encoding="utf-8"))
    data = build_all_strokes(timing)
    STROKES_JSON.write_text(json.dumps({"strokes": [{"scene": s["scene"], "id": s["id"], "gid": s["gid"], "start": s["start"], "end": s["end"]} for s in data["strokes"]]}, indent=2), encoding="utf-8")

    chk = subprocess.run(["python", str(CHECKER), str(STROKES_JSON), "--report", str(SCHEDULE_REPORT)], capture_output=True, text=True)
    print("B9 v2 stroke schedule check:", chk.returncode, chk.stdout.strip())
    if chk.returncode != 0:
        raise RuntimeError(chk.stderr or chk.stdout)

    font_hand = ImageFont.truetype(str(FONT_HAND), 44) if FONT_HAND.exists() else ImageFont.load_default()
    font_cap = ImageFont.truetype(str(FONT_CAP), 46) if FONT_CAP.exists() else ImageFont.load_default()

    PREVIEW_SHEET.parent.mkdir(parents=True, exist_ok=True)
    thumbs = []
    for sc in timing["scenes"]:
        mid_t = sc["scene_start"] + sc["scene_dur"] * 0.80
        thumbs.append(render_frame(mid_t, timing, data, font_hand, font_cap).resize((270, 480), Image.Resampling.LANCZOS))
    sheet = Image.new("RGB", (270 * 4 + 30 * 5, 480 + 60), (235, 235, 235))
    for i, th in enumerate(thumbs):
        sheet.paste(th, (30 + i * 300, 30))
    sheet.save(PREVIEW_SHEET)
    print(f"Saved B9 v2 preview sheet: {PREVIEW_SHEET}")

    audio_path = mix_audio(timing, data)
    FINAL_MP4.parent.mkdir(parents=True, exist_ok=True)
    total_frames = int(round(float(timing["total_duration"]) * FPS))
    cmd = [
        "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}", "-pix_fmt", "rgb24", "-r", str(FPS), "-i", "-",
        "-i", str(audio_path), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest",
        str(FINAL_MP4),
    ]
    log_path = FINAL_MP4.parent / "ffmpeg_b9_v2.log"
    with open(log_path, "w", encoding="utf-8") as lf:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=lf)
        assert proc.stdin is not None
        for fi in range(total_frames):
            proc.stdin.write(render_frame(fi / FPS, timing, data, font_hand, font_cap).tobytes())
        proc.stdin.close()
        ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg failed ({ret})")
    print(f"Exported B9 v2 MP4: {FINAL_MP4}")


if __name__ == "__main__":
    main()
