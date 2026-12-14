"""
Studio v2 Glitch-Free PNG-Pipe Playwright Renderer for Project 22 (AI Diffusion):
- Keeps exact Project 21 Studio v2 Faceted Vector + Split-Tone Lighting aesthetic
- Fixes mid-video glitch: lossless PNG pipe (-vcodec png) + tight keyframes (-g 15 -bf 0 -crf 16)
- Interactive Teacher + Student characters with iris catchlights, eyelid creases, RMS lip-sync, blinks
- Live Forward/Reverse Diffusion & 18x18 Static-to-Golden-Lion Denoising Counter (STEP 01 -> 50)
- Lower-Third (y=1605) spring-bounce Gold/White <tspan> captions + --qa-only pre-render check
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
FINAL_MP4 = os.path.join(RENDERS_DIR, "ai-diffusion-studio-v2-9x16.mp4")
PRE_QA_PNG = os.path.join(RENDERS_DIR, "pre_render_12frame_qa.png")
POST_QA_PNG = os.path.join(RENDERS_DIR, "diffusion_12frame_qa.png")
COVER_PNG = os.path.join(RENDERS_DIR, "cover-9x16.png")
FFMPEG_LOG = os.path.join(RENDERS_DIR, "ffmpeg_v2.log")

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body { width: 1080px; height: 1920px; overflow: hidden; background: #070914; }
  svg { width: 1080px; height: 1920px; display: block; }
  .cap-text {
    font-family: 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 900;
    font-size: 64px;
    text-anchor: middle;
    paint-order: stroke fill;
    stroke: #070510;
    stroke-width: 14px;
    stroke-linejoin: round;
    letter-spacing: 1px;
  }
  .hud-text {
    font-family: 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 800;
    font-size: 34px;
    text-anchor: middle;
    fill: #E6F7FF;
  }
  .cover-title {
    font-family: 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 900;
    font-size: 88px;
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
      <stop id="skyTop" offset="0%" stop-color="#070A18"/>
      <stop id="skyMid" offset="55%" stop-color="#111936"/>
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
    <linearGradient id="marbleGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#E8EEF5"/>
      <stop offset="55%" stop-color="#9BA8B8"/>
      <stop offset="100%" stop-color="#546070"/>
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
    <circle id="haloCircle" cx="540" cy="780" r="560" fill="url(#haloGrad)"/>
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

const rng = mulberry32(4042);
// 18x18 deterministic static noise grid cells
const NOISE_CELLS = Array.from({length: 18 * 18}, (_, idx) => ({
  r: Math.floor(idx / 18),
  c: idx % 18,
  thresh: rng(),
  col: ["#38F2FF", "#FFD23F", "#8A9BB8", "#1E2942", "#F8FAFC"][Math.floor(rng() * 5)]
}));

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

function drawGoldenLion(parent, cx, cy, scale, opacity) {
  const g = el("g", {transform: `translate(${cx},${cy}) scale(${scale})`, opacity}, parent);
  // Faceted Lion Mane
  for (let a = 0; a < 14; a++) {
    const ang = (a / 14) * Math.PI * 2;
    const r1 = 68, r2 = 114 + (a % 2) * 16;
    el("polygon", {
      points: `${Math.cos(ang-0.18)*r1},${Math.sin(ang-0.18)*r1} ${Math.cos(ang)*r2},${Math.sin(ang)*r2} ${Math.cos(ang+0.18)*r1},${Math.sin(ang+0.18)*r1}`,
      fill: "url(#gold4)", stroke: "#FFF6C4", "stroke-width": 1.4
    }, g);
  }
  // Lion Head
  el("polygon", {points: "-56,-48 0,-74 56,-48 64,22 0,68 -64,22", fill: "url(#gold4)", stroke: "#FFF6C4", "stroke-width": 2}, g);
  // Eyes + Nose
  el("polygon", {points: "-32,-12 -12,-18 -14,-2 -30,-2", fill: "#38F2FF"}, g);
  el("polygon", {points: "32,-12 12,-18 14,-2 30,-2", fill: "#38F2FF"}, g);
  el("polygon", {points: "-12,12 12,12 0,26", fill: "#5C3606"}, g);
  // Split-Tone Shadow
  el("polygon", {points: "0,-74 56,-48 64,22 0,68", fill: "#090612", opacity: 0.34}, g);
}

function drawDiffusionCanvas(parent, cx, cy, boxSize, noiseLevel, stepText, showArrow) {
  const half = boxSize / 2;
  const g = el("g", {transform: `translate(${cx},${cy})`}, parent);
  // Glowing Frame
  el("rect", {x: -half - 10, y: -half - 10, width: boxSize + 20, height: boxSize + 20, rx: 22, fill: "#0B1024", stroke: "url(#cyanGrad)", "stroke-width": 5}, g);
  // Base Golden Lion inside Canvas (revealed as noiseLevel drops)
  drawGoldenLion(g, 0, -10, boxSize / 340, Math.max(0.08, 1 - noiseLevel * 0.92));

  // 18x18 Static Noise Overlay
  const cellSz = boxSize / 18;
  for (const cell of NOISE_CELLS) {
    if (cell.thresh < noiseLevel) {
      el("rect", {
        x: -half + cell.c * cellSz,
        y: -half + cell.r * cellSz,
        width: cellSz + 0.5,
        height: cellSz + 0.5,
        fill: cell.col,
        opacity: 0.55 + 0.4 * noiseLevel
      }, g);
    }
  }

  // Step / Progress HUD above canvas
  if (stepText) {
    el("rect", {x: -175, y: -half - 78, width: 350, height: 50, rx: 14, fill: "#0D1530", stroke: "#38F2FF", "stroke-width": 2.5}, g);
    const ht = el("text", {x: 0, y: -half - 42, class: "hud-text"}, g);
    ht.textContent = stepText;
  }
  // Progress Bar below canvas
  const prog = Math.max(0.03, 1 - noiseLevel);
  el("rect", {x: -half, y: half + 22, width: boxSize, height: 16, rx: 8, fill: "#131C3A"}, g);
  el("rect", {x: -half, y: half + 22, width: boxSize * prog, height: 16, rx: 8, fill: "url(#gold4)"}, g);
}

function buildCharacter(type, opts) {
  const g = el("g", {transform: `translate(${opts.x},${opts.y}) scale(${opts.scale})`});
  const isTeacher = type === "teacher";
  const skin = isTeacher ? "url(#teacherSkin)" : "url(#studentSkin)";
  const coat = isTeacher ? "#1B2A59" : "#0E5A6D";
  const accent = isTeacher ? "url(#gold4)" : "url(#cyanGrad)";
  const rim = isTeacher ? "#FFD86B" : "#38F2FF";
  const iris = isTeacher ? "irisAmber" : "irisCyan";

  // Shoulders & Robe/Jacket
  el("path", {d: "M-108,235 L-86,12 Q-80,-28 0,-28 Q80,-28 86,12 L108,235 Z", fill: coat, stroke: rim, "stroke-width": 2.2}, g);
  // Collar / Lapels
  el("polygon", {points: "-42,-26 0,68 42,-26 24,-28 0,26 -24,-28", fill: accent}, g);
  // Tech Crest / Pin
  el("polygon", {points: "34,38 46,52 34,66 22,52", fill: "#38F2FF", stroke: "#FFF6C4", "stroke-width": 1.2}, g);

  // Articulated Gesture Arm
  const armSide = opts.armSide || 1;
  const armG = el("g", {transform: `translate(${86 * armSide}, 14) rotate(${opts.armAngle || 0})`}, g);
  el("path", {d: `M${-12*armSide},0 L${26*armSide},92 L${10*armSide},100 L${-20*armSide},12 Z`, fill: coat, stroke: rim, "stroke-width": 1.5}, armG);
  el("circle", {cx: 20 * armSide, cy: 104, r: 19, fill: skin, stroke: rim, "stroke-width": 1.5}, armG);

  // Neck + Head
  el("rect", {x: -24, y: -72, width: 48, height: 50, rx: 12, fill: skin}, g);
  el("path", {d: "M-60,-170 Q-62,-236 0,-236 Q62,-236 60,-170 L54,-108 Q50,-66 0,-62 Q-50,-66 -54,-108 Z", fill: skin, stroke: rim, "stroke-width": 2}, g);

  // Hair Silhouette (Teacher: silver-streaked slicked back; Student: spiky cyan-lit)
  if (isTeacher) {
    el("path", {d: "M-62,-182 Q-58,-254 0,-254 Q58,-254 62,-182 Q30,-206 0,-206 Q-30,-206 -62,-182 Z", fill: "#1A2238", stroke: "#8FA8D6", "stroke-width": 1.8}, g);
    // Teacher Beard
    el("path", {d: "M-48,-112 Q0,-44 48,-112 L34,-70 Q0,-48 -34,-70 Z", fill: "#26314D"}, g);
    // Sleek Glasses
    el("rect", {x: -50, y: -168, width: 42, height: 28, rx: 7, fill: "none", stroke: "url(#gold4)", "stroke-width": 3.5}, g);
    el("rect", {x: 8, y: -168, width: 42, height: 28, rx: 7, fill: "none", stroke: "url(#gold4)", "stroke-width": 3.5}, g);
    el("line", {x1: -8, y1: -154, x2: 8, y2: -154, stroke: "url(#gold4)", "stroke-width": 3.5}, g);
  } else {
    el("path", {d: "M-62,-180 L-44,-248 L-10,-236 L14,-262 L38,-236 L62,-180 Q0,-204 -62,-180 Z", fill: "#131C30", stroke: "#38F2FF", "stroke-width": 1.8}, g);
  }

  // Eyes + Eyebrows
  drawEye(g, -28, -152, iris, opts.blink, opts.browTilt || 0);
  drawEye(g, 28, -152, iris, opts.blink, -(opts.browTilt || 0));

  // Nose Bridge Highlight
  el("path", {d: "M0,-150 L-4,-118 L5,-116", fill: "none", stroke: "#FFF6D6", "stroke-width": 2, "stroke-opacity": 0.45, "stroke-linecap": "round"}, g);

  // Expressive Mouth (RMS Lip-Sync)
  const mh = 3 + opts.mouthOpen * 18;
  el("ellipse", {cx: 0, cy: -94, rx: 15, ry: mh * 0.65, fill: "#2B0B0E"}, g);

  // Vertical Split-Tone Atmospheric Shadow Overlay (x >= 0)
  el("path", {
    d: "M0,-236 Q62,-236 60,-170 L54,-108 Q50,-66 0,-62 L0,-28 Q80,-28 86,12 L108,235 L0,235 Z",
    fill: "#090612", opacity: 0.34, "pointer-events": "none"
  }, g);

  return g;
}

window.renderFrame = function(state) {
  const t = state.t;
  const twistT = state.twist_t;
  const revealT = state.reveal_t;
  const dtTwist = t - twistT;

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

  let camScale = 1.0, camX = 0, camY = 0, camRot = 0;
  let haloCol = "#38F2FF", haloSec = "#1A5CFF";

  if (state.isCover) {
    skyTop.setAttribute("stop-color", "#07091A");
    skyMid.setAttribute("stop-color", "#15234A");
    haloCol = "#FFD23F"; haloSec = "#38F2FF";
    drawDiffusionCanvas(diagLayer, 540, 740, 440, 0.28, "STEP 42 / 50");
    charLayer.appendChild(buildCharacter("teacher", {x: 270, y: 1210, scale: 1.05, mouthOpen: 0.35, blink: 1.0, armAngle: -55}));
    const t1 = el("text", {x: 540, y: 245, class: "cover-title", fill: "#38F2FF"}, capLayer);
    t1.textContent = "HOW AI";
    const t2 = el("text", {x: 540, y: 345, class: "cover-title", fill: "#FFD23F"}, capLayer);
    t2.textContent = "ERASES NOISE!";
  } else if (state.sceneRole === "hook") {
    const p = Math.min(1, t / 3.5);
    camScale = 1.18 + 0.12 * p;
    camRot = 2.0 - 1.0 * p;
    drawDiffusionCanvas(diagLayer, 700, 620, 320, Math.max(0.15, 0.95 - p * 0.7), "NOISE -> ART");
    charLayer.appendChild(buildCharacter("teacher", {x: 340, y: 1020, scale: 1.16, mouthOpen: state.rms, blink, armAngle: -75, browTilt: -5}));
  } else if (state.sceneRole === "student_question") {
    camScale = 1.04 + 0.05 * Math.sin(t * 0.8);
    camRot = -1.5;
    haloCol = "#38F2FF"; haloSec = "#0E6B8A";
    drawDiffusionCanvas(diagLayer, 540, 560, 340, 0.96, "100% STATIC?");
    charLayer.appendChild(buildCharacter("student", {x: 310, y: 1120, scale: 1.04, mouthOpen: state.rms, blink, armAngle: 60, armSide: -1, browTilt: 8}));
    charLayer.appendChild(buildCharacter("teacher", {x: 770, y: 1090, scale: 1.02, mouthOpen: 0.04, blink, armAngle: 12}));
  } else if (state.sceneRole === "marble_metaphor") {
    camScale = 1.06 + 0.06 * Math.sin(t * 0.7);
    haloCol = "#FFD23F"; haloSec = "#38F2FF";
    // Marble Block + Golden Lion emerging inside
    const mg = el("g", {transform: "translate(540, 580)"}, diagLayer);
    el("polygon", {points: "-170,-160 150,-180 190,140 -140,170", fill: "url(#marbleGrad)", stroke: "#FFF6D6", "stroke-width": 4}, mg);
    drawGoldenLion(mg, 10, -10, 0.88, 0.78);
    charLayer.appendChild(buildCharacter("teacher", {x: 540, y: 1140, scale: 1.08, mouthOpen: state.rms, blink, armAngle: -65}));
  } else if (state.sceneRole === "forward_diffusion") {
    camScale = 1.05;
    haloCol = "#FF7B1A"; haloSec = "#1B3B8A";
    const p = Math.min(1, (t - state.sceneStart) / Math.max(0.5, state.sceneDur));
    drawDiffusionCanvas(diagLayer, 540, 560, 380, 0.08 + p * 0.88, "FORWARD: +NOISE");
    charLayer.appendChild(buildCharacter("teacher", {x: 540, y: 1140, scale: 1.04, mouthOpen: state.rms, blink, armAngle: -45}));
  } else if (state.sceneRole === "reverse_twist") {
    const p = Math.min(1, Math.max(0, dtTwist / 2.5));
    camScale = 1.24 - 0.14 * p;
    haloCol = "#FFD23F"; haloSec = "#FF6A00";
    drawDiffusionCanvas(diagLayer, 540, 560, 400, 0.95 - p * 0.35, "REVERSE TIME!");
    charLayer.appendChild(buildCharacter("teacher", {x: 540, y: 1140, scale: 1.08, mouthOpen: state.rms, blink, armAngle: -90, browTilt: -6}));
  } else if (state.sceneRole === "denoising_demo") {
    const p = Math.min(1, (t - state.sceneStart) / Math.max(0.5, state.sceneDur - 0.3));
    const stepNum = Math.min(50, Math.max(1, Math.round(1 + p * 49)));
    const noiseLvl = Math.max(0.0, 0.78 * (1 - p));
    camScale = 1.04 + 0.06 * p;
    haloCol = "#38F2FF"; haloSec = "#FFD23F";
    drawDiffusionCanvas(diagLayer, 540, 560, 410, noiseLvl, `STEP ${String(stepNum).padStart(2, '0')} / 50`);
    charLayer.appendChild(buildCharacter("student", {x: 540, y: 1150, scale: 1.06, mouthOpen: state.rms, blink, armAngle: -75, browTilt: 6}));
  } else {
    // Finale: Teacher & Student + Crystal-Clear Golden Lion
    camScale = 0.98 + 0.03 * Math.sin(t * 0.6);
    haloCol = "#FFD23F"; haloSec = "#38F2FF";
    drawDiffusionCanvas(diagLayer, 540, 540, 360, 0.0, "SCULPTED ART!");
    charLayer.appendChild(buildCharacter("teacher", {x: 350, y: 1120, scale: 1.02, mouthOpen: state.rms, blink, armAngle: -30}));
    charLayer.appendChild(buildCharacter("student", {x: 730, y: 1145, scale: 0.96, mouthOpen: 0.05, blink, armAngle: 20, armSide: -1}));
  }

  haloIn.setAttribute("stop-color", haloCol);
  haloMid.setAttribute("stop-color", haloSec);

  for (let r = 1; r <= 4; r++) {
    el("circle", {
      cx: 540, cy: 780, r: 160 + r * 95 + Math.sin(t * 2 + r) * 8,
      fill: "none", stroke: haloCol, "stroke-width": 2.0, "stroke-opacity": 0.42 - r * 0.08
    }, rings);
  }

  // 2-Frame Hit Flash + Damped Screen-Shake at twist_t & reveal_t
  const nearTwist = (dtTwist >= 0 && dtTwist < 0.75);
  const dtRev = t - revealT;
  const nearRev = (dtRev >= 0 && dtRev < 0.75);
  if (!state.isCover && (nearTwist || nearRev)) {
    const dt = nearTwist ? dtTwist : dtRev;
    hitFlash.setAttribute("opacity", dt < 0.075 ? "0.62" : "0");
    const amp = 28 * Math.exp(-8.0 * dt);
    camX += amp * Math.sin(42 * dt);
    camY += amp * Math.cos(53 * dt) * 0.7;
    const swR = 24 + dt * 580;
    el("circle", {cx: 540, cy: 560, r: swR, fill: "none", stroke: "#38F2FF", "stroke-width": 7, "stroke-opacity": Math.max(0, 0.85 - dt * 1.4)}, vfxLayer);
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
    twist_t = timing["twist_t"]
    reveal_t = timing["reveal_t"]
    scenes = timing["scenes"]
    rms_arr = timing["lip_sync_rms"]
    n_frames = int(round(total_dur * fps))

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1920})
        page.goto(f"file:///{STAGE_HTML.replace(os.sep, '/')}")

        if args.qa_only:
            qa_times = [
                round(scenes[0]["scene_start"] + 1.4, 2),
                round(scenes[1]["scene_start"] + 1.5, 2),
                round(scenes[2]["scene_start"] + 1.4, 2),
                round(scenes[3]["scene_start"] + 1.0, 2),
                round(scenes[3]["scene_end"] - 0.8, 2),
                round(twist_t + 0.02, 2),
                round(scenes[4]["scene_start"] + 1.8, 2),
                round(scenes[5]["scene_start"] + 0.8, 2),
                round(scenes[5]["scene_start"] + 2.5, 2),
                round(reveal_t + 0.02, 2),
                round(scenes[6]["scene_start"] + 1.4, 2),
                round(scenes[6]["scene_end"] - 0.7, 2),
            ]
            tmp_frames = []
            for idx, qt in enumerate(qa_times):
                fidx = min(len(rms_arr) - 1, max(0, int(round(qt * fps))))
                sc, chunk, c_start = get_chunk_for_time(scenes, qt)
                page.evaluate(
                    "(s) => window.renderFrame(s)",
                    {
                        "t": qt, "twist_t": twist_t, "reveal_t": reveal_t,
                        "rms": rms_arr[fidx], "sceneRole": sc["role"],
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
                {"t": reveal_t, "twist_t": twist_t, "reveal_t": reveal_t, "rms": 0.5, "sceneRole": "finale", "sceneStart": 0, "sceneDur": 1, "captionWords": [], "chunkStart": 0, "isCover": True},
            )
            page.screenshot(path=COVER_PNG)
            browser.close()
            print(f"Pre-render QA saved: {PRE_QA_PNG}")
            print(f"Cover saved: {COVER_PNG}")
            return

        # Glitch-Free Lossless PNG Pipe + Tight Keyframes (-g 15 -bf 0 -crf 16)
        ff_cmd = [
            "ffmpeg", "-y",
            "-f", "image2pipe", "-vcodec", "png", "-r", str(fps), "-i", "-",
            "-i", timing["master_wav"],
            "-vf", "eq=contrast=1.05:saturation=1.07:brightness=0.01",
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
                page.evaluate(
                    "(s) => window.renderFrame(s)",
                    {
                        "t": t, "twist_t": twist_t, "reveal_t": reveal_t,
                        "rms": rms, "sceneRole": sc["role"],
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
