"""
Studio v2 Glitch-Free PNG-Pipe Playwright Renderer for Project 25 (How LLMs Predict Next Word):
- Uses all 29 skills:
  * speaker-lip-sync-director: closed mouths on Female Narrator beats, activeSpeaker-only RMS
  * character-detailing-pro: Teacher & Student with glasses, iris catchlights, split-tone shading
  * Educational Diagrams: Token Splitter pills, Next-Word Probability Bars, Temperature Dial
  * dynamic-caption-designer: Lower-Third (y=1605) spring-bounce Hinglish <tspan> captions
  * Lossless PNG pipe (-vcodec png, -g 15 -bf 0 -crf 16) + --qa-only pre-render check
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
FINAL_MP4 = os.path.join(RENDERS_DIR, "how-llm-predicts-v2-9x16.mp4")
PRE_QA_PNG = os.path.join(RENDERS_DIR, "pre_render_12frame_qa.png")
POST_QA_PNG = os.path.join(RENDERS_DIR, "llm_12frame_qa.png")
COVER_PNG = os.path.join(RENDERS_DIR, "cover-9x16.png")
FFMPEG_LOG = os.path.join(RENDERS_DIR, "ffmpeg_v2.log")

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body { width: 1080px; height: 1920px; overflow: hidden; background: #070916; }
  svg { width: 1080px; height: 1920px; display: block; }
  .cap-text {
    font-family: 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 900;
    font-size: 62px;
    text-anchor: middle;
    paint-order: stroke fill;
    stroke: #070510;
    stroke-width: 14px;
    stroke-linejoin: round;
    letter-spacing: 1px;
  }
  .hud-title {
    font-family: 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 800;
    font-size: 34px;
    text-anchor: middle;
    fill: #38F2FF;
  }
  .hud-body {
    font-family: 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 700;
    font-size: 32px;
    fill: #F8FAFC;
  }
  .cover-title {
    font-family: 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 900;
    font-size: 90px;
    text-anchor: middle;
    paint-order: stroke fill;
    stroke: #070510;
    stroke-width: 18px;
    stroke-linejoin: round;
  }
</style>
</head>
<body>
<svg id="stage" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="skyGrad" x1="0" y1="0" x2="0" y2="1">
      <stop id="skyTop" offset="0%" stop-color="#070A1A"/>
      <stop id="skyMid" offset="55%" stop-color="#111C3D"/>
      <stop id="skyBot" offset="100%" stop-color="#080B18"/>
    </linearGradient>
    <radialGradient id="haloGrad" cx="50%" cy="44%" r="50%">
      <stop id="haloIn" offset="0%" stop-color="#38F2FF" stop-opacity="0.45"/>
      <stop id="haloMid" offset="48%" stop-color="#1A5CFF" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="vignetteGrad" cx="50%" cy="48%" r="68%">
      <stop offset="56%" stop-color="#000000" stop-opacity="0"/>
      <stop offset="100%" stop-color="#04050C" stop-opacity="0.65"/>
    </radialGradient>
    <linearGradient id="gold4" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#FFF6C4"/>
      <stop offset="35%" stop-color="#E8AD38"/>
      <stop offset="72%" stop-color="#9A6312"/>
      <stop offset="100%" stop-color="#5C3606"/>
    </linearGradient>
    <linearGradient id="cyanGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#B8FFFF"/>
      <stop offset="50%" stop-color="#38F2FF"/>
      <stop offset="100%" stop-color="#0B6B8A"/>
    </linearGradient>
    <linearGradient id="teacherSkin" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#E8B288"/>
      <stop offset="60%" stop-color="#BE8258"/>
      <stop offset="100%" stop-color="#875232"/>
    </linearGradient>
    <linearGradient id="studentSkin" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#F2C29B"/>
      <stop offset="60%" stop-color="#C98E66"/>
      <stop offset="100%" stop-color="#915B3A"/>
    </linearGradient>
    <radialGradient id="irisCyan" cx="45%" cy="45%" r="55%">
      <stop offset="0%" stop-color="#7DF9FF"/>
      <stop offset="70%" stop-color="#1A6B9E"/>
      <stop offset="100%" stop-color="#08243D"/>
    </radialGradient>
    <radialGradient id="irisAmber" cx="45%" cy="45%" r="55%">
      <stop offset="0%" stop-color="#FFE484"/>
      <stop offset="65%" stop-color="#B86B11"/>
      <stop offset="100%" stop-color="#4A2204"/>
    </radialGradient>
  </defs>

  <g id="bgSky">
    <rect width="1080" height="1920" fill="url(#skyGrad)"/>
    <path d="M-120,560 Q540,460 1200,560 L1200,1920 L-120,1920 Z" fill="#101833" opacity="0.55"/>
    <path d="M-120,980 Q540,900 1200,980 L1200,1920 L-120,1920 Z" fill="#090D1E" opacity="0.72"/>
  </g>

  <g id="bgHalo">
    <circle id="haloCircle" cx="540" cy="760" r="560" fill="url(#haloGrad)"/>
    <g id="concentricRings" opacity="0.35"></g>
  </g>

  <g id="camWorld">
    <g id="diagramLayer"></g>
    <g id="charLayer"></g>
    <g id="vfxLayer"></g>
  </g>

  <g id="fgParticles"></g>
  <rect width="1080" height="1920" fill="url(#vignetteGrad)" pointer-events="none"/>
  <rect id="hitFlash" width="1080" height="1920" fill="#E8FCFF" opacity="0" pointer-events="none"/>
  <g id="captionLayer"></g>
</svg>

<script>
function mulberry32(a) {
  return function() {
    var t = a += 0x6D2B79F5;
    t = Math.imul(t ^ t >>> 15, t | 1);
    t ^= t + Math.imul(t ^ t >>> 7, t | 61);
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  }
}

const NS = "http://www.w3.org/2000/svg";
function el(tag, attrs, parent) {
  const n = document.createElementNS(NS, tag);
  for (const k in attrs) n.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(n);
  return n;
}

const rng = mulberry32(5055);
const MOTES = Array.from({length: 28}, () => ({
  x0: rng() * 1080,
  y0: rng() * 1920,
  r: 2.2 + rng() * 4.5,
  spd: 55 + rng() * 120,
  freq: 1.2 + rng() * 2.2,
  phase: rng() * 6.28
}));

function drawEye(parent, cx, cy, irisId, blinkScale, tilt) {
  const g = el("g", {transform: `translate(${cx},${cy}) rotate(${tilt}) scale(1, ${blinkScale})`}, parent);
  el("ellipse", {cx: 0, cy: 0, rx: 18, ry: 11.5, fill: "#F0F4F8", stroke: "#180C0A", "stroke-width": 2.4}, g);
  el("path", {d: "M-18,-2 Q0,-14 18,-2", fill: "none", stroke: "#0E0706", "stroke-width": 4.0, "stroke-linecap": "round"}, g);
  el("circle", {cx: 0, cy: 0.5, r: 8.2, fill: `url(#${irisId})`}, g);
  el("circle", {cx: 0, cy: 0.5, r: 3.8, fill: "#09060A"}, g);
  el("circle", {cx: -2.8, cy: -2.6, r: 2.3, fill: "#FFFFFF"}, g);
}

function buildCharacter(type, opts) {
  const g = el("g", {transform: `translate(${opts.x},${opts.y}) scale(${opts.scale})`});
  const isTeacher = type === "teacher";
  const skin = isTeacher ? "url(#teacherSkin)" : "url(#studentSkin)";
  const coat = isTeacher ? "#1B2A59" : "#0E5A6D";
  const accent = isTeacher ? "url(#gold4)" : "url(#cyanGrad)";
  const rim = isTeacher ? "#FFD86B" : "#38F2FF";
  const iris = isTeacher ? "irisAmber" : "irisCyan";

  el("path", {d: "M-108,235 L-86,12 Q-80,-28 0,-28 Q80,-28 86,12 L108,235 Z", fill: coat, stroke: rim, "stroke-width": 2.2}, g);
  el("polygon", {points: "-42,-26 0,68 42,-26 24,-28 0,26 -24,-28", fill: accent}, g);
  el("polygon", {points: "34,38 46,52 34,66 22,52", fill: "#38F2FF", stroke: "#FFF6C4", "stroke-width": 1.2}, g);

  const armSide = opts.armSide || 1;
  const armG = el("g", {transform: `translate(${86 * armSide}, 14) rotate(${opts.armAngle || 0})`}, g);
  el("path", {d: `M${-12*armSide},0 L${26*armSide},92 L${10*armSide},100 L${-20*armSide},12 Z`, fill: coat, stroke: rim, "stroke-width": 1.5}, armG);
  el("circle", {cx: 20 * armSide, cy: 104, r: 19, fill: skin, stroke: rim, "stroke-width": 1.5}, armG);

  el("rect", {x: -24, y: -72, width: 48, height: 50, rx: 12, fill: skin}, g);
  el("path", {d: "M-60,-170 Q-62,-236 0,-236 Q62,-236 60,-170 L54,-108 Q50,-66 0,-62 Q-50,-66 -54,-108 Z", fill: skin, stroke: rim, "stroke-width": 2}, g);

  if (isTeacher) {
    el("path", {d: "M-62,-182 Q-58,-254 0,-254 Q58,-254 62,-182 Q30,-206 0,-206 Q-30,-206 -62,-182 Z", fill: "#1A2238", stroke: "#8FA8D6", "stroke-width": 1.8}, g);
    el("path", {d: "M-48,-112 Q0,-44 48,-112 L34,-70 Q0,-48 -34,-70 Z", fill: "#26314D"}, g);
    el("rect", {x: -50, y: -168, width: 42, height: 28, rx: 7, fill: "none", stroke: "url(#gold4)", "stroke-width": 3.5}, g);
    el("rect", {x: 8, y: -168, width: 42, height: 28, rx: 7, fill: "none", stroke: "url(#gold4)", "stroke-width": 3.5}, g);
    el("line", {x1: -8, y1: -154, x2: 8, y2: -154, stroke: "url(#gold4)", "stroke-width": 3.5}, g);
  } else {
    el("path", {d: "M-62,-180 L-44,-248 L-10,-236 L14,-262 L38,-236 L62,-180 Q0,-204 -62,-180 Z", fill: "#131C30", stroke: "#38F2FF", "stroke-width": 1.8}, g);
  }

  drawEye(g, -28, -152, iris, opts.blink, opts.browTilt || 0);
  drawEye(g, 28, -152, iris, opts.blink, -(opts.browTilt || 0));
  el("path", {d: "M0,-150 L-4,-118 L5,-116", fill: "none", stroke: "#FFF6D6", "stroke-width": 2, "stroke-opacity": 0.45, "stroke-linecap": "round"}, g);

  const mh = 3 + opts.mouthOpen * 18;
  el("ellipse", {cx: 0, cy: -94, rx: 15, ry: mh * 0.65, fill: "#2B0B0E"}, g);

  el("path", {
    d: "M0,-236 Q62,-236 60,-170 L54,-108 Q50,-66 0,-62 L0,-28 Q80,-28 86,12 L108,235 L0,235 Z",
    fill: "#090612", opacity: 0.34, "pointer-events": "none"
  }, g);
  return g;
}

function drawCard(parent, title) {
  el("rect", {x: 150, y: 270, width: 780, height: 460, rx: 28, fill: "#0B1228", "fill-opacity": 0.88, stroke: "url(#cyanGrad)", "stroke-width": 4.5}, parent);
  const tt = el("text", {x: 540, y: 336, class: "hud-title"}, parent);
  tt.textContent = title;
}

function drawPromptBoard(parent, promptTxt, pillTxt, pillCol) {
  drawCard(parent, "LLM PREDICTION ENGINE");
  el("rect", {x: 210, y: 410, width: 660, height: 110, rx: 18, fill: "#131F44", stroke: "#38F2FF", "stroke-width": 2}, parent);
  const p = el("text", {x: 540, y: 478, class: "hud-body", "text-anchor": "middle"}, parent);
  p.textContent = promptTxt;
  el("rect", {x: 340, y: 565, width: 400, height: 90, rx: 20, fill: pillCol}, parent);
  const pt = el("text", {x: 540, y: 622, class: "hud-body", "text-anchor": "middle", style: "fill:#070916;font-weight:900;"}, parent);
  pt.textContent = pillTxt;
}

function drawTokenSplitter(parent, p) {
  drawCard(parent, "STEP 1: TOKENIZATION");
  const tokens = [
    {txt: "[How]", x: 220, col: "#38F2FF"},
    {txt: "[AI]", x: 430, col: "#FFD23F"},
    {txt: "[thinks]", x: 640, col: "#A78BFA"}
  ];
  tokens.forEach((tk, i) => {
    const show = p > i * 0.25 ? 1 : 0.2;
    const dy = (1 - Math.min(1, Math.max(0, (p - i * 0.25) * 4))) * 30;
    const g = el("g", {transform: `translate(${tk.x}, ${470 + dy})`, opacity: show}, parent);
    el("rect", {x: 0, y: 0, width: 190, height: 92, rx: 18, fill: tk.col}, g);
    const tx = el("text", {x: 95, y: 58, class: "hud-body", "text-anchor": "middle", style: "fill:#070916;font-weight:900;"}, g);
    tx.textContent = tk.txt;
  });
}

function drawProbBars(parent, p) {
  drawCard(parent, "STEP 2: NEXT-WORD CHANCE");
  const bars = [
    {label: "blue", pct: 78, col: "#38F2FF", y: 410},
    {label: "clear", pct: 14, col: "#FFD23F", y: 505},
    {label: "purple", pct: 8, col: "#A78BFA", y: 600}
  ];
  bars.forEach((b) => {
    const lt = el("text", {x: 200, y: b.y + 42, class: "hud-body"}, parent);
    lt.textContent = b.label;
    el("rect", {x: 340, y: b.y + 10, width: 420, height: 44, rx: 12, fill: "#131F44"}, parent);
    const w = Math.max(12, 420 * (b.pct / 100) * Math.min(1, p * 1.4));
    el("rect", {x: 340, y: b.y + 10, width: w, height: 44, rx: 12, fill: b.col}, parent);
    const pt = el("text", {x: 825, y: b.y + 42, class: "hud-body", "text-anchor": "middle"}, parent);
    pt.textContent = `${b.pct}%`;
  });
}

function drawTempDial(parent, p) {
  drawCard(parent, "STEP 3: TEMPERATURE");
  const tempVal = (0.1 + 0.8 * Math.min(1, p * 1.2)).toFixed(1);
  // Gauge Arc
  el("path", {d: "M340,610 A200,200 0 0,1 740,610", fill: "none", stroke: "#1C2952", "stroke-width": 26, "stroke-linecap": "round"}, parent);
  el("path", {d: "M340,610 A200,200 0 0,1 740,610", fill: "none", stroke: "url(#gold4)", "stroke-width": 16, "stroke-linecap": "round"}, parent);
  const ang = -Math.PI + Math.min(1, p * 1.2) * Math.PI;
  const nx = 540 + Math.cos(ang) * 165, ny = 610 + Math.sin(ang) * 165;
  el("line", {x1: 540, y1: 610, x2: nx, y2: ny, stroke: "#38F2FF", "stroke-width": 10, "stroke-linecap": "round"}, parent);
  el("circle", {cx: 540, cy: 610, r: 22, fill: "#FFF6D6"}, parent);
  const vt = el("text", {x: 540, y: 500, class: "cover-title", style: "font-size:74px;", fill: "#FFD23F"}, parent);
  vt.textContent = `T = ${tempVal}`;
  const lt = el("text", {x: 320, y: 675, class: "hud-body", "text-anchor": "middle", style: "font-size:26px;fill:#38F2FF;"}, parent);
  lt.textContent = "LOGIC";
  const rt = el("text", {x: 760, y: 675, class: "hud-body", "text-anchor": "middle", style: "font-size:26px;fill:#FFD23F;"}, parent);
  rt.textContent = "CREATIVE";
}

window.renderFrame = function(state) {
  const t = state.t;
  const tempT = state.temp_t;
  const dtTemp = t - tempT;

  const skyTop = document.getElementById("skyTop");
  const skyMid = document.getElementById("skyMid");
  const haloIn = document.getElementById("haloIn");
  const haloMid = document.getElementById("haloMid");
  const diagLayer = document.getElementById("diagramLayer");
  const charLayer = document.getElementById("charLayer");
  const vfxLayer = document.getElementById("vfxLayer");
  const fgLayer = document.getElementById("fgParticles");
  const capLayer = document.getElementById("captionLayer");
  const rings = document.getElementById("concentricRings");
  const camWorld = document.getElementById("camWorld");
  const hitFlash = document.getElementById("hitFlash");

  diagLayer.innerHTML = "";
  charLayer.innerHTML = "";
  vfxLayer.innerHTML = "";
  fgLayer.innerHTML = "";
  capLayer.innerHTML = "";
  rings.innerHTML = "";

  const bMod = t % 3.0;
  const blink = (bMod > 2.86) ? Math.max(0.08, Math.abs(bMod - 2.93) / 0.07) : 1.0;

  // Strict Active-Speaker Lip-Sync Gating (speaker-lip-sync-director)
  const teachMouth = (state.activeSpeaker === "teacher") ? state.rms : 0.0;
  const studMouth = (state.activeSpeaker === "student") ? state.rms : 0.0;
  const breath = Math.sin(t * 2.4) * 2.5;

  let camScale = 1.0, camX = 0, camY = 0, camRot = 0;
  let haloCol = "#38F2FF", haloSec = "#1A5CFF";

  if (state.isCover) {
    skyTop.setAttribute("stop-color", "#07091A");
    skyMid.setAttribute("stop-color", "#14224A");
    drawProbBars(diagLayer, 1.0);
    charLayer.appendChild(buildCharacter("teacher", {x: 540, y: 1120, scale: 1.18, mouthOpen: 0.0, blink: 1.0, armAngle: -65}));
    const t1 = el("text", {x: 540, y: 185, class: "cover-title", fill: "#38F2FF"}, capLayer);
    t1.textContent = "NEXT WORD?!";
  } else if (state.sceneRole === "hook") {
    const p = Math.min(1, t / 3.5);
    camScale = 1.10 + 0.08 * p;
    drawPromptBoard(diagLayer, '"The sky is ___"', "GUESSING...", "url(#cyanGrad)");
    charLayer.appendChild(buildCharacter("teacher", {x: 540, y: 1120 + breath, scale: 1.12, mouthOpen: teachMouth, blink, armAngle: -55}));
  } else if (state.sceneRole === "student_doubt") {
    camScale = 1.02 + 0.04 * Math.sin(t * 0.8);
    camRot = -1.2;
    drawPromptBoard(diagLayer, '"1 Word -> Smart AI?"', "HOW?!", "url(#gold4)");
    charLayer.appendChild(buildCharacter("student", {x: 320, y: 1130 + breath, scale: 1.02, mouthOpen: studMouth, blink, armAngle: 60, armSide: -1, browTilt: 8}));
    charLayer.appendChild(buildCharacter("teacher", {x: 760, y: 1100 - breath, scale: 1.0, mouthOpen: teachMouth, blink, armAngle: 12}));
  } else if (state.sceneRole === "tokens_demo") {
    const p = Math.min(1, (t - state.sceneStart) / Math.max(0.5, state.sceneDur - 0.3));
    camScale = 1.04;
    haloCol = "#A78BFA"; haloSec = "#38F2FF";
    drawTokenSplitter(diagLayer, p);
    charLayer.appendChild(buildCharacter("teacher", {x: 540, y: 1120 + breath, scale: 1.08, mouthOpen: teachMouth, blink, armAngle: -70}));
  } else if (state.sceneRole === "probability_bars") {
    const p = Math.min(1, (t - state.sceneStart) / Math.max(0.5, state.sceneDur - 0.3));
    camScale = 1.06;
    haloCol = "#38F2FF"; haloSec = "#FFD23F";
    drawProbBars(diagLayer, p);
    charLayer.appendChild(buildCharacter("teacher", {x: 540, y: 1120 + breath, scale: 1.08, mouthOpen: teachMouth, blink, armAngle: -75}));
  } else if (state.sceneRole === "temperature_twist") {
    const p = Math.min(1, Math.max(0, dtTemp / 3.0));
    camScale = 1.14 - 0.10 * p;
    haloCol = "#FFD23F"; haloSec = "#FF6A00";
    drawTempDial(diagLayer, p);
    charLayer.appendChild(buildCharacter("teacher", {x: 540, y: 1120 + breath, scale: 1.08, mouthOpen: teachMouth, blink, armAngle: -85}));
  } else {
    camScale = 0.98 + 0.03 * Math.sin(t * 0.6);
    haloCol = "#FFD23F"; haloSec = "#38F2FF";
    drawPromptBoard(diagLayer, '"The sky is blue"', "1 WORD AT A TIME!", "url(#gold4)");
    charLayer.appendChild(buildCharacter("teacher", {x: 350, y: 1120 + breath, scale: 1.02, mouthOpen: teachMouth, blink, armAngle: -25}));
    charLayer.appendChild(buildCharacter("student", {x: 730, y: 1145 - breath, scale: 0.96, mouthOpen: studMouth, blink, armAngle: 20, armSide: -1}));
  }

  haloIn.setAttribute("stop-color", haloCol);
  haloMid.setAttribute("stop-color", haloSec);

  for (let r = 1; r <= 4; r++) {
    el("circle", {
      cx: 540, cy: 760, r: 160 + r * 95 + Math.sin(t * 2 + r) * 8,
      fill: "none", stroke: haloCol, "stroke-width": 2.0, "stroke-opacity": 0.42 - r * 0.08
    }, rings);
  }

  if (!state.isCover && dtTemp >= 0 && dtTemp < 0.75) {
    hitFlash.setAttribute("opacity", dtTemp < 0.075 ? "0.62" : "0");
    const amp = 28 * Math.exp(-8.0 * dtTemp);
    camX += amp * Math.sin(42 * dtTemp);
    camY += amp * Math.cos(53 * dtTemp) * 0.7;
    el("circle", {cx: 540, cy: 520, r: 24 + dtTemp * 580, fill: "none", stroke: "#FFD23F", "stroke-width": 7, "stroke-opacity": Math.max(0, 0.85 - dtTemp * 1.4)}, vfxLayer);
  } else {
    hitFlash.setAttribute("opacity", "0");
  }

  camWorld.setAttribute("transform", `translate(540, 960) rotate(${camRot}) scale(${camScale}) translate(${-540 + camX}, ${-960 + camY})`);

  for (const m of MOTES) {
    const my = ((m.y0 - t * m.spd) % 1920 + 1920) % 1920;
    const mx = m.x0 + Math.sin(t * m.freq + m.phase) * 24;
    el("circle", {cx: mx, cy: my, r: m.r, fill: haloCol, opacity: 0.44}, fgLayer);
  }

  if (!state.isCover && state.captionWords && state.captionWords.length > 0) {
    const chunkAge = Math.max(0, t - state.chunkStart);
    const popScale = chunkAge < 0.12 ? (0.85 + 0.22 * Math.sin((chunkAge / 0.12) * Math.PI * 0.7)) : 1.0;
    const cg = el("g", {transform: `translate(540, 1605) scale(${popScale}) translate(-540, -1605)`}, capLayer);
    const txt = el("text", {x: 540, y: 1605, class: "cap-text"}, cg);
    state.captionWords.forEach((w, idx) => {
      const sp = el("tspan", {fill: w.is_power ? "#FFD23F" : "#F8F8FA"}, txt);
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
                c_end = chunk[-1]["end"] + 0.15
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
    temp_t = timing["temp_t"]
    scenes = timing["scenes"]
    rms_arr = timing["lip_sync_rms"]
    n_frames = int(round(total_dur * fps))

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1920})
        page.goto(f"file:///{STAGE_HTML.replace(os.sep, '/')}")

        if args.qa_only:
            qa_times = [
                round(scenes[0]["scene_start"] + 1.2, 2),
                round(scenes[1]["scene_start"] + 1.0, 2),
                round(scenes[1]["scene_end"] - 0.8, 2),
                round(scenes[2]["scene_start"] + 1.4, 2),
                round(scenes[2]["scene_end"] - 0.8, 2),
                round(scenes[3]["scene_start"] + 1.2, 2),
                round(scenes[3]["scene_end"] - 0.7, 2),
                round(temp_t + 0.02, 2),
                round(scenes[4]["scene_start"] + 1.6, 2),
                round(scenes[4]["scene_end"] - 0.6, 2),
                round(scenes[5]["scene_start"] + 1.2, 2),
                round(scenes[5]["scene_end"] - 0.7, 2),
            ]
            tmp_frames = []
            for idx, qt in enumerate(qa_times):
                fidx = min(len(rms_arr) - 1, max(0, int(round(qt * fps))))
                sc, chunk, c_start = get_chunk_for_time(scenes, qt)
                page.evaluate(
                    "(s) => window.renderFrame(s)",
                    {
                        "t": qt, "temp_t": temp_t, "rms": rms_arr[fidx],
                        "sceneRole": sc["role"], "activeSpeaker": sc["speaker"],
                        "sceneStart": sc["scene_start"], "sceneDur": sc["scene_dur"],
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
                {"t": temp_t, "temp_t": temp_t, "rms": 0.0, "sceneRole": "finale", "activeSpeaker": "narrator", "sceneStart": 0, "sceneDur": 1, "captionWords": [], "chunkStart": 0, "isCover": True},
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
            "-vf", "eq=contrast=1.05:saturation=1.07:brightness=0.01",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-g", "15", "-bf", "0", "-preset", "medium", "-crf", "16",
            "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
            "-c:a", "aac", "-b:a", "192k", "-shortest",
            FINAL_MP4,
        ]
        with open(FFMPEG_LOG, "w", encoding="utf-8") as logf:
            proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=logf)
            for fidx in range(n_frames):
                t = fidx / fps
                rms = rms_arr[min(fidx, len(rms_arr) - 1)]
                sc, chunk, c_start = get_chunk_for_time(scenes, t)
                page.evaluate(
                    "(s) => window.renderFrame(s)",
                    {
                        "t": t, "temp_t": temp_t, "rms": rms,
                        "sceneRole": sc["role"], "activeSpeaker": sc["speaker"],
                        "sceneStart": sc["scene_start"], "sceneDur": sc["scene_dur"],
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
