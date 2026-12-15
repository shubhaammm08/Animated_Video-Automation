"""
100% Open-Source Upgraded UPA Renderer for Project 26 (Zorg-7 & Raj):
- Active-Speaker Spotlight (Ping-Pong Focus):
  * LEFT (Zorg): scale=1.06, opacity=1.0, dy=-4px; Raj: scale=0.95, opacity=0.72
  * RIGHT (Raj): scale=1.06, opacity=1.0, dy=-4px; Zorg: scale=0.95, opacity=0.72
  * NARRATOR: both scale=1.0, opacity=0.92; Top Chalkboard pulses scale=1.03
- 3-State Mouth Swap from librosa rms_norm (<0.06 closed, <0.24 half, >=0.24 open)
- Secondary Motion: Zorg antennae bob (+-5 deg) & shock eyes; Raj coffee tilt & smug brows
- Word-Synced Hinglish Karaoke Subtitles at Y=1480px (strictly above Y=1660px safe zone)
  in 4-word chunks with #FFE600 active-word highlight against #FFFFFF.
"""
import argparse
import json
import os
import subprocess
from playwright.sync_api import sync_playwright

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TIMING_PATH = os.path.join(BASE_DIR, "assets", "audio", "timing.json")
STAGE_HTML = os.path.join(BASE_DIR, "stage.html")
RENDERS_DIR = os.path.join(BASE_DIR, "renders", "final")
FINAL_MP4 = os.path.join(RENDERS_DIR, "zorg-raj-ai-upa-9x16.mp4")
PRE_QA_PNG = os.path.join(RENDERS_DIR, "pre_render_12frame_qa.png")
POST_QA_PNG = os.path.join(RENDERS_DIR, "upa_12frame_qa.png")
COVER_PNG = os.path.join(RENDERS_DIR, "cover-9x16.png")
FFMPEG_LOG = os.path.join(RENDERS_DIR, "ffmpeg_v2.log")

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body { width: 1080px; height: 1920px; overflow: hidden; background: #F4EDE0; }
  svg { width: 1080px; height: 1920px; display: block; }
  .cap-text {
    font-family: 'Montserrat', 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 900;
    font-size: 56px;
    text-anchor: middle;
    paint-order: stroke fill;
    stroke: #000000;
    stroke-width: 12px;
    stroke-linejoin: round;
    letter-spacing: 0.5px;
  }
  .upa-title {
    font-family: 'Montserrat', 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 900;
    font-size: 36px;
    text-anchor: middle;
    fill: #1E2022;
  }
  .upa-body {
    font-family: 'Montserrat', 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 800;
    font-size: 34px;
    text-anchor: middle;
    fill: #F4EDE0;
  }
  .cover-title {
    font-family: 'Montserrat', 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 900;
    font-size: 86px;
    text-anchor: middle;
    paint-order: stroke fill;
    stroke: #1E2022;
    stroke-width: 18px;
    stroke-linejoin: round;
  }
</style>
</head>
<body>
<svg id="stage" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg">
  <g id="bgLayer">
    <rect width="1080" height="1920" fill="#F4EDE0"/>
    <rect x="-40" y="170" width="520" height="1230" fill="#EAE0CC"/>
    <circle cx="820" cy="460" r="240" fill="#E0A526" opacity="0.24"/>
    <rect x="0" y="1350" width="1080" height="570" fill="#4E6E44" opacity="0.16"/>
    <!-- Bottom Safe-Zone Dark Contrast Band (Y=1410..1920) -->
    <rect x="0" y="1400" width="1080" height="520" fill="#1E2022"/>
  </g>

  <g id="camWorld">
    <g id="diagramLayer"></g>
    <g id="charLayer"></g>
    <g id="vfxLayer"></g>
  </g>

  <rect id="hitFlash" width="1080" height="1920" fill="#FFFDF5" opacity="0" pointer-events="none"/>
  <g id="captionLayer"></g>
</svg>

<script>
const NS = "http://www.w3.org/2000/svg";
function el(tag, attrs, parent) {
  const n = document.createElementNS(NS, tag);
  for (const k in attrs) n.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(n);
  return n;
}

function drawMouth3State(parent, cx, cy, mouthState, fillCol) {
  if (mouthState === 0) {
    el("line", {x1: cx - 12, y1: cy, x2: cx + 12, y2: cy, stroke: fillCol, "stroke-width": 4.5, "stroke-linecap": "round"}, parent);
  } else if (mouthState === 1) {
    el("ellipse", {cx, cy, rx: 14, ry: 7, fill: fillCol}, parent);
  } else {
    el("ellipse", {cx, cy, rx: 16, ry: 13, fill: fillCol}, parent);
    el("ellipse", {cx, cy: cy + 5, rx: 9, ry: 5, fill: "#D9534F"}, parent);
  }
}

function drawZorg(opts) {
  const g = el("g", {
    transform: `translate(${opts.x},${opts.y}) scale(${opts.scale})`,
    opacity: opts.opacity
  });
  // Rigid Triangle Trench Coat
  el("polygon", {points: "-125,270 -55,-20 55,-20 125,270", fill: "#C4A77D"}, g);
  el("polygon", {points: "-55,-20 0,68 55,-20 35,-20 0,32 -35,-20", fill: "#A3855C"}, g);
  el("circle", {cx: 0, cy: 105, r: 7, fill: "#4E6E44"}, g);
  el("circle", {cx: 0, cy: 155, r: 7, fill: "#4E6E44"}, g);

  // Wooden Clipboard
  const clipRot = opts.writing ? Math.sin((opts.t || 0) * 14) * 6 : 0;
  const clipG = el("g", {transform: `translate(96, 85) rotate(${clipRot})`}, g);
  el("rect", {x: -36, y: -55, width: 72, height: 96, rx: 6, fill: "#8D5B34"}, clipG);
  el("rect", {x: -28, y: -42, width: 56, height: 74, fill: "#F4EDE0"}, clipG);
  el("rect", {x: -14, y: -62, width: 28, height: 14, rx: 3, fill: "#1E2022"}, clipG);
  el("line", {x1: -18, y1: -22, x2: 18, y2: -22, stroke: "#4E6E44", "stroke-width": 4}, clipG);
  el("line", {x1: -18, y1: -4, x2: 12, y2: -4, stroke: "#1E2022", "stroke-width": 4}, clipG);

  // Mint-Green Alien Head
  el("rect", {x: -22, y: -68, width: 44, height: 54, fill: "#74C69D"}, g);
  el("polygon", {points: "-54,-180 54,-180 42,-66 -42,-66", fill: "#74C69D"}, g);
  el("polygon", {points: "0,-180 54,-180 42,-66 0,-66", fill: "#1E2022", opacity: 0.14}, g);

  // Eyes (shocked wide eyes when eyesShock=true, half-lidded when eyesUnimpressed=true)
  const b = opts.blink;
  const eyeR = opts.eyesShock ? 17 : 14;
  el("ellipse", {cx: -22, cy: -136, rx: eyeR, ry: eyeR * b, fill: "#F4EDE0"}, g);
  el("ellipse", {cx: 22, cy: -136, rx: eyeR, ry: eyeR * b, fill: "#F4EDE0"}, g);
  el("circle", {cx: -20, cy: -136, r: (opts.eyesShock ? 4.5 : 6) * b, fill: "#1E2022"}, g);
  el("circle", {cx: 20, cy: -136, r: (opts.eyesShock ? 4.5 : 6) * b, fill: "#1E2022"}, g);
  if (opts.eyesUnimpressed) {
    el("rect", {x: -38, y: -154, width: 32, height: 18, fill: "#74C69D"}, g);
    el("rect", {x: 6, y: -154, width: 32, height: 18, fill: "#74C69D"}, g);
    el("line", {x1: -36, y1: -136, x2: -8, y2: -136, stroke: "#1E2022", "stroke-width": 4, "stroke-linecap": "round"}, g);
    el("line", {x1: 8, y1: -136, x2: 36, y2: -136, stroke: "#1E2022", "stroke-width": 4, "stroke-linecap": "round"}, g);
  }

  // Giant Fake Handlebar Mustache
  el("path", {d: "M0,-104 Q-26,-116 -44,-92 Q-24,-84 0,-96 Q24,-84 44,-92 Q26,-116 0,-104 Z", fill: "#2B2118"}, g);

  // 3-State Mouth
  drawMouth3State(g, 0, -78, opts.mouthState, "#1E2022");

  // Antennae bobbing (+-5 deg) during active speech
  const antBob = opts.mouthState > 0 ? Math.sin((opts.t || 0) * 18) * 5 : 0;
  const antG = el("g", {transform: `translate(0,-225) rotate(${antBob}) translate(0,225)`}, g);
  el("line", {x1: -22, y1: -225, x2: -32, y2: -285, stroke: "#74C69D", "stroke-width": 7, "stroke-linecap": "round"}, antG);
  el("circle", {cx: -32, cy: -288, r: 10, fill: "#E0A526"}, antG);
  el("line", {x1: 22, y1: -225, x2: 32, y2: -285, stroke: "#74C69D", "stroke-width": 7, "stroke-linecap": "round"}, antG);
  el("circle", {cx: 32, cy: -288, r: 10, fill: "#E0A526"}, antG);

  // Brown Detective Fedora
  el("polygon", {points: "-48,-178 -34,-236 34,-236 48,-178", fill: "#6B4423"}, g);
  el("rect", {x: -74, y: -182, width: 148, height: 14, rx: 6, fill: "#523218"}, g);
  el("rect", {x: -46, y: -194, width: 92, height: 12, fill: "#E0A526"}, g);
  return g;
}

function drawRaj(opts) {
  const g = el("g", {
    transform: `translate(${opts.x},${opts.y}) scale(${opts.scale})`,
    opacity: opts.opacity
  });
  el("polygon", {points: "-115,270 -88,-18 88,-18 115,270", fill: "#1E2022"}, g);
  el("polygon", {points: "-38,-18 38,-18 26,270 -26,270", fill: "#E0A526"}, g);
  el("circle", {cx: 0, cy: 95, r: 22, fill: "#4E6E44"}, g);

  // Coffee cup tilt (4 deg every 3.5s)
  const cupTilt = ((opts.t || 0) % 3.5 < 0.6) ? 4 : -2;
  const cupG = el("g", {transform: `translate(-105, 85) rotate(${(opts.gestAngle || 0) + cupTilt})`}, g);
  el("polygon", {points: "-24,-34 24,-34 18,36 -18,36", fill: "#F4EDE0"}, cupG);
  el("rect", {x: -22, y: -12, width: 44, height: 22, fill: "#4E6E44"}, cupG);
  el("rect", {x: -27, y: -42, width: 54, height: 10, rx: 4, fill: "#1E2022"}, cupG);
  const stY = Math.sin((opts.t || 0) * 3) * 6;
  el("path", {d: `M-8,-52 Q-14,-72 -6,-88 M8,-52 Q14,-72 6,-88`, fill: "none", stroke: "#4E6E44", "stroke-width": 4, "stroke-opacity": 0.45, transform: `translate(0,${stY})`}, cupG);

  el("rect", {x: -22, y: -66, width: 44, height: 52, fill: "#C88A5E"}, g);
  el("polygon", {points: "-52,-182 52,-182 44,-64 -44,-64", fill: "#C88A5E"}, g);
  el("polygon", {points: "0,-182 52,-182 44,-64 0,-64", fill: "#1E2022", opacity: 0.14}, g);

  el("polygon", {points: "-56,-172 -62,-248 48,-262 64,-186 48,-168 -48,-168", fill: "#1E2022"}, g);

  // Smug Half-Closed Eyes + Smug Eyebrows
  const b = opts.blink;
  el("rect", {x: -36, y: -140, width: 26, height: 12 * b, rx: 4, fill: "#F4EDE0"}, g);
  el("rect", {x: 10, y: -140, width: 26, height: 12 * b, rx: 4, fill: "#F4EDE0"}, g);
  el("circle", {cx: -23, cy: -134, r: 5 * b, fill: "#1E2022"}, g);
  el("circle", {cx: 23, cy: -134, r: 5 * b, fill: "#1E2022"}, g);
  el("rect", {x: -38, y: -145, width: 30, height: 9, fill: "#C88A5E"}, g);
  el("rect", {x: 8, y: -145, width: 30, height: 9, fill: "#C88A5E"}, g);
  if (opts.smugBrows) {
    el("line", {x1: -38, y1: -152, x2: -10, y2: -158, stroke: "#1E2022", "stroke-width": 4.5, "stroke-linecap": "round"}, g);
    el("line", {x1: 10, y1: -158, x2: 38, y2: -152, stroke: "#1E2022", "stroke-width": 4.5, "stroke-linecap": "round"}, g);
  }

  // 3-State Mouth
  drawMouth3State(g, 0, -90, opts.mouthState, "#1E2022");
  return g;
}

function drawUPABoard(parent, topLabel, mainTxt, accentCol, boardScale) {
  const g = el("g", {transform: `translate(540, 360) scale(${boardScale}) translate(-540, -360)`}, parent);
  el("rect", {x: 140, y: 205, width: 800, height: 310, rx: 14, fill: "#E0A526"}, g);
  el("rect", {x: 162, y: 227, width: 756, height: 266, rx: 10, fill: "#1E2022"}, g);
  el("rect", {x: 220, y: 180, width: 640, height: 54, rx: 10, fill: accentCol}, g);
  const tt = el("text", {x: 540, y: 219, class: "upa-title"}, g);
  tt.textContent = topLabel;
  const mt = el("text", {x: 540, y: 380, class: "upa-body", style: "font-size:42px;"}, g);
  mt.textContent = mainTxt;
}

function rmsToMouthState(rmsVal) {
  if (rmsVal < 0.06) return 0;
  if (rmsVal < 0.24) return 1;
  return 2;
}

window.renderFrame = function(state) {
  const t = state.t;
  const revT = state.reveal_t;
  const dtRev = t - revT;

  const diagLayer = document.getElementById("diagramLayer");
  const charLayer = document.getElementById("charLayer");
  const capLayer = document.getElementById("captionLayer");
  const camWorld = document.getElementById("camWorld");
  const hitFlash = document.getElementById("hitFlash");

  diagLayer.innerHTML = "";
  charLayer.innerHTML = "";
  capLayer.innerHTML = "";

  const bMod = t % 3.0;
  const blink = (bMod > 2.86) ? Math.max(0.10, Math.abs(bMod - 2.93) / 0.07) : 1.0;

  // Active-Speaker Spotlight (Ping-Pong Focus)
  const spk = state.activeSpeaker;
  let zorgScale = 1.0, zorgOp = 0.92, zorgDy = 0;
  let rajScale = 1.0, rajOp = 0.92, rajDy = 0;
  let boardScale = 1.0;

  if (state.inDeadpan) {
    zorgScale = 1.06; zorgOp = 1.0; zorgDy = -4;
    rajScale = 0.95; rajOp = 0.72; rajDy = 0;
  } else if (spk === "zorg") {
    zorgScale = 1.06; zorgOp = 1.0; zorgDy = -4;
    rajScale = 0.95; rajOp = 0.72; rajDy = 0;
  } else if (spk === "raj") {
    rajScale = 1.06; rajOp = 1.0; rajDy = -4;
    zorgScale = 0.95; zorgOp = 0.72; zorgDy = 0;
  } else {
    boardScale = 1.0 + 0.03 * Math.abs(Math.sin(t * 2.5));
  }

  // 3-State Mouth Swap gated strictly to activeSpeaker (closed during DEADPAN_STARE)
  const mState = rmsToMouthState(state.rms);
  const zorgMouth = (spk === "zorg" && !state.inDeadpan) ? mState : 0;
  const rajMouth = (spk === "raj" && !state.inDeadpan) ? mState : 0;
  const breath = Math.sin(t * 2.4) * 2.0;

  if (state.isCover) {
    drawUPABoard(diagLayer, "HOW AI WORKS?!", "TINY ENGINEERS? ☕", "#74C69D", 1.0);
    charLayer.appendChild(drawZorg({x: 295, y: 1020, scale: 1.08, opacity: 1.0, mouthState: 0, blink: 1.0, writing: false, eyesShock: true, t: 1}));
    charLayer.appendChild(drawRaj({x: 785, y: 1020, scale: 1.08, opacity: 1.0, mouthState: 0, blink: 1.0, gestAngle: -10, smugBrows: true, t: 1}));
    const t1 = el("text", {x: 540, y: 140, class: "cover-title", fill: "#E0A526"}, capLayer);
    t1.textContent = "ALIEN VS RAJ!";
  } else {
    let topL = "EARTH REPORT #404", mainT = "HOW DOES AI WORK?", acc = "#74C69D";
    if (state.sceneRole === "raj_bluff") { topL = "RAJ'S THEORY:"; mainT = "1000 TINY ENGINEERS!"; acc = "#E0A526"; }
    else if (state.sceneRole === "zorg_literal") { topL = "ALIEN SCANNER:"; mainT = "[TOKENS] + [MATH]"; acc = "#74C69D"; }
    else if (state.sceneRole === "raj_confident") { topL = "NEXT-WORD PROBABILITY"; mainT = "blue (78%) | clear (14%)"; acc = "#E0A526"; }
    else if (state.sceneRole === "climax_reveal") { topL = "THE TRUTH:"; mainT = "NO BRAIN — JUST PATTERNS!"; acc = "#74C69D"; }
    else if (state.sceneRole === "finale") { topL = "EARTH LOGBOOK:"; mainT = "CONFIDENCE: 100%!"; acc = "#E0A526"; }

    drawUPABoard(diagLayer, topL, mainT, acc, boardScale);
    charLayer.appendChild(drawZorg({
      x: 295, y: 1020 + zorgDy + breath, scale: zorgScale, opacity: zorgOp,
      mouthState: zorgMouth, blink, writing: (spk === "zorg" || state.sceneRole === "finale"),
      eyesShock: (!state.inDeadpan && (state.sceneRole === "zorg_literal" || state.inMeme)),
      eyesUnimpressed: (state.inDeadpan || state.sceneRole === "finale"), t
    }));
    charLayer.appendChild(drawRaj({
      x: 785, y: 1020 + rajDy - breath, scale: rajScale, opacity: rajOp,
      mouthState: rajMouth, blink, gestAngle: (spk === "raj" ? -14 : 0),
      smugBrows: (state.sceneRole === "raj_bluff" || state.sceneRole === "raj_confident"), t
    }));
  }

  // Camera zoom-in on Zorg-7 during MEME_ZOOM (1.06 -> 1.18) or DEADPAN_STARE (1.00 -> 1.06)
  if (!state.isCover && state.inMeme) {
    const zScale = 1.06 + 0.12 * Math.min(1, state.memeProg || 0);
    camWorld.setAttribute("transform", `translate(295, 920) scale(${zScale}) translate(-295, -920)`);
  } else if (!state.isCover && state.inDeadpan) {
    const dScale = 1.00 + 0.06 * Math.min(1, state.deadpanProg || 0);
    camWorld.setAttribute("transform", `translate(295, 920) scale(${dScale}) translate(-295, -920)`);
  } else {
    camWorld.setAttribute("transform", "");
  }

  if (!state.isCover && dtRev >= 0 && dtRev < 0.14) {
    hitFlash.setAttribute("opacity", dtRev < 0.07 ? "0.52" : "0");
  } else {
    hitFlash.setAttribute("opacity", "0");
  }

  // Word-Synced Hinglish Karaoke Subtitles at Y=1480px (4-word chunks, #FFE600 active word)
  if (!state.isCover && state.captionWords && state.captionWords.length > 0) {
    const cg = el("g", {}, capLayer);
    const txt = el("text", {x: 540, y: 1510, class: "cap-text"}, cg);
    state.captionWords.forEach((w, idx) => {
      const isSpoken = (t >= w.start && t <= w.end);
      const sp = el("tspan", {fill: isSpoken ? "#FFE600" : "#FFFFFF"}, txt);
      sp.textContent = (idx > 0 ? " " : "") + w.word;
    });
  }
};
</script>
</body>
</html>
"""


def get_chunk_for_time(scenes, t):
    for sc in scenes:
        if sc["scene_start"] <= t <= sc["scene_end"]:
            words = sc["words"]
            for i in range(0, len(words), 4):
                chunk = words[i : i + 4]
                c_start = chunk[0]["start"]
                c_end = chunk[-1]["end"] + 0.16
                if c_start <= t <= c_end:
                    return sc, chunk, c_start
            return sc, [], t
    return scenes[-1], [], t


def stitch_qa_sheet(frame_paths, out_path):
    subprocess.run(
        [
            "ffmpeg", "-y",
            *[arg for p in frame_paths for arg in ("-i", p)],
            "-filter_complex",
            "xstack=inputs=12:layout=0_0|w0_0|w0+w1_0|w0+w1+w2_0|w0+w1+w2+w3_0|w0+w1+w2+w3+w4_0|0_h0|w0_h0|w0+w1_h0|w0+w1+w2_h0|w0+w1+w2+w3_h0|w0+w1+w2+w3+w4_h0,scale=1920:-1",
            out_path,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def eval_visual_cues(visual_cues, t):
    in_meme, meme_prog = False, 0.0
    in_deadpan, deadpan_prog = False, 0.0
    for vc in visual_cues:
        if vc["start_s"] <= t <= vc["end_s"]:
            prog = (t - vc["start_s"]) / max(0.1, vc["end_s"] - vc["start_s"])
            if vc.get("type") == "MEME_ZOOM":
                in_meme, meme_prog = True, prog
            elif vc.get("type") == "DEADPAN_STARE":
                in_deadpan, deadpan_prog = True, prog
    return in_meme, meme_prog, in_deadpan, deadpan_prog


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--qa-only", action="store_true")
    args = parser.parse_args()

    os.makedirs(RENDERS_DIR, exist_ok=True)
    with open(TIMING_PATH, "r", encoding="utf-8") as f:
        timing = json.load(f)

    with open(STAGE_HTML, "w", encoding="utf-8") as f:
        f.write(HTML_TEMPLATE)

    total_dur = timing["total_duration"]
    fps = timing["fps"]
    reveal_t = timing["reveal_t"]
    scenes = timing["scenes"]
    visual_cues = timing.get("visual_cues", [])
    rms_arr = timing["lip_sync_rms"]
    n_frames = int(round(total_dur * fps))

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1920})
        page.goto(f"file:///{STAGE_HTML.replace(os.sep, '/')}")

        if args.qa_only:
            qa_times = [
                round(scenes[0]["scene_start"] + 0.8, 2),
                round(scenes[0]["scene_end"] - 0.5, 2),
                round(scenes[1]["scene_start"] + 0.7, 2),
                round(scenes[1]["scene_end"] - 0.5, 2),
                round(scenes[2]["scene_start"] + 0.7, 2),
                round(scenes[2]["scene_end"] - 0.5, 2),
                round(scenes[3]["scene_start"] + 0.7, 2),
                round(scenes[3]["scene_end"] - 0.5, 2),
                round(reveal_t + 0.02, 2),
                round(scenes[4]["scene_end"] - 0.5, 2),
                round(scenes[5]["scene_start"] + 0.8, 2),
                round(scenes[5]["scene_end"] - 1.1, 2),
            ]
            tmp_frames = []
            for idx, qt in enumerate(qa_times):
                fidx = min(len(rms_arr) - 1, max(0, int(round(qt * fps))))
                sc, chunk, c_start = get_chunk_for_time(scenes, qt)
                in_meme, meme_prog, in_deadpan, deadpan_prog = eval_visual_cues(visual_cues, qt)
                page.evaluate(
                    "(s) => window.renderFrame(s)",
                    {
                        "t": qt, "reveal_t": reveal_t, "rms": rms_arr[fidx],
                        "sceneRole": sc["role"], "activeSpeaker": sc["speaker"],
                        "inMeme": in_meme, "memeProg": meme_prog,
                        "inDeadpan": in_deadpan, "deadpanProg": deadpan_prog,
                        "captionWords": chunk, "chunkStart": c_start, "isCover": False,
                    },
                )
                fp = os.path.join(RENDERS_DIR, f"_qa_{idx:02d}.png")
                page.screenshot(path=fp)
                tmp_frames.append(fp)

            stitch_qa_sheet(tmp_frames, PRE_QA_PNG)
            for fp in tmp_frames:
                os.remove(fp)

            page.evaluate(
                "(s) => window.renderFrame(s)",
                {"t": reveal_t, "reveal_t": reveal_t, "rms": 0.0, "sceneRole": "finale", "activeSpeaker": "narrator", "captionWords": [], "chunkStart": 0, "isCover": True},
            )
            page.screenshot(path=COVER_PNG)
            browser.close()
            print(f"Pre-render QA saved: {PRE_QA_PNG}")
            print(f"Cover saved: {COVER_PNG}")
            return

        ff_cmd = [
            "ffmpeg", "-y",
            "-f", "image2pipe", "-vcodec", "png", "-r", str(fps), "-i", "-",
            "-i", timing["master_wav"],
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-g", "15", "-bf", "0", "-preset", "medium", "-crf", "16",
            "-c:a", "aac", "-b:a", "192k", "-shortest",
            FINAL_MP4,
        ]
        with open(FFMPEG_LOG, "w", encoding="utf-8") as logf:
            proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=logf)
            for fidx in range(n_frames):
                t = fidx / fps
                rms = rms_arr[min(fidx, len(rms_arr) - 1)]
                sc, chunk, c_start = get_chunk_for_time(scenes, t)
                in_meme, meme_prog, in_deadpan, deadpan_prog = eval_visual_cues(visual_cues, t)
                page.evaluate(
                    "(s) => window.renderFrame(s)",
                    {
                        "t": t, "reveal_t": reveal_t, "rms": rms,
                        "sceneRole": sc["role"], "activeSpeaker": sc["speaker"],
                        "inMeme": in_meme, "memeProg": meme_prog,
                        "inDeadpan": in_deadpan, "deadpanProg": deadpan_prog,
                        "captionWords": chunk, "chunkStart": c_start, "isCover": False,
                    },
                )
                proc.stdin.write(page.screenshot(type="png"))
            proc.stdin.close()
            ret = proc.wait()
            if ret != 0:
                raise RuntimeError(f"FFmpeg failed ({ret}); see {FFMPEG_LOG}")

        browser.close()
        print(f"Rendered {n_frames} frames -> {FINAL_MP4}")


if __name__ == "__main__":
    main()
