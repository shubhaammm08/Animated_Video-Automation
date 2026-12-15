"""
100% Open-Source UPA News Retention Renderer for Project 27 (Dec 14, 2026 Top 10 Headlines):
- Virtual Camera Rig: WIDE (1.00), PUNCH_LEFT/RIGHT (1.22 -> 1.26), EXTREME_SHOCK (1.42)
- 4-Layer Procedural Character Rig (breathing bob, RMS head tilt, 100ms auto-blink, prop motion)
- Respectful neutral expression on Gansu earthquake line (RESPECTFUL_DIP)
- Spring-animated (easeOutBack) PiP Receipt Stickers (azure_outage, kohli_geminids, cepa_deal, tiger_chase)
- Top-right EARTH REPORT #406 badge + Y=1400 stage-floor mask + single-line 3-word captions at Y=1520px
"""
import argparse
import json
import os
import subprocess
from playwright.sync_api import sync_playwright

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TIMING_PATH = os.path.join(BASE_DIR, "assets", "audio", "timing.json")
LORE_PATH = os.path.join(BASE_DIR, "lore.json")
STAGE_HTML = os.path.join(BASE_DIR, "stage.html")
RENDERS_DIR = os.path.join(BASE_DIR, "renders", "final")
FINAL_MP4 = os.path.join(RENDERS_DIR, "dec14-news-upa-9x16.mp4")
PRE_QA_PNG = os.path.join(RENDERS_DIR, "pre_render_12frame_qa.png")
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
    font-size: 32px;
    text-anchor: middle;
    fill: #1E2022;
  }
  .upa-body {
    font-family: 'Montserrat', 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 800;
    font-size: 38px;
    text-anchor: middle;
    fill: #F4EDE0;
  }
  .lore-txt {
    font-family: 'Montserrat', 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 900;
    font-size: 25px;
    text-anchor: middle;
  }
  .cover-title {
    font-family: 'Montserrat', 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 900;
    font-size: 82px;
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
  <defs>
    <filter id="pipShadow" x="-15%" y="-15%" width="130%" height="130%">
      <feDropShadow dx="0" dy="10" stdDeviation="10" flood-color="#000000" flood-opacity="0.35"/>
    </filter>
  </defs>
  <g id="bgLayer">
    <rect width="1080" height="1920" fill="#F4EDE0"/>
    <rect x="-40" y="170" width="520" height="1230" fill="#EAE0CC"/>
    <circle cx="820" cy="460" r="240" fill="#E0A526" opacity="0.24"/>
    <rect x="0" y="1350" width="1080" height="570" fill="#4E6E44" opacity="0.16"/>
    <rect x="0" y="1400" width="1080" height="520" fill="#1E2022"/>
  </g>

  <g id="camWorld">
    <g id="ambientLayer"></g>
    <g id="diagramLayer"></g>
    <g id="charLayer"></g>
    <g id="pipLayer"></g>
  </g>

  <rect id="hitFlash" width="1080" height="1920" fill="#FFFDF5" opacity="0" pointer-events="none"/>
  <g id="hudLayer"></g>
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

function easeOutBack(t) {
  const c1 = 1.70158, c3 = c1 + 1;
  return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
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

function drawAmbientBG(parent, t, isScanning) {
  const seeds = [[140, 620, 0.7], [310, 480, 1.1], [540, 740, 0.9], [720, 560, 1.3], [910, 680, 0.8], [240, 960, 1.0], [840, 940, 1.2]];
  seeds.forEach(([bx, by, spd], i) => {
    const px = bx + Math.sin(t * spd + i) * 18;
    const py = by - ((t * 16 * spd + i * 40) % 180);
    el("circle", {cx: px, cy: py, r: 4 + (i % 3), fill: "#E0A526", opacity: 0.22}, parent);
  });
  if (isScanning) {
    for (let r = 0; r < 2; r++) {
      const prog = ((t * 1.4 + r * 0.5) % 1.0);
      el("circle", {
        cx: 295, cy: 900, r: 120 + prog * 180,
        fill: "none", stroke: "#74C69D", "stroke-width": 4,
        opacity: (1 - prog) * 0.40
      }, parent);
    }
  }
}

function drawZorg(opts) {
  const g = el("g", {
    transform: `translate(${opts.x},${opts.y}) scale(${opts.scale})`,
    opacity: opts.opacity
  });
  el("polygon", {points: "-125,270 -55,-20 55,-20 125,270", fill: "#C4A77D"}, g);
  el("polygon", {points: "-55,-20 0,68 55,-20 35,-20 0,32 -35,-20", fill: "#A3855C"}, g);
  el("circle", {cx: 0, cy: 105, r: 7, fill: "#4E6E44"}, g);
  el("circle", {cx: 0, cy: 155, r: 7, fill: "#4E6E44"}, g);

  const clipRise = opts.readingScanner ? -12 : 0;
  const clipRot = opts.writing ? Math.sin((opts.t || 0) * 14) * 6 : 0;
  const clipG = el("g", {transform: `translate(96, ${85 + clipRise}) rotate(${clipRot})`}, g);
  el("rect", {x: -36, y: -55, width: 72, height: 96, rx: 6, fill: "#8D5B34"}, clipG);
  el("rect", {x: -28, y: -42, width: 56, height: 74, fill: "#F4EDE0"}, clipG);
  el("rect", {x: -14, y: -62, width: 28, height: 14, rx: 3, fill: "#1E2022"}, clipG);
  el("line", {x1: -18, y1: -22, x2: 18, y2: -22, stroke: "#4E6E44", "stroke-width": 4}, clipG);
  el("line", {x1: -18, y1: -4, x2: 12, y2: -4, stroke: "#1E2022", "stroke-width": 4}, clipG);

  const headG = el("g", {transform: `translate(0,-66) rotate(${opts.headTilt || 0}) translate(0,66)`}, g);
  el("rect", {x: -22, y: -68, width: 44, height: 54, fill: "#74C69D"}, headG);
  el("polygon", {points: "-54,-180 54,-180 42,-66 -42,-66", fill: "#74C69D"}, headG);
  el("polygon", {points: "0,-180 54,-180 42,-66 0,-66", fill: "#1E2022", opacity: 0.14}, headG);

  const b = opts.blink;
  const eyeR = opts.eyesShock ? 17 : 14;
  el("ellipse", {cx: -22, cy: -136, rx: eyeR, ry: eyeR * b, fill: "#F4EDE0"}, headG);
  el("ellipse", {cx: 22, cy: -136, rx: eyeR, ry: eyeR * b, fill: "#F4EDE0"}, headG);
  el("circle", {cx: -20, cy: -136, r: (opts.eyesShock ? 4.5 : 6) * b, fill: "#1E2022"}, headG);
  el("circle", {cx: 20, cy: -136, r: (opts.eyesShock ? 4.5 : 6) * b, fill: "#1E2022"}, headG);
  if (opts.eyesUnimpressed) {
    el("rect", {x: -38, y: -154, width: 32, height: 18, fill: "#74C69D"}, headG);
    el("rect", {x: 6, y: -154, width: 32, height: 18, fill: "#74C69D"}, headG);
    el("line", {x1: -36, y1: -136, x2: -8, y2: -136, stroke: "#1E2022", "stroke-width": 4, "stroke-linecap": "round"}, headG);
    el("line", {x1: 8, y1: -136, x2: 36, y2: -136, stroke: "#1E2022", "stroke-width": 4, "stroke-linecap": "round"}, headG);
  }

  el("path", {d: "M0,-104 Q-26,-116 -44,-92 Q-24,-84 0,-96 Q24,-84 44,-92 Q26,-116 0,-104 Z", fill: "#2B2118"}, headG);
  drawMouth3State(headG, 0, -78, opts.mouthState, "#1E2022");

  const antBob = opts.mouthState > 0 ? Math.sin((opts.t || 0) * 18) * 5 : 0;
  const antG = el("g", {transform: `translate(0,-225) rotate(${antBob}) translate(0,225)`}, headG);
  el("line", {x1: -22, y1: -225, x2: -32, y2: -285, stroke: "#74C69D", "stroke-width": 7, "stroke-linecap": "round"}, antG);
  el("circle", {cx: -32, cy: -288, r: 10, fill: "#E0A526"}, antG);
  el("line", {x1: 22, y1: -225, x2: 32, y2: -285, stroke: "#74C69D", "stroke-width": 7, "stroke-linecap": "round"}, antG);
  el("circle", {cx: 32, cy: -288, r: 10, fill: "#E0A526"}, antG);

  el("polygon", {points: "-48,-178 -34,-236 34,-236 48,-178", fill: "#6B4423"}, headG);
  el("rect", {x: -74, y: -182, width: 148, height: 14, rx: 6, fill: "#523218"}, headG);
  el("rect", {x: -46, y: -194, width: 92, height: 12, fill: "#E0A526"}, headG);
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

  const cupTilt = (opts.mouthState === 0) ? 5 : -3;
  const cupG = el("g", {transform: `translate(-105, 85) rotate(${(opts.gestAngle || 0) + cupTilt})`}, g);
  el("polygon", {points: "-24,-34 24,-34 18,36 -18,36", fill: "#F4EDE0"}, cupG);
  el("rect", {x: -22, y: -12, width: 44, height: 22, fill: "#4E6E44"}, cupG);
  el("rect", {x: -27, y: -42, width: 54, height: 10, rx: 4, fill: "#1E2022"}, cupG);
  const stY = Math.sin((opts.t || 0) * 3) * 6;
  el("path", {d: `M-8,-52 Q-14,-72 -6,-88 M8,-52 Q14,-72 6,-88`, fill: "none", stroke: "#4E6E44", "stroke-width": 4, "stroke-opacity": 0.45, transform: `translate(0,${stY})`}, cupG);

  const headG = el("g", {transform: `translate(0,-66) rotate(${opts.headTilt || 0}) translate(0,66)`}, g);
  el("rect", {x: -22, y: -66, width: 44, height: 52, fill: "#C88A5E"}, headG);
  el("polygon", {points: "-52,-182 52,-182 44,-64 -44,-64", fill: "#C88A5E"}, headG);
  el("polygon", {points: "0,-182 52,-182 44,-64 0,-64", fill: "#1E2022", opacity: 0.14}, headG);
  el("polygon", {points: "-56,-172 -62,-248 48,-262 64,-186 48,-168 -48,-168", fill: "#1E2022"}, headG);

  const b = opts.blink;
  el("rect", {x: -36, y: -140, width: 26, height: 12 * b, rx: 4, fill: "#F4EDE0"}, headG);
  el("rect", {x: 10, y: -140, width: 26, height: 12 * b, rx: 4, fill: "#F4EDE0"}, headG);
  el("circle", {cx: -23, cy: -134, r: 5 * b, fill: "#1E2022"}, headG);
  el("circle", {cx: 23, cy: -134, r: 5 * b, fill: "#1E2022"}, headG);
  el("rect", {x: -38, y: -145, width: 30, height: 9, fill: "#C88A5E"}, headG);
  el("rect", {x: 8, y: -145, width: 30, height: 9, fill: "#C88A5E"}, headG);
  if (opts.smugBrows) {
    el("line", {x1: -38, y1: -152, x2: -10, y2: -158, stroke: "#1E2022", "stroke-width": 4.5, "stroke-linecap": "round"}, headG);
    el("line", {x1: 10, y1: -158, x2: 38, y2: -152, stroke: "#1E2022", "stroke-width": 4.5, "stroke-linecap": "round"}, headG);
  }

  drawMouth3State(headG, 0, -90, opts.mouthState, "#1E2022");
  return g;
}

function drawUPABoard(parent, topLabel, mainTxt, accentCol, boardScale) {
  const g = el("g", {transform: `translate(540, 425) scale(${boardScale}) translate(-540, -425)`}, parent);
  el("rect", {x: 120, y: 275, width: 840, height: 275, rx: 14, fill: "#E0A526"}, g);
  el("rect", {x: 142, y: 297, width: 796, height: 231, rx: 10, fill: "#1E2022"}, g);
  el("rect", {x: 190, y: 250, width: 700, height: 54, rx: 10, fill: accentCol}, g);
  const tt = el("text", {x: 540, y: 288, class: "upa-title"}, g);
  tt.textContent = topLabel;
  const mt = el("text", {x: 540, y: 440, class: "upa-body"}, g);
  mt.textContent = mainTxt;
}

function drawPipSticker(parent, propName, progress, speaker) {
  if (!propName || progress <= 0) return;
  const s = 0.88 * Math.max(0.01, easeOutBack(Math.min(1.0, progress * 3.5)));
  const cx = (speaker === "raj") ? 300 : 780;
  const cy = 650;
  const g = el("g", {
    transform: `translate(${cx}, ${cy}) rotate(-7) scale(${s})`,
    filter: "url(#pipShadow)"
  }, parent);
  el("rect", {x: -130, y: -120, width: 260, height: 240, rx: 16, fill: "#FFFFFF"}, g);
  el("rect", {x: -116, y: -106, width: 232, height: 170, rx: 10, fill: "#1E2022"}, g);
  let label = "HEADLINE";
  if (propName === "azure_outage") {
    label = "300 FLIGHTS";
    el("polygon", {points: "-60,-10 50,-40 30,0 50,30 -60,0", fill: "#74C69D"}, g);
    el("line", {x1: -45, y1: -55, x2: 45, y2: 35, stroke: "#D9534F", "stroke-width": 12, "stroke-linecap": "round"}, g);
    el("line", {x1: 45, y1: -55, x2: -45, y2: 35, stroke: "#D9534F", "stroke-width": 12, "stroke-linecap": "round"}, g);
  } else if (propName === "kohli_geminids") {
    label = "86TH TON | 150/HR";
    const t1 = el("text", {x: 0, y: -30, class: "upa-body", style: "font-size:34px; fill:#E0A526;"}, g);
    t1.textContent = "56TH ODI";
    const t2 = el("text", {x: 0, y: 18, class: "upa-body", style: "font-size:26px; fill:#74C69D;"}, g);
    t2.textContent = "GEMINIDS PEAK";
  } else if (propName === "cepa_deal") {
    label = "$48B CEPA 2030";
    el("rect", {x: -85, y: -55, width: 170, height: 34, rx: 6, fill: "#74C69D"}, g);
    el("rect", {x: -85, y: -8, width: 125, height: 34, rx: 6, fill: "#E0A526"}, g);
  } else {
    label = "TIGER SAFE!";
    el("circle", {cx: 0, cy: -25, r: 42, fill: "#E0A526"}, g);
    el("circle", {cx: -14, cy: -32, r: 6, fill: "#1E2022"}, g);
    el("circle", {cx: 14, cy: -32, r: 6, fill: "#1E2022"}, g);
    el("polygon", {points: "-10,-15 10,-15 0,-5", fill: "#1E2022"}, g);
  }
  const lb = el("text", {x: 0, y: 102, class: "lore-txt", fill: "#1E2022"}, g);
  lb.textContent = label;
}

function drawLoreBadge(parent, lore, isChaos) {
  const g = el("g", {transform: "translate(840, 74)"}, parent);
  el("rect", {x: -195, y: -32, width: 390, height: 64, rx: 14, fill: isChaos ? "#D9534F" : "#1E2022", stroke: "#E0A526", "stroke-width": 4}, g);
  const txt = el("text", {x: 0, y: 10, class: "lore-txt", fill: "#FFFFFF"}, g);
  txt.textContent = isChaos ? "CHAOS LEVEL: 100%" : `${lore.series_title} #${lore.episode_number} | DEC 14`;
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

  const ambLayer = document.getElementById("ambientLayer");
  const diagLayer = document.getElementById("diagramLayer");
  const charLayer = document.getElementById("charLayer");
  const pipLayer = document.getElementById("pipLayer");
  const hudLayer = document.getElementById("hudLayer");
  const capLayer = document.getElementById("captionLayer");
  const camWorld = document.getElementById("camWorld");
  const hitFlash = document.getElementById("hitFlash");

  ambLayer.innerHTML = "";
  diagLayer.innerHTML = "";
  charLayer.innerHTML = "";
  pipLayer.innerHTML = "";
  hudLayer.innerHTML = "";
  capLayer.innerHTML = "";

  drawAmbientBG(ambLayer, t, state.sceneRole === "hook_cloud" || state.sceneRole === "zorg_tiger");

  const bMod = t % 3.4;
  const blink = (bMod < 0.10) ? 0.12 : 1.0;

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
  }

  const mState = rmsToMouthState(state.rms);
  const zorgMouth = (spk === "zorg" && !state.inDeadpan) ? mState : 0;
  const rajMouth = (spk === "raj" && !state.inDeadpan) ? mState : 0;
  const zorgTilt = (spk === "zorg" && !state.inDeadpan && state.sceneRole !== "zorg_quake" && state.rms > 0.35) ? state.rms * 3.5 * Math.sin(2 * Math.PI * 6.0 * t) : 0;
  const rajTilt = (spk === "raj" && !state.inDeadpan && state.rms > 0.35) ? state.rms * 3.5 * Math.sin(2 * Math.PI * 6.0 * t) : 0;

  const zorgBob = 3.0 * Math.sin(2 * Math.PI * 1.4 * t);
  const rajBob = 3.0 * Math.sin(2 * Math.PI * 1.4 * t + 1.5);

  if (state.isCover) {
    drawUPABoard(diagLayer, "DEC 14: EARTH'S WILDEST DAY", "10 HEADLINES IN 30S!", "#74C69D", 1.0);
    charLayer.appendChild(drawZorg({x: 295, y: 1020, scale: 1.08, opacity: 1.0, mouthState: 0, blink: 1.0, writing: false, eyesShock: true, t: 1}));
    charLayer.appendChild(drawRaj({x: 785, y: 1020, scale: 1.08, opacity: 1.0, mouthState: 0, blink: 1.0, gestAngle: -10, smugBrows: true, t: 1}));
    const t1 = el("text", {x: 540, y: 140, class: "cover-title", fill: "#E0A526"}, capLayer);
    t1.textContent = "EARTH REPORT #406";
  } else {
    drawUPABoard(diagLayer, state.cardTop, state.cardMain, state.cardAccent, boardScale);
    charLayer.appendChild(drawZorg({
      x: 295, y: 1020 + zorgDy + zorgBob, scale: zorgScale, opacity: zorgOp,
      mouthState: zorgMouth, blink, headTilt: zorgTilt,
      writing: (state.sceneRole === "finale_zorg" || state.sceneRole === "hook_cloud"),
      readingScanner: (state.sceneRole === "hook_cloud" || state.sceneRole === "zorg_global"),
      eyesShock: (!state.inDeadpan && state.sceneRole !== "zorg_quake" && (state.sceneRole === "hook_cloud" || state.sceneRole === "zorg_tiger")),
      eyesUnimpressed: (state.inDeadpan || state.sceneRole === "finale_zorg"), t
    }));
    charLayer.appendChild(drawRaj({
      x: 785, y: 1020 + rajDy + rajBob, scale: rajScale, opacity: rajOp,
      mouthState: rajMouth, blink, headTilt: rajTilt,
      gestAngle: (spk === "raj" ? -12 : 0),
      smugBrows: (spk === "raj" && state.sceneRole !== "zorg_quake"), t
    }));

    if (state.pipProp) {
      drawPipSticker(pipLayer, state.pipProp, state.pipProg || 0, spk);
    }
    if (state.lore) {
      drawLoreBadge(hudLayer, state.lore, state.sceneRole === "finale_zorg" || state.sceneRole === "finale_loop");
    }
    el("rect", {x: 0, y: 1400, width: 1080, height: 520, fill: "#1E2022"}, hudLayer);
  }

  if (!state.isCover) {
    if (state.shotMode === "EXTREME_SHOCK") {
      camWorld.setAttribute("transform", "translate(295, 860) scale(1.42) translate(-295, -860)");
    } else if (state.shotMode === "PUNCH_LEFT") {
      const s = 1.15 + 0.08 * Math.min(1, state.shotProg || 0);
      camWorld.setAttribute("transform", `translate(330, 920) scale(${s}) translate(-330, -920)`);
    } else if (state.shotMode === "PUNCH_RIGHT") {
      const s = 1.22 + 0.04 * Math.min(1, state.shotProg || 0);
      camWorld.setAttribute("transform", `translate(750, 920) scale(${s}) translate(-750, -920)`);
    } else {
      camWorld.setAttribute("transform", "");
    }
  } else {
    camWorld.setAttribute("transform", "");
  }

  if (!state.isCover && dtRev >= 0 && dtRev < 0.14) {
    hitFlash.setAttribute("opacity", dtRev < 0.07 ? "0.52" : "0");
  } else {
    hitFlash.setAttribute("opacity", "0");
  }

  if (!state.isCover && state.captionWords && state.captionWords.length > 0) {
    const cg = el("g", {}, capLayer);
    const txt = el("text", {x: 540, y: 1520, class: "cap-text"}, cg);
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
            for i in range(0, len(words), 3):
                chunk = words[i : i + 3]
                c_start = chunk[0]["start"]
                c_end = chunk[-1]["end"] + 0.14
                if c_start <= t <= c_end:
                    return sc, chunk, c_start
            return sc, [], t
    return scenes[-1], [], t


def eval_visual_cues(visual_cues, sc, t):
    in_deadpan, deadpan_prog = False, 0.0
    pip_prop, pip_prog = "", 0.0
    for vc in visual_cues:
        if vc["start_s"] <= t <= vc["end_s"]:
            prog = (t - vc["start_s"]) / max(0.1, vc["end_s"] - vc["start_s"])
            ctype = vc.get("type")
            if ctype == "DEADPAN_STARE":
                in_deadpan, deadpan_prog = True, prog
            elif ctype == "PIP_STICKER":
                pip_prop, pip_prog = vc.get("prop", ""), prog

    sc_elapsed = t - sc["scene_start"]
    sc_dur = max(0.1, sc["scene_dur"])
    shot_mode, shot_prog = "WIDE", 0.0
    if in_deadpan or sc["role"] == "zorg_tiger":
        shot_mode = "EXTREME_SHOCK"
    elif sc["role"] == "hook_cloud":
        shot_mode = "PUNCH_LEFT"
        shot_prog = sc_elapsed / sc_dur
    elif sc["speaker"] == "raj" and sc_dur > 2.2 and sc_elapsed > 0.7:
        shot_mode = "PUNCH_RIGHT"
        shot_prog = (sc_elapsed - 0.7) / max(0.5, sc_dur - 0.7)
    elif sc["speaker"] == "zorg" and sc_dur > 2.2 and sc_elapsed > 0.7 and sc["role"] != "zorg_quake":
        shot_mode = "PUNCH_LEFT"
        shot_prog = (sc_elapsed - 0.7) / max(0.5, sc_dur - 0.7)

    return in_deadpan, deadpan_prog, pip_prop, pip_prog, shot_mode, shot_prog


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


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--qa-only", action="store_true")
    args = parser.parse_args()

    os.makedirs(RENDERS_DIR, exist_ok=True)
    with open(TIMING_PATH, "r", encoding="utf-8") as f:
        timing = json.load(f)
    with open(LORE_PATH, "r", encoding="utf-8") as f:
        lore = json.load(f)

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
            qa_times = [round(total_dur * (i + 0.5) / 12.0, 2) for i in range(12)]
            tmp_frames = []
            for idx, qt in enumerate(qa_times):
                fidx = min(len(rms_arr) - 1, max(0, int(round(qt * fps))))
                sc, chunk, c_start = get_chunk_for_time(scenes, qt)
                in_d, dp, pp, pprog, sm, sp = eval_visual_cues(visual_cues, sc, qt)
                page.evaluate(
                    "(s) => window.renderFrame(s)",
                    {
                        "t": qt, "reveal_t": reveal_t, "rms": rms_arr[fidx],
                        "sceneRole": sc["role"], "activeSpeaker": sc["speaker"],
                        "cardTop": sc["card_top"], "cardMain": sc["card_main"], "cardAccent": sc["card_accent"],
                        "inDeadpan": in_d, "deadpanProg": dp,
                        "pipProp": pp, "pipProg": pprog,
                        "shotMode": sm, "shotProg": sp,
                        "lore": lore,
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
                in_d, dp, pp, pprog, sm, sp = eval_visual_cues(visual_cues, sc, t)
                page.evaluate(
                    "(s) => window.renderFrame(s)",
                    {
                        "t": t, "reveal_t": reveal_t, "rms": rms,
                        "sceneRole": sc["role"], "activeSpeaker": sc["speaker"],
                        "cardTop": sc["card_top"], "cardMain": sc["card_main"], "cardAccent": sc["card_accent"],
                        "inDeadpan": in_d, "deadpanProg": dp,
                        "pipProp": pp, "pipProg": pprog,
                        "shotMode": sm, "shotProg": sp,
                        "lore": lore,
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
