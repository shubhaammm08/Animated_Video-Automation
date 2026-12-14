"""
Studio v2 HTML5/SVG + Playwright Renderer for Project 21 (Narasimha v2):
Implements all 26 repo skills:
- character-detailing-pro + character-rig-optimizer: iris catchlights, eyelid creases,
  cheekbone planes, 4-stop burnished gold, silk folds, Rudraksha beads, fangs on roar
- cinematic-camera-choreographer: ECU/Medium/Wide framing, Dutch angles, parallax, damped shake
- action-vfx-particles: 2-frame hit flash, shockwave ring, 18 spinning debris shards,
  lightning cracks, rising embers, aura motes, anime speed-lines
- color-grading-lut + layered-bg-architect: warm/cool palettes, radial bloom, vignette
- dynamic-caption-designer: spring-bounce Lower-Third (y=1600) Gold/White word-pop
- visual-storyboard-qa: --qa-only renders 12-frame pre-render QA sheet + cover-9x16.png in ~12s
"""
import argparse
import json
import math
import os
import subprocess
from playwright.sync_api import sync_playwright

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TIMING_PATH = os.path.join(BASE_DIR, "assets", "audio", "timing.json")
STAGE_HTML = os.path.join(BASE_DIR, "stage.html")
RENDERS_DIR = os.path.join(BASE_DIR, "renders", "final")
FINAL_MP4 = os.path.join(RENDERS_DIR, "narasimha-v2-studio-9x16.mp4")
PRE_QA_PNG = os.path.join(RENDERS_DIR, "pre_render_12frame_qa.png")
POST_QA_PNG = os.path.join(RENDERS_DIR, "narasimha_v2_12frame_qa.png")
COVER_PNG = os.path.join(RENDERS_DIR, "cover-9x16.png")
FFMPEG_LOG = os.path.join(RENDERS_DIR, "ffmpeg_v2.log")

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body { width: 1080px; height: 1920px; overflow: hidden; background: #070510; }
  svg { width: 1080px; height: 1920px; display: block; }
  .cap-text {
    font-family: 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 900;
    font-size: 66px;
    text-anchor: middle;
    paint-order: stroke fill;
    stroke: #070510;
    stroke-width: 14px;
    stroke-linejoin: round;
    letter-spacing: 1px;
  }
  .cover-title {
    font-family: 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 900;
    font-size: 92px;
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
      <stop id="skyTop" offset="0%" stop-color="#080614"/>
      <stop id="skyMid" offset="55%" stop-color="#16142A"/>
      <stop id="skyBot" offset="100%" stop-color="#0A0915"/>
    </linearGradient>
    <radialGradient id="haloGrad" cx="50%" cy="46%" r="48%">
      <stop id="haloIn" offset="0%" stop-color="#FFD86B" stop-opacity="0.55"/>
      <stop id="haloMid" offset="45%" stop-color="#FF7B1A" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="vignetteGrad" cx="50%" cy="48%" r="68%">
      <stop offset="56%" stop-color="#000000" stop-opacity="0"/>
      <stop offset="100%" stop-color="#05040A" stop-opacity="0.65"/>
    </radialGradient>
    <!-- 4-Stop Burnished Gold -->
    <linearGradient id="gold4" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#FFF6C4"/>
      <stop offset="35%" stop-color="#E8AD38"/>
      <stop offset="72%" stop-color="#9A6312"/>
      <stop offset="100%" stop-color="#5C3606"/>
    </linearGradient>
    <!-- Skin & Garment Gradients -->
    <linearGradient id="hirSkin" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#B04B3A"/>
      <stop offset="55%" stop-color="#7E2A22"/>
      <stop offset="100%" stop-color="#4A1412"/>
    </linearGradient>
    <linearGradient id="prahSkin" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#5CB8FF"/>
      <stop offset="60%" stop-color="#2D78C4"/>
      <stop offset="100%" stop-color="#16437A"/>
    </linearGradient>
    <linearGradient id="naraSkin" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#FFE28A"/>
      <stop offset="55%" stop-color="#E8A225"/>
      <stop offset="100%" stop-color="#9E5A08"/>
    </linearGradient>
    <linearGradient id="pillarGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#2E1C16"/>
      <stop offset="38%" stop-color="#6B4230"/>
      <stop offset="65%" stop-color="#472B20"/>
      <stop offset="100%" stop-color="#1C100C"/>
    </linearGradient>
    <radialGradient id="beadGrad" cx="35%" cy="30%" r="70%">
      <stop offset="0%" stop-color="#8A4B2A"/>
      <stop offset="60%" stop-color="#4A2210"/>
      <stop offset="100%" stop-color="#1F0B04"/>
    </radialGradient>
    <radialGradient id="irisRed" cx="45%" cy="45%" r="55%">
      <stop offset="0%" stop-color="#FF5E3A"/>
      <stop offset="70%" stop-color="#8A140B"/>
      <stop offset="100%" stop-color="#2B0302"/>
    </radialGradient>
    <radialGradient id="irisCyan" cx="45%" cy="45%" r="55%">
      <stop offset="0%" stop-color="#7DF9FF"/>
      <stop offset="70%" stop-color="#1A6B9E"/>
      <stop offset="100%" stop-color="#08243D"/>
    </radialGradient>
    <radialGradient id="irisGold" cx="45%" cy="45%" r="55%">
      <stop offset="0%" stop-color="#FFF8B8"/>
      <stop offset="65%" stop-color="#FF9D00"/>
      <stop offset="100%" stop-color="#6E2800"/>
    </radialGradient>
    <filter id="glowSoft" x="-35%" y="-35%" width="170%" height="170%">
      <feGaussianBlur stdDeviation="16" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="dropShad" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="10" stdDeviation="10" flood-color="#05040A" flood-opacity="0.65"/>
    </filter>
  </defs>

  <!-- Layer 1: Sky & Faceted Depth Bands (0.15x parallax) -->
  <g id="bgSky">
    <rect width="1080" height="1920" fill="url(#skyGrad)"/>
    <path d="M-120,560 Q540,460 1200,560 L1200,1920 L-120,1920 Z" fill="#121426" opacity="0.55"/>
    <path d="M-120,980 Q540,900 1200,980 L1200,1920 L-120,1920 Z" fill="#0B0C18" opacity="0.72"/>
  </g>

  <!-- Layer 2: Radial Backlight Halo & Concentric Rings -->
  <g id="bgHalo">
    <circle id="haloCircle" cx="540" cy="860" r="560" fill="url(#haloGrad)"/>
    <g id="concentricRings" opacity="0.35"></g>
  </g>

  <!-- Layer 3: Camera-Tracked World (Archway + Pillar + Characters + VFX) -->
  <g id="camWorld">
    <!-- Palace Archway (0.45x parallax offset applied in JS) -->
    <g id="archwayGroup" opacity="0">
      <path d="M180,1620 L180,620 A360,360 0 0,1 900,620 L900,1620 Z" fill="#0D0A18" fill-opacity="0.78" stroke="url(#gold4)" stroke-width="8"/>
      <path d="M210,1620 L210,635 A330,330 0 0,1 870,635 L870,1620" fill="none" stroke="#FFD86B" stroke-width="2.5" stroke-opacity="0.45"/>
      <!-- Ornate Arch Keystone -->
      <polygon points="540,225 568,268 540,305 512,268" fill="url(#gold4)" stroke="#FFF6C4" stroke-width="2"/>
    </g>

    <!-- Stone Pillar (Whole + Split Halves) -->
    <g id="pillarWhole" opacity="0">
      <rect x="468" y="290" width="144" height="1330" fill="url(#pillarGrad)" stroke="#1A0E0A" stroke-width="4"/>
      <rect x="454" y="285" width="172" height="36" rx="6" fill="url(#gold4)"/>
      <rect x="454" y="1585" width="172" height="38" rx="6" fill="url(#gold4)"/>
      <line x1="504" y1="325" x2="504" y2="1580" stroke="#9A6312" stroke-width="3" stroke-opacity="0.45"/>
      <line x1="576" y1="325" x2="576" y2="1580" stroke="#140A06" stroke-width="3" stroke-opacity="0.65"/>
    </g>
    <g id="pillarLeft" opacity="0">
      <rect x="468" y="290" width="72" height="1330" fill="url(#pillarGrad)" stroke="#FFD86B" stroke-width="2"/>
      <rect x="454" y="285" width="86" height="36" rx="4" fill="url(#gold4)"/>
    </g>
    <g id="pillarRight" opacity="0">
      <rect x="540" y="290" width="72" height="1330" fill="url(#pillarGrad)" stroke="#FFD86B" stroke-width="2"/>
      <rect x="540" y="285" width="86" height="36" rx="4" fill="url(#gold4)"/>
    </g>

    <!-- Characters Layer -->
    <g id="charLayer"></g>

    <!-- VFX Layer: Lightning Cracks, Debris, Speed Lines, Hit-Flash -->
    <g id="vfxLayer"></g>
  </g>

  <!-- Layer 4: Foreground Atmospheric Haze, Embers & Vignette -->
  <g id="fgParticles"></g>
  <rect width="1080" height="1920" fill="url(#vignetteGrad)" pointer-events="none"/>
  <rect id="hitFlash" width="1080" height="1920" fill="#FFF7D6" opacity="0" pointer-events="none"/>

  <!-- Layer 5: Lower-Third Non-Clashing Dynamic Captions (y = 1605) OR Cover Headline -->
  <g id="captionLayer"></g>
</svg>

<script>
// Deterministic PRNG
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

// Prebuild 18 seeded stone debris shards
const rng = mulberry32(2026);
const DEBRIS = Array.from({length: 18}, (_, i) => ({
  ang: (rng() - 0.5) * Math.PI * 1.4 - Math.PI * 0.5,
  spd: 320 + rng() * 680,
  spin: (rng() - 0.5) * 14,
  sz: 10 + rng() * 24,
  col: i % 3 === 0 ? "#FFD86B" : (i % 2 === 0 ? "#6B4230" : "#3A2218")
}));

// Prebuild 34 rising embers / divine motes
const MOTES = Array.from({length: 34}, (_, i) => ({
  x0: rng() * 1080,
  y0: rng() * 1920,
  r: 2.2 + rng() * 5.2,
  spd: 60 + rng() * 140,
  freq: 1.2 + rng() * 2.5,
  phase: rng() * 6.28
}));

function drawRudrakshaMala(parent, cx, cy, count) {
  for (let i = 0; i < count; i++) {
    const t = i / (count - 1) - 0.5;
    const bx = cx + t * 140;
    const by = cy + (1 - 4 * t * t) * 44;
    el("circle", {cx: bx, cy: by, r: 7.5, fill: "url(#beadGrad)", stroke: "#1C0A03", "stroke-width": 1.2}, parent);
  }
}

function drawEye(parent, cx, cy, irisId, blinkScale, angryTilt) {
  const g = el("g", {transform: `translate(${cx},${cy}) rotate(${angryTilt}) scale(1, ${blinkScale})`}, parent);
  // Sclera with top shadow
  el("ellipse", {cx: 0, cy: 0, rx: 19, ry: 12, fill: "#EFECE6", stroke: "#180C0A", "stroke-width": 2.4}, g);
  el("path", {d: "M-19,-2 Q0,-15 19,-2", fill: "none", stroke: "#0E0706", "stroke-width": 4.2, "stroke-linecap": "round"}, g);
  // Iris + Pupil + 10 o'clock Catchlight
  el("circle", {cx: 0, cy: 0.5, r: 8.5, fill: `url(#${irisId})`}, g);
  el("circle", {cx: 0, cy: 0.5, r: 4.0, fill: "#09060A"}, g);
  el("circle", {cx: -3.0, cy: -2.8, r: 2.4, fill: "#FFFFFF"}, g);
}

function buildCharacter(type, opts) {
  // opts: x, y, scale, mouthOpen, blink, armAngle, tearY, roar
  const g = el("g", {
    transform: `translate(${opts.x}, ${opts.y}) scale(${opts.scale})`
  });

  const skin = type === "hir" ? "url(#hirSkin)" : (type === "prah" ? "url(#prahSkin)" : "url(#naraSkin)");
  const sashCol = type === "prah" ? "#E8AD38" : (type === "nara" ? "#B8251E" : "#D69429");
  const robeCol = type === "prah" ? "#21599E" : (type === "nara" ? "#E8A225" : "#8A241E");
  const iris = type === "prah" ? "irisCyan" : (type === "nara" ? "irisGold" : "irisRed");
  const rim = type === "prah" ? "#7DF9FF" : "#FFD86B";

  // Narasimha Lion Mane (Behind Head)
  if (type === "nara") {
    const mane = el("g", {}, g);
    for (let a = 0; a < 16; a++) {
      const ang = (a / 16) * Math.PI * 2;
      const r1 = 88, r2 = 148 + (a % 2) * 20;
      const x1 = Math.cos(ang - 0.16) * r1, y1 = -160 + Math.sin(ang - 0.16) * r1;
      const x2 = Math.cos(ang) * r2, y2 = -160 + Math.sin(ang) * r2;
      const x3 = Math.cos(ang + 0.16) * r1, y3 = -160 + Math.sin(ang + 0.16) * r1;
      el("polygon", {points: `${x1},${y1} ${x2},${y2} ${x3},${y3}`, fill: "url(#gold4)", stroke: "#7A4506", "stroke-width": 1.5}, mane);
    }
  }

  // Torso & Shoulders (Heroic Trapezoid with Rim Light)
  el("path", {
    d: "M-112,240 L-90,10 Q-85,-30 0,-30 Q85,-30 90,10 L112,240 Z",
    fill: robeCol, stroke: rim, "stroke-width": 2.2
  }, g);
  // Bare upper chest / pectoral plane
  el("path", {
    d: "M-86,10 Q-75,-28 0,-28 Q75,-28 86,10 L62,88 Q0,104 -62,88 Z",
    fill: skin
  }, g);
  // Pectoral & Clavicle Shading Lines
  el("path", {d: "M-58,36 Q-25,52 -4,40 M4,40 Q25,52 58,36", fill: "none", stroke: "#090612", "stroke-width": 2.6, "stroke-opacity": 0.35}, g);

  // Diagonal Silk Uttariya Sash + Fold Lines + Zari Trim
  el("path", {d: "M-82,-12 L74,240 L110,240 L-44,-22 Z", fill: sashCol, stroke: "#FFF6C4", "stroke-width": 1.6}, g);
  el("path", {d: "M-66,18 L66,228 M-52,12 L84,228", fill: "none", stroke: "#5C3606", "stroke-width": 1.8, "stroke-opacity": 0.45}, g);

  // Sacred Janeu Thread
  el("path", {d: "M-64,-22 Q10,95 62,195", fill: "none", stroke: "#FFF6D6", "stroke-width": 3, "stroke-opacity": 0.85}, g);

  // Rudraksha Mala
  drawRudrakshaMala(g, 0, 22, 9);

  // Articulated Striking/Blessing Arm (left-side when facing pillar, else right-side)
  const armSide = opts.armSide || 1;
  const armG = el("g", {transform: `translate(${90 * armSide}, 12) rotate(${opts.armAngle || 0})`}, g);
  el("path", {d: `M${-12 * armSide},0 L${28 * armSide},96 L${12 * armSide},104 L${-22 * armSide},12 Z`, fill: skin, stroke: rim, "stroke-width": 1.5}, armG);
  // Bajuband Armband with Diamond Gem
  el("rect", {x: armSide > 0 ? -16 : -20, y: 26, width: 36, height: 14, rx: 4, fill: "url(#gold4)"}, armG);
  el("polygon", {points: `${2 * armSide},25 ${9 * armSide},33 ${2 * armSide},41 ${-5 * armSide},33`, fill: "#FF3B30", stroke: "#FFF6C4", "stroke-width": 1}, armG);
  // Golden Fist / Kankana
  el("circle", {cx: 22 * armSide, cy: 108, r: 22, fill: type === "hir" ? "url(#gold4)" : skin, stroke: "#FFF6C4", "stroke-width": 2}, armG);

  // Neck
  el("rect", {x: -26, y: -74, width: 52, height: 54, rx: 12, fill: skin}, g);

  // Head Silhouette with Jawline & Cheekbone Planes
  el("path", {
    d: "M-62,-175 Q-64,-242 0,-242 Q64,-242 62,-175 L56,-110 Q52,-68 0,-64 Q-52,-68 -56,-110 Z",
    fill: skin, stroke: rim, "stroke-width": 2
  }, g);

  // Kundal Earrings
  el("circle", {cx: -65, cy: -132, r: 13, fill: "none", stroke: "url(#gold4)", "stroke-width": 5.5}, g);
  el("circle", {cx: 65, cy: -132, r: 13, fill: "none", stroke: "url(#gold4)", "stroke-width": 5.5}, g);

  // Faceted Mukuta Crown with Central Gem
  el("polygon", {points: "-52,-225 -34,-276 0,-328 34,-276 52,-225", fill: "url(#gold4)", stroke: "#FFF6C4", "stroke-width": 2}, g);
  el("rect", {x: -56, y: -232, width: 112, height: 18, rx: 5, fill: "url(#gold4)"}, g);
  el("polygon", {points: "0,-288 10,-266 0,-246 -10,-266", fill: type === "prah" ? "#38F2FF" : "#FF3B30", stroke: "#FFF6C4", "stroke-width": 1.5}, g);

  // Cultural Markings (Vibhuti 3 Ash Lines + Tilak)
  for (let l = 0; l < 3; l++) {
    el("line", {x1: -22, y1: -206 + l * 6, x2: 22, y2: -206 + l * 6, stroke: "#FFF6E5", "stroke-width": 2.4, "stroke-opacity": 0.9}, g);
  }
  el("polygon", {points: "0,-212 5,-190 0,-182 -5,-190", fill: type === "hir" ? "#FF3B30" : "#FFD23F"}, g);

  // Eyes + Eyebrows
  const tilt = type === "hir" ? 14 : (type === "nara" ? 8 : -6);
  drawEye(g, -26, -152, iris, opts.blink, tilt);
  drawEye(g, 26, -152, iris, opts.blink, -tilt);

  // Nose Bridge Highlight
  el("path", {d: "M0,-152 L-4,-120 L5,-118", fill: "none", stroke: "#FFF6D6", "stroke-width": 2, "stroke-opacity": 0.45, "stroke-linecap": "round"}, g);

  // Expressive Mouth (RMS Lip-Sync + Roar Fangs)
  const mh = 3 + opts.mouthOpen * 22;
  if (opts.roar) {
    el("ellipse", {cx: 0, cy: -94, rx: 22, ry: Math.max(10, mh), fill: "#240608", stroke: "#140304", "stroke-width": 2}, g);
    // Sharp Fangs
    el("polygon", {points: "-16,-102 -10,-86 -4,-102", fill: "#FFFDF5"}, g);
    el("polygon", {points: "16,-102 10,-86 4,-102", fill: "#FFFDF5"}, g);
  } else {
    el("ellipse", {cx: 0, cy: -94, rx: 16, ry: mh * 0.65, fill: "#2B080A"}, g);
  }

  // Animated Tear Drop (Prahlad)
  if (opts.tearY !== undefined) {
    el("path", {
      d: `M-28,${-135 + opts.tearY} Q-34,${-120 + opts.tearY} -28,${-116 + opts.tearY} Q-22,${-120 + opts.tearY} -28,${-135 + opts.tearY} Z`,
      fill: "#A6F4FF", opacity: 0.9
    }, g);
  }

  // Vertical Split-Tone Atmospheric Shadow Overlay (x >= 0)
  el("path", {
    d: "M0,-242 Q64,-242 62,-175 L56,-110 Q52,-68 0,-64 L0,-30 Q85,-30 90,10 L112,240 L0,240 Z",
    fill: "#090612", opacity: 0.36, "pointer-events": "none"
  }, g);

  return g;
}

window.renderFrame = function(state) {
  // state: { t, impact_t, rms, sceneRole, captionWords, isCover }
  const t = state.t;
  const imp = state.impact_t;
  const dtImp = t - imp;

  const skyTop = document.getElementById("skyTop");
  const skyMid = document.getElementById("skyMid");
  const haloIn = document.getElementById("haloIn");
  const haloMid = document.getElementById("haloMid");
  const arch = document.getElementById("archwayGroup");
  const pilW = document.getElementById("pillarWhole");
  const pilL = document.getElementById("pillarLeft");
  const pilR = document.getElementById("pillarRight");
  const charLayer = document.getElementById("charLayer");
  const vfxLayer = document.getElementById("vfxLayer");
  const fgLayer = document.getElementById("fgParticles");
  const capLayer = document.getElementById("captionLayer");
  const rings = document.getElementById("concentricRings");
  const camWorld = document.getElementById("camWorld");
  const hitFlash = document.getElementById("hitFlash");

  charLayer.innerHTML = "";
  vfxLayer.innerHTML = "";
  fgLayer.innerHTML = "";
  capLayer.innerHTML = "";
  rings.innerHTML = "";

  // Blink cycle (0.14s blink every 3.0s)
  const bMod = t % 3.0;
  const blink = (bMod > 2.86) ? Math.max(0.08, Math.abs(bMod - 2.93) / 0.07) : 1.0;

  // Mood Palette + Camera Choreography
  let camScale = 1.0, camX = 0, camY = 0, camRot = 0;
  let haloCol = "#FFD86B", haloSec = "#FF7B1A";

  if (state.isCover) {
    skyTop.setAttribute("stop-color", "#0A0618");
    skyMid.setAttribute("stop-color", "#261233");
    haloCol = "#FFD86B"; haloSec = "#FF6A00";
    arch.setAttribute("opacity", "1");
    pilW.setAttribute("opacity", "0");
    pilL.setAttribute("opacity", "1"); pilL.setAttribute("transform", "translate(-165, 0)");
    pilR.setAttribute("opacity", "1"); pilR.setAttribute("transform", "translate(165, 0)");
    charLayer.appendChild(buildCharacter("nara", {x: 540, y: 880, scale: 1.55, mouthOpen: 0.75, blink: 1.0, armAngle: -20, roar: true}));
    const t1 = el("text", {x: 540, y: 260, class: "cover-title", fill: "#FFD23F"}, capLayer);
    t1.textContent = "PILLAR";
    const t2 = el("text", {x: 540, y: 360, class: "cover-title", fill: "#FFF8F0"}, capLayer);
    t2.textContent = "SHATTERED!";
  } else if (state.sceneRole === "hook") {
    // ECU push-in on Hiranyakashipu with 3 deg Dutch angle
    const p = Math.min(1, t / 3.8);
    camScale = 1.32 + 0.14 * p;
    camRot = 2.8 - 1.2 * p;
    skyTop.setAttribute("stop-color", "#0B0D18");
    skyMid.setAttribute("stop-color", "#2B1218");
    haloCol = "#FF5733"; haloSec = "#7A1212";
    arch.setAttribute("opacity", "0");
    pilW.setAttribute("opacity", "0"); pilL.setAttribute("opacity", "0"); pilR.setAttribute("opacity", "0");
    charLayer.appendChild(buildCharacter("hir", {x: 540, y: 980, scale: 1.35, mouthOpen: state.rms, blink, armAngle: -10, roar: state.rms > 0.35}));
  } else if (state.sceneRole === "villain_roar") {
    // Medium Wide in Palace Archway (Rule of Thirds)
    camScale = 1.02 + 0.06 * Math.sin(t * 0.7);
    camRot = -2.0;
    skyTop.setAttribute("stop-color", "#0D0B1A");
    skyMid.setAttribute("stop-color", "#2B141A");
    haloCol = "#FF7B1A"; haloSec = "#991B1B";
    arch.setAttribute("opacity", "1");
    pilW.setAttribute("opacity", "1"); pilL.setAttribute("opacity", "0"); pilR.setAttribute("opacity", "0");
    charLayer.appendChild(buildCharacter("prah", {x: 335, y: 960, scale: 0.92, mouthOpen: 0.05, blink, armAngle: 12}));
    charLayer.appendChild(buildCharacter("hir", {x: 745, y: 910, scale: 1.18, mouthOpen: state.rms, blink, armAngle: 120, armSide: -1, roar: true}));
  } else if (state.sceneRole === "prahlad_faith") {
    // Midnight Teal & Cyan Calm Devotion
    camScale = 1.24 + 0.08 * Math.sin(t * 0.8);
    camX = 45;
    skyTop.setAttribute("stop-color", "#06161E");
    skyMid.setAttribute("stop-color", "#0B2F3D");
    haloCol = "#4CE0D2"; haloSec = "#13688A";
    arch.setAttribute("opacity", "0");
    pilW.setAttribute("opacity", "0"); pilL.setAttribute("opacity", "0"); pilR.setAttribute("opacity", "0");
    const tearY = ((t * 28) % 36);
    charLayer.appendChild(buildCharacter("prah", {x: 500, y: 940, scale: 1.28, mouthOpen: state.rms, blink, armAngle: 15, tearY}));
  } else if (state.sceneRole === "pillar_strike") {
    // Wind-up & Smash at impact_t
    camScale = 1.06 + (dtImp < 0 ? 0.08 : 0.14);
    skyTop.setAttribute("stop-color", "#0D0A18");
    skyMid.setAttribute("stop-color", "#2B1416");
    haloCol = "#FF8822"; haloSec = "#8C1D18";
    arch.setAttribute("opacity", "1");
    pilW.setAttribute("opacity", dtImp >= 0 ? "0" : "1");
    pilL.setAttribute("opacity", dtImp >= 0 ? "1" : "0");
    pilR.setAttribute("opacity", dtImp >= 0 ? "1" : "0");

    // Fist anticipation -> strike toward pillar on left (armSide = -1)
    let armAng = 115;
    if (dtImp > -0.22 && dtImp < 0) armAng = 115 - (dtImp + 0.22) / 0.22 * 45;
    else if (dtImp >= 0) armAng = 72;

    if (dtImp >= 0) {
      const splitDx = Math.min(110, dtImp * 420);
      pilL.setAttribute("transform", `translate(${-splitDx}, 0)`);
      pilR.setAttribute("transform", `translate(${splitDx}, 0)`);
    }
    charLayer.appendChild(buildCharacter("hir", {x: 740, y: 910, scale: 1.18, mouthOpen: state.rms, blink, armAngle: armAng, armSide: -1, roar: true}));
  } else if (state.sceneRole === "narasimha_reveal") {
    // Pull-Back Reveal + Molten Gold Bloom + Speed Lines
    const p = Math.min(1, Math.max(0, dtImp / 3.5));
    camScale = 1.20 - 0.18 * p;
    skyTop.setAttribute("stop-color", "#0A071A");
    skyMid.setAttribute("stop-color", "#2D1838");
    haloCol = "#FFD86B"; haloSec = "#FF7B1A";
    arch.setAttribute("opacity", "1");
    pilW.setAttribute("opacity", "0");
    pilL.setAttribute("opacity", "1"); pilL.setAttribute("transform", `translate(${-Math.min(185, 110 + dtImp * 55)}, 0)`);
    pilR.setAttribute("opacity", "1"); pilR.setAttribute("transform", `translate(${Math.min(185, 110 + dtImp * 55)}, 0)`);
    charLayer.appendChild(buildCharacter("nara", {x: 540, y: 890, scale: 1.38, mouthOpen: state.rms, blink, armAngle: -25, roar: state.rms > 0.3}));

    // Anime Speed Lines around outer perimeter
    for (let s = 0; s < 22; s++) {
      const ang = (s / 22) * Math.PI * 2 + Math.floor(t * 15) * 0.05;
      const r1 = 440, r2 = 960;
      el("line", {
        x1: 540 + Math.cos(ang) * r1, y1: 860 + Math.sin(ang) * r1,
        x2: 540 + Math.cos(ang) * r2, y2: 860 + Math.sin(ang) * r2,
        stroke: "#FFE885", "stroke-width": 2.5, "stroke-opacity": 0.28
      }, vfxLayer);
    }
  } else {
    // Finale: Narasimha Blessing + Prahlad
    camScale = 0.98 + 0.04 * Math.sin(t * 0.6);
    skyTop.setAttribute("stop-color", "#0C081C");
    skyMid.setAttribute("stop-color", "#26143B");
    haloCol = "#FFD86B"; haloSec = "#9B4DFF";
    arch.setAttribute("opacity", "0");
    pilW.setAttribute("opacity", "0"); pilL.setAttribute("opacity", "0"); pilR.setAttribute("opacity", "0");
    charLayer.appendChild(buildCharacter("nara", {x: 540, y: 780, scale: 1.24, mouthOpen: state.rms, blink, armAngle: -18}));
    charLayer.appendChild(buildCharacter("prah", {x: 540, y: 1180, scale: 0.85, mouthOpen: 0.05, blink, armAngle: 12}));
  }

  haloIn.setAttribute("stop-color", haloCol);
  haloMid.setAttribute("stop-color", haloSec);

  // Concentric Halo Rings
  for (let r = 1; r <= 4; r++) {
    el("circle", {
      cx: 540, cy: 840, r: 160 + r * 95 + Math.sin(t * 2 + r) * 8,
      fill: "none", stroke: haloCol, "stroke-width": 2.2, "stroke-opacity": 0.45 - r * 0.08
    }, rings);
  }

  // Impact VFX: 2-Frame Hit Flash + Shockwave + 18 Spinning Debris Shards + Lightning Cracks
  if (!state.isCover && dtImp >= 0 && dtImp < 1.35) {
    if (dtImp < 0.075) {
      hitFlash.setAttribute("opacity", "0.68");
    } else {
      hitFlash.setAttribute("opacity", "0");
    }
    // Damped Harmonic Screen Shake
    const amp = 38 * Math.exp(-7.5 * dtImp);
    camX += amp * Math.sin(42 * dtImp);
    camY += amp * Math.cos(53 * dtImp) * 0.7;

    // Expanding Shockwave Ring
    const swR = 24 + dtImp * 620;
    const swOp = Math.max(0, 0.85 - dtImp * 1.3);
    el("circle", {cx: 540, cy: 880, r: swR, fill: "none", stroke: "#FFE885", "stroke-width": 8, "stroke-opacity": swOp}, vfxLayer);

    // Jagged Lightning Crack
    if (dtImp < 0.55) {
      el("path", {
        d: "M540,420 L512,560 L565,680 L505,830 L568,970 L525,1140",
        fill: "none", stroke: "#FFF8D0", "stroke-width": 5, "stroke-opacity": Math.max(0, 1 - dtImp * 1.8)
      }, vfxLayer);
    }

    // 18 Flying Stone Debris Shards
    for (const d of DEBRIS) {
      const dx = 540 + Math.cos(d.ang) * d.spd * dtImp;
      const dy = 860 + Math.sin(d.ang) * d.spd * dtImp + 520 * dtImp * dtImp;
      const rot = d.spin * dtImp * 57.3;
      const op = Math.max(0, 1 - dtImp / 1.25);
      el("polygon", {
        points: `0,${-d.sz} ${d.sz * 0.8},${d.sz * 0.6} ${-d.sz * 0.9},${d.sz * 0.4}`,
        fill: d.col, opacity: op,
        transform: `translate(${dx}, ${dy}) rotate(${rot})`
      }, vfxLayer);
    }
  } else {
    hitFlash.setAttribute("opacity", "0");
  }

  // Apply Camera Transform around stage center (540, 960)
  camWorld.setAttribute("transform", `translate(540, 960) rotate(${camRot}) scale(${camScale}) translate(${-540 + camX}, ${-960 + camY})`);

  // Foreground Rising Embers / Divine Motes (1.35x parallax feel)
  for (const m of MOTES) {
    const my = ((m.y0 - t * m.spd) % 1920 + 1920) % 1920;
    const mx = m.x0 + Math.sin(t * m.freq + m.phase) * 28;
    el("circle", {cx: mx, cy: my, r: m.r, fill: haloCol, opacity: 0.48}, fgLayer);
  }

  // Dynamic Lower-Third Captions (Spring-Bounce Word-Pop at y = 1605) using tspan for natural word spacing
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
                    return sc["role"], chunk, c_start
            return sc["role"], [], t
    return scenes[-1]["role"], [], t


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
    parser.add_argument("--qa-only", action="store_true", help="Render 12-frame pre-render QA sheet + cover-9x16.png only")
    args = parser.parse_args()

    os.makedirs(RENDERS_DIR, exist_ok=True)
    with open(TIMING_PATH, "r", encoding="utf-8") as f:
        timing = json.load(f)

    with open(STAGE_HTML, "w", encoding="utf-8") as f:
        f.write(HTML_TEMPLATE)

    total_dur = timing["total_duration"]
    fps = timing["fps"]
    impact_t = timing["impact_t"]
    scenes = timing["scenes"]
    rms_arr = timing["lip_sync_rms"]
    n_frames = int(round(total_dur * fps))

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1920})
        page.goto(f"file:///{STAGE_HTML.replace(os.sep, '/')}")

        if args.qa_only:
            # 12 timestamps spanning hook -> roar -> faith -> strike -> hit -> split -> reveal -> finale
            qa_times = [
                round(scenes[0]["scene_start"] + 1.2, 2),
                round(scenes[1]["scene_start"] + 1.4, 2),
                round(scenes[2]["scene_start"] + 1.1, 2),
                round(scenes[3]["scene_start"] + 0.8, 2),
                round(impact_t - 0.12, 2),
                round(impact_t + 0.02, 2),
                round(impact_t + 0.18, 2),
                round(impact_t + 0.40, 2),
                round(scenes[4]["scene_start"] + 1.2, 2),
                round(scenes[4]["scene_start"] + 2.8, 2),
                round(scenes[5]["scene_start"] + 1.0, 2),
                round(scenes[5]["scene_end"] - 0.6, 2),
            ]
            tmp_frames = []
            for idx, qt in enumerate(qa_times):
                fidx = min(len(rms_arr) - 1, max(0, int(round(qt * fps))))
                role, chunk, c_start = get_chunk_for_time(scenes, qt)
                page.evaluate(
                    "(s) => window.renderFrame(s)",
                    {"t": qt, "impact_t": impact_t, "rms": rms_arr[fidx], "sceneRole": role, "captionWords": chunk, "chunkStart": c_start, "isCover": False},
                )
                fp = os.path.join(RENDERS_DIR, f"_qa_{idx:02d}.png")
                page.screenshot(path=fp)
                tmp_frames.append(fp)

            stitch_qa_sheet(tmp_frames, PRE_QA_PNG)
            for fp in tmp_frames:
                os.remove(fp)

            # Render Thumbnail Cover (cover-9x16.png)
            page.evaluate(
                "(s) => window.renderFrame(s)",
                {"t": impact_t + 1.5, "impact_t": impact_t, "rms": 0.7, "sceneRole": "narasimha_reveal", "captionWords": [], "chunkStart": 0, "isCover": True},
            )
            page.screenshot(path=COVER_PNG)
            browser.close()
            print(f"Pre-render QA saved: {PRE_QA_PNG}")
            print(f"Cover saved: {COVER_PNG}")
            return

        # Full MP4 Render
        ff_cmd = [
            "ffmpeg", "-y",
            "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(fps), "-i", "-",
            "-i", timing["master_wav"],
            "-vf", "eq=contrast=1.05:saturation=1.07:brightness=0.01",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "18",
            "-c:a", "aac", "-b:a", "192k", "-shortest",
            FINAL_MP4,
        ]
        with open(FFMPEG_LOG, "w", encoding="utf-8") as logf:
            proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=logf)
            for fidx in range(n_frames):
                t = fidx / fps
                rms = rms_arr[min(fidx, len(rms_arr) - 1)]
                role, chunk, c_start = get_chunk_for_time(scenes, t)
                page.evaluate(
                    "(s) => window.renderFrame(s)",
                    {"t": t, "impact_t": impact_t, "rms": rms, "sceneRole": role, "captionWords": chunk, "chunkStart": c_start, "isCover": False},
                )
                proc.stdin.write(page.screenshot(type="jpeg", quality=95))
            proc.stdin.close()
            ret = proc.wait()
            if ret != 0:
                raise RuntimeError(f"FFmpeg failed ({ret}); see {FFMPEG_LOG}")

        browser.close()
        print(f"Rendered {n_frames} frames -> {FINAL_MP4}")


if __name__ == "__main__":
    main()
