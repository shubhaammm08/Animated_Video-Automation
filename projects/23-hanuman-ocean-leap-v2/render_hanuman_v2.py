"""
Studio v2 Glitch-Free PNG-Pipe Playwright Renderer for Project 23 (Hanuman Ocean Leap):
- Faceted Vector + Split-Tone Lighting + character-detailing-pro micro-detailing
- Hanuman (Mukuta, Gada, Rudraksha, Janeu, Sindoor tilak, flowing tail, iris catchlights)
  & Wise Elder Jambavan
- Multi-layer animated ocean waves, Mahendragiri cliff, 2-frame hit flash, shockwave,
  18 spinning rock debris shards, damped screen-shake, anime speed-lines
- Lossless PNG pipe (-vcodec png, -g 15 -bf 0 -crf 16) + --qa-only pre-render check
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
FINAL_MP4 = os.path.join(RENDERS_DIR, "hanuman-ocean-leap-v2-9x16.mp4")
PRE_QA_PNG = os.path.join(RENDERS_DIR, "pre_render_12frame_qa.png")
POST_QA_PNG = os.path.join(RENDERS_DIR, "hanuman_12frame_qa.png")
COVER_PNG = os.path.join(RENDERS_DIR, "cover-9x16.png")
FFMPEG_LOG = os.path.join(RENDERS_DIR, "ffmpeg_v2.log")

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body { width: 1080px; height: 1920px; overflow: hidden; background: #070612; }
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
      <stop id="skyTop" offset="0%" stop-color="#09071A"/>
      <stop id="skyMid" offset="55%" stop-color="#1E1436"/>
      <stop id="skyBot" offset="100%" stop-color="#0B0A18"/>
    </linearGradient>
    <radialGradient id="haloGrad" cx="50%" cy="44%" r="50%">
      <stop id="haloIn" offset="0%" stop-color="#FFB830" stop-opacity="0.52"/>
      <stop id="haloMid" offset="48%" stop-color="#FF5E1A" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="vignetteGrad" cx="50%" cy="48%" r="68%">
      <stop offset="56%" stop-color="#000000" stop-opacity="0"/>
      <stop offset="100%" stop-color="#04040A" stop-opacity="0.65"/>
    </radialGradient>
    <linearGradient id="gold4" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#FFF6C4"/>
      <stop offset="35%" stop-color="#E8AD38"/>
      <stop offset="72%" stop-color="#9A6312"/>
      <stop offset="100%" stop-color="#5C3606"/>
    </linearGradient>
    <linearGradient id="hanSkin" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#FFB36B"/>
      <stop offset="55%" stop-color="#D96B27"/>
      <stop offset="100%" stop-color="#8A340E"/>
    </linearGradient>
    <linearGradient id="jamSkin" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#6C7A9C"/>
      <stop offset="60%" stop-color="#3B4563"/>
      <stop offset="100%" stop-color="#1E2438"/>
    </linearGradient>
    <radialGradient id="beadGrad" cx="35%" cy="30%" r="70%">
      <stop offset="0%" stop-color="#8A4B2A"/>
      <stop offset="60%" stop-color="#4A2210"/>
      <stop offset="100%" stop-color="#1F0B04"/>
    </radialGradient>
    <radialGradient id="irisGold" cx="45%" cy="45%" r="55%">
      <stop offset="0%" stop-color="#FFF8B8"/>
      <stop offset="65%" stop-color="#FF8C00"/>
      <stop offset="100%" stop-color="#5E2000"/>
    </radialGradient>
    <radialGradient id="irisCyan" cx="45%" cy="45%" r="55%">
      <stop offset="0%" stop-color="#7DF9FF"/>
      <stop offset="70%" stop-color="#1A6B9E"/>
      <stop offset="100%" stop-color="#08243D"/>
    </radialGradient>
  </defs>

  <g id="bgSky">
    <rect width="1080" height="1920" fill="url(#skyGrad)"/>
    <path d="M-120,560 Q540,460 1200,560 L1200,1920 L-120,1920 Z" fill="#18122E" opacity="0.55"/>
  </g>

  <g id="bgHalo">
    <circle id="haloCircle" cx="540" cy="760" r="560" fill="url(#haloGrad)"/>
    <g id="concentricRings" opacity="0.35"></g>
  </g>

  <g id="camWorld">
    <g id="envLayer"></g>
    <g id="charLayer"></g>
    <g id="vfxLayer"></g>
  </g>

  <g id="fgParticles"></g>
  <rect width="1080" height="1920" fill="url(#vignetteGrad)" pointer-events="none"/>
  <rect id="hitFlash" width="1080" height="1920" fill="#FFF7D6" opacity="0" pointer-events="none"/>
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

const rng = mulberry32(7077);
const DEBRIS = Array.from({length: 18}, (_, i) => ({
  ang: (rng() - 0.5) * Math.PI * 1.4 - Math.PI * 0.5,
  spd: 300 + rng() * 640,
  spin: (rng() - 0.5) * 14,
  sz: 12 + rng() * 22,
  col: i % 3 === 0 ? "#FFD86B" : (i % 2 === 0 ? "#4E3A32" : "#2A1E1A")
}));

const MOTES = Array.from({length: 30}, () => ({
  x0: rng() * 1080,
  y0: rng() * 1920,
  r: 2.2 + rng() * 4.8,
  spd: 65 + rng() * 130,
  freq: 1.2 + rng() * 2.2,
  phase: rng() * 6.28
}));

function drawRudraksha(parent, cx, cy, count) {
  for (let i = 0; i < count; i++) {
    const t = i / (count - 1) - 0.5;
    el("circle", {cx: cx + t * 136, cy: cy + (1 - 4 * t * t) * 42, r: 7.2, fill: "url(#beadGrad)", stroke: "#1C0A03", "stroke-width": 1.2}, parent);
  }
}

function drawEye(parent, cx, cy, irisId, blinkScale, tilt) {
  const g = el("g", {transform: `translate(${cx},${cy}) rotate(${tilt}) scale(1, ${blinkScale})`}, parent);
  el("ellipse", {cx: 0, cy: 0, rx: 18, ry: 11.5, fill: "#EFECE6", stroke: "#180C0A", "stroke-width": 2.4}, g);
  el("path", {d: "M-18,-2 Q0,-14 18,-2", fill: "none", stroke: "#0E0706", "stroke-width": 4.0, "stroke-linecap": "round"}, g);
  el("circle", {cx: 0, cy: 0.5, r: 8.2, fill: `url(#${irisId})`}, g);
  el("circle", {cx: 0, cy: 0.5, r: 3.8, fill: "#09060A"}, g);
  el("circle", {cx: -2.8, cy: -2.6, r: 2.3, fill: "#FFFFFF"}, g);
}

function drawOceanAndCliff(parent, t, showCliff) {
  // 3-layer rolling ocean waves
  for (let w = 0; w < 3; w++) {
    const baseY = 1220 + w * 95;
    let d = `M-120,${baseY}`;
    for (let x = -120; x <= 1200; x += 120) {
      const y = baseY + Math.sin(x * 0.01 + t * (1.8 + w * 0.5) + w) * 26;
      d += ` Q${x + 60},${y - 24} ${x + 120},${y}`;
    }
    d += " L1200,1920 L-120,1920 Z";
    el("path", {d, fill: w === 0 ? "#0B2447" : (w === 1 ? "#123A6B" : "#1A528C"), opacity: 0.85, stroke: "#4CE0D2", "stroke-width": w === 2 ? 2.5 : 1, "stroke-opacity": 0.35}, parent);
  }
  if (showCliff) {
    el("polygon", {points: "-60,1920 -60,1140 240,1170 390,1360 440,1920", fill: "#211618", stroke: "#FFD86B", "stroke-width": 2.5}, parent);
  }
}

function buildHanuman(opts) {
  const g = el("g", {transform: `translate(${opts.x},${opts.y}) scale(${opts.scale})`});
  const sway = Math.sin((opts.t || 0) * 3.2) * 28;
  // Flowing Vanara Tail
  el("path", {d: `M-65,175 Q${-190 + sway},80 ${-160 - sway},-130 Q${-140 - sway},-210 -95,-190`, fill: "none", stroke: "#D96B27", "stroke-width": 18, "stroke-linecap": "round"}, g);
  el("path", {d: `M-65,175 Q${-190 + sway},80 ${-160 - sway},-130 Q${-140 - sway},-210 -95,-190`, fill: "none", stroke: "#FFD86B", "stroke-width": 3, "stroke-linecap": "round", "stroke-opacity": 0.65}, g);

  // Dhoti + Muscular Torso
  el("path", {d: "M-112,240 L-90,10 Q-85,-30 0,-30 Q85,-30 90,10 L112,240 Z", fill: "#E86A17", stroke: "#FFD86B", "stroke-width": 2.2}, g);
  el("path", {d: "M-86,10 Q-75,-28 0,-28 Q75,-28 86,10 L62,92 Q0,108 -62,92 Z", fill: "url(#hanSkin)"}, g);
  el("path", {d: "M-58,36 Q-25,52 -4,40 M4,40 Q25,52 58,36", fill: "none", stroke: "#090612", "stroke-width": 2.6, "stroke-opacity": 0.32}, g);
  // Uttariya Sash + Janeu + Rudraksha
  el("path", {d: "M-82,-12 L74,240 L110,240 L-44,-22 Z", fill: "url(#gold4)", stroke: "#FFF6C4", "stroke-width": 1.6}, g);
  el("path", {d: "M-64,-22 Q10,95 62,195", fill: "none", stroke: "#FFF6D6", "stroke-width": 3}, g);
  drawRudraksha(g, 0, 22, 9);

  // Right Arm + Golden Gada (Mace)
  const armG = el("g", {transform: `translate(90, 12) rotate(${opts.armAngle || 0})`}, g);
  el("path", {d: "M-12,0 L28,96 L12,104 L-22,12 Z", fill: "url(#hanSkin)", stroke: "#FFD86B", "stroke-width": 1.5}, armG);
  el("rect", {x: -16, y: 26, width: 36, height: 14, rx: 4, fill: "url(#gold4)"}, armG);
  el("circle", {cx: 22, cy: 108, r: 20, fill: "url(#hanSkin)", stroke: "#FFD86B", "stroke-width": 2}, armG);
  if (opts.showGada !== false) {
    el("rect", {x: 16, y: -45, width: 12, height: 165, rx: 4, fill: "url(#gold4)"}, armG);
    el("circle", {cx: 22, cy: -62, r: 34, fill: "url(#gold4)", stroke: "#FFF6C4", "stroke-width": 2}, armG);
  }

  // Neck + Head
  el("rect", {x: -26, y: -74, width: 52, height: 54, rx: 12, fill: "url(#hanSkin)"}, g);
  el("path", {d: "M-62,-175 Q-64,-242 0,-242 Q64,-242 62,-175 L56,-110 Q52,-68 0,-64 Q-52,-68 -56,-110 Z", fill: "url(#hanSkin)", stroke: "#FFD86B", "stroke-width": 2}, g);
  // Kundal Earrings + Mukuta Crown
  el("circle", {cx: -65, cy: -132, r: 13, fill: "none", stroke: "url(#gold4)", "stroke-width": 5.5}, g);
  el("circle", {cx: 65, cy: -132, r: 13, fill: "none", stroke: "url(#gold4)", "stroke-width": 5.5}, g);
  el("polygon", {points: "-52,-225 -34,-276 0,-328 34,-276 52,-225", fill: "url(#gold4)", stroke: "#FFF6C4", "stroke-width": 2}, g);
  el("rect", {x: -56, y: -232, width: 112, height: 18, rx: 5, fill: "url(#gold4)"}, g);
  el("polygon", {points: "0,-288 10,-266 0,-246 -10,-266", fill: "#FF3B30", stroke: "#FFF6C4", "stroke-width": 1.5}, g);

  // Sindoor Tilak
  el("polygon", {points: "0,-212 6,-186 0,-176 -6,-186", fill: "#FF3B30"}, g);

  // Eyes + Nose + Mouth
  drawEye(g, -26, -152, "irisGold", opts.blink, opts.browTilt || 0);
  drawEye(g, 26, -152, "irisGold", opts.blink, -(opts.browTilt || 0));
  el("path", {d: "M0,-150 L-4,-118 L5,-116", fill: "none", stroke: "#FFF6D6", "stroke-width": 2, "stroke-opacity": 0.45}, g);
  const mh = 3 + opts.mouthOpen * 18;
  el("ellipse", {cx: 0, cy: -94, rx: 16, ry: mh * 0.65, fill: "#2B080A"}, g);

  if (opts.tearY !== undefined) {
    el("path", {d: `M-28,${-135+opts.tearY} Q-34,${-120+opts.tearY} -28,${-116+opts.tearY} Q-22,${-120+opts.tearY} -28,${-135+opts.tearY} Z`, fill: "#A6F4FF", opacity: 0.9}, g);
  }
  // Vertical Split-Tone Atmospheric Shadow Overlay
  el("path", {d: "M0,-242 Q64,-242 62,-175 L56,-110 Q52,-68 0,-64 L0,-30 Q85,-30 90,10 L112,240 L0,240 Z", fill: "#090612", opacity: 0.34, "pointer-events": "none"}, g);
  return g;
}

function buildJambavan(opts) {
  const g = el("g", {transform: `translate(${opts.x},${opts.y}) scale(${opts.scale})`});
  el("path", {d: "M-116,240 L-92,10 Q-85,-30 0,-30 Q85,-30 92,10 L116,240 Z", fill: "#2B2240", stroke: "#7DF9FF", "stroke-width": 2.2}, g);
  drawRudraksha(g, 0, 22, 9);
  const armG = el("g", {transform: `translate(-92, 12) rotate(${opts.armAngle || 0})`}, g);
  el("path", {d: "M12,0 L-28,96 L-12,104 L22,12 Z", fill: "url(#jamSkin)", stroke: "#7DF9FF", "stroke-width": 1.5}, armG);
  el("circle", {cx: -22, cy: 108, r: 20, fill: "url(#jamSkin)", stroke: "#7DF9FF", "stroke-width": 1.5}, armG);
  el("rect", {x: -26, y: -74, width: 52, height: 54, rx: 12, fill: "url(#jamSkin)"}, g);
  el("path", {d: "M-64,-175 Q-66,-242 0,-242 Q66,-242 64,-175 L58,-110 Q52,-68 0,-64 Q-52,-68 -58,-110 Z", fill: "url(#jamSkin)", stroke: "#7DF9FF", "stroke-width": 2}, g);
  // Elder Silver Beard
  el("path", {d: "M-52,-108 Q0,-12 52,-108 L32,-48 Q0,-24 -32,-48 Z", fill: "#CBD5E1"}, g);
  drawEye(g, -26, -152, "irisCyan", opts.blink, -4);
  drawEye(g, 26, -152, "irisCyan", opts.blink, 4);
  const mh = 3 + opts.mouthOpen * 16;
  el("ellipse", {cx: 0, cy: -96, rx: 15, ry: mh * 0.65, fill: "#180A14"}, g);
  el("path", {d: "M0,-242 Q66,-242 64,-175 L58,-110 Q52,-68 0,-64 L0,-30 Q85,-30 92,10 L116,240 L0,240 Z", fill: "#090612", opacity: 0.36, "pointer-events": "none"}, g);
  return g;
}

window.renderFrame = function(state) {
  const t = state.t;
  const leapT = state.leap_t;
  const dtLeap = t - leapT;

  const skyTop = document.getElementById("skyTop");
  const skyMid = document.getElementById("skyMid");
  const haloIn = document.getElementById("haloIn");
  const haloMid = document.getElementById("haloMid");
  const envLayer = document.getElementById("envLayer");
  const charLayer = document.getElementById("charLayer");
  const vfxLayer = document.getElementById("vfxLayer");
  const fgLayer = document.getElementById("fgParticles");
  const capLayer = document.getElementById("captionLayer");
  const rings = document.getElementById("concentricRings");
  const camWorld = document.getElementById("camWorld");
  const hitFlash = document.getElementById("hitFlash");

  envLayer.innerHTML = "";
  charLayer.innerHTML = "";
  vfxLayer.innerHTML = "";
  fgLayer.innerHTML = "";
  capLayer.innerHTML = "";
  rings.innerHTML = "";

  const bMod = t % 3.0;
  const blink = (bMod > 2.86) ? Math.max(0.08, Math.abs(bMod - 2.93) / 0.07) : 1.0;

  let camScale = 1.0, camX = 0, camY = 0, camRot = 0;
  let haloCol = "#FFB830", haloSec = "#FF5E1A";
  const hanMouth = (state.activeSpeaker === "hanuman") ? state.rms : 0.0;
  const jamMouth = (state.activeSpeaker === "jambavan") ? state.rms : 0.0;
  const breath = Math.sin(t * 2.4) * 2.5;

  if (state.isCover) {
    skyTop.setAttribute("stop-color", "#0A061C");
    skyMid.setAttribute("stop-color", "#2E1538");
    drawOceanAndCliff(envLayer, 2.0, false);
    charLayer.appendChild(buildHanuman({x: 540, y: 920, scale: 1.48, mouthOpen: 0.45, blink: 1.0, armAngle: -115, browTilt: 8, t: 1.0}));
    const t1 = el("text", {x: 540, y: 250, class: "cover-title", fill: "#FFD23F"}, capLayer);
    t1.textContent = "FEARLESS";
    const t2 = el("text", {x: 540, y: 350, class: "cover-title", fill: "#FFF8F0"}, capLayer);
    t2.textContent = "LEAP!";
  } else if (state.sceneRole === "hook") {
    const p = Math.min(1, t / 3.5);
    camScale = 1.26 + 0.14 * p;
    camRot = 2.0 - 1.0 * p;
    haloCol = "#FF7B1A"; haloSec = "#4A1836";
    charLayer.appendChild(buildHanuman({x: 540, y: 960 + breath, scale: 1.32, mouthOpen: hanMouth, blink, armAngle: -10, browTilt: -6, t}));
  } else if (state.sceneRole === "ocean_despair") {
    camScale = 1.0 + 0.05 * Math.sin(t * 0.6);
    haloCol = "#38BDF8"; haloSec = "#0B2447";
    drawOceanAndCliff(envLayer, t, true);
    charLayer.appendChild(buildHanuman({x: 260, y: 1010 + breath, scale: 0.92, mouthOpen: hanMouth, blink, armAngle: 10, browTilt: -5, t}));
    charLayer.appendChild(buildJambavan({x: 780, y: 990 - breath * 0.6, scale: 0.96, mouthOpen: jamMouth, blink, armAngle: 20}));
  } else if (state.sceneRole === "hanuman_doubt") {
    camScale = 1.22 + 0.06 * Math.sin(t * 0.7);
    haloCol = "#4CE0D2"; haloSec = "#134E6F";
    const tearY = ((t * 28) % 36);
    charLayer.appendChild(buildHanuman({x: 540, y: 950 + breath, scale: 1.24, mouthOpen: hanMouth, blink, armAngle: 12, browTilt: -8, tearY, t}));
  } else if (state.sceneRole === "jambavan_awaken") {
    camScale = 1.05 + 0.08 * Math.sin(t * 0.8);
    camRot = -1.5;
    haloCol = "#FFD23F"; haloSec = "#FF6A00";
    // Glowing Sun behind Jambavan's reminder
    el("circle", {cx: 540, cy: 460, r: 140, fill: "#FFD23F", opacity: 0.35}, envLayer);
    charLayer.appendChild(buildJambavan({x: 700, y: 960 + breath * 0.6, scale: 1.12, mouthOpen: jamMouth, blink, armAngle: 125}));
    charLayer.appendChild(buildHanuman({x: 330, y: 1010 - breath, scale: 0.95, mouthOpen: hanMouth, blink, armAngle: -15, browTilt: 5, t}));
  } else if (state.sceneRole === "virat_leap") {
    const p = Math.min(1, Math.max(0, dtLeap / 3.8));
    camScale = 1.15 - 0.15 * p;
    haloCol = "#FFD86B"; haloSec = "#FF5E1A";
    drawOceanAndCliff(envLayer, t, true);
    // Hanuman grows Virat and rockets upward!
    const hScale = 1.05 + 0.45 * Math.min(1, p * 1.4);
    const hY = 1040 - Math.max(0, dtLeap - 0.4) * 95;
    charLayer.appendChild(buildHanuman({x: 540, y: Math.max(660, hY), scale: hScale, mouthOpen: hanMouth, blink, armAngle: -135, browTilt: 10, t}));
    // Anime Speed Lines
    for (let s = 0; s < 22; s++) {
      const ang = (s / 22) * Math.PI * 2 + Math.floor(t * 15) * 0.05;
      el("line", {
        x1: 540 + Math.cos(ang) * 420, y1: 860 + Math.sin(ang) * 420,
        x2: 540 + Math.cos(ang) * 960, y2: 860 + Math.sin(ang) * 960,
        stroke: "#FFE885", "stroke-width": 2.5, "stroke-opacity": 0.30
      }, vfxLayer);
    }
  } else {
    camScale = 0.98 + 0.04 * Math.sin(t * 0.6);
    haloCol = "#FFD86B"; haloSec = "#9B4DFF";
    drawOceanAndCliff(envLayer, t, false);
    charLayer.appendChild(buildHanuman({x: 540, y: 840 + breath, scale: 1.28, mouthOpen: hanMouth, blink, armAngle: -115, browTilt: 6, t}));
  }

  haloIn.setAttribute("stop-color", haloCol);
  haloMid.setAttribute("stop-color", haloSec);

  for (let r = 1; r <= 4; r++) {
    el("circle", {
      cx: 540, cy: 760, r: 160 + r * 95 + Math.sin(t * 2 + r) * 8,
      fill: "none", stroke: haloCol, "stroke-width": 2.0, "stroke-opacity": 0.42 - r * 0.08
    }, rings);
  }

  // Launch Impact VFX at leap_t (2-frame flash + shockwave + 18 debris shards + screen shake)
  if (!state.isCover && dtLeap >= 0 && dtLeap < 1.35) {
    hitFlash.setAttribute("opacity", dtLeap < 0.075 ? "0.66" : "0");
    const amp = 36 * Math.exp(-7.5 * dtLeap);
    camX += amp * Math.sin(42 * dtLeap);
    camY += amp * Math.cos(53 * dtLeap) * 0.7;
    el("circle", {cx: 540, cy: 1020, r: 24 + dtLeap * 620, fill: "none", stroke: "#FFE885", "stroke-width": 8, "stroke-opacity": Math.max(0, 0.85 - dtLeap * 1.3)}, vfxLayer);
    for (const d of DEBRIS) {
      const dx = 540 + Math.cos(d.ang) * d.spd * dtLeap;
      const dy = 1080 + Math.sin(d.ang) * d.spd * dtLeap + 520 * dtLeap * dtLeap;
      el("polygon", {
        points: `0,${-d.sz} ${d.sz * 0.8},${d.sz * 0.6} ${-d.sz * 0.9},${d.sz * 0.4}`,
        fill: d.col, opacity: Math.max(0, 1 - dtLeap / 1.25),
        transform: `translate(${dx}, ${dy}) rotate(${d.spin * dtLeap * 57.3})`
      }, vfxLayer);
    }
  } else {
    hitFlash.setAttribute("opacity", "0");
  }

  camWorld.setAttribute("transform", `translate(540, 960) rotate(${camRot}) scale(${camScale}) translate(${-540 + camX}, ${-960 + camY})`);

  for (const m of MOTES) {
    const my = ((m.y0 - t * m.spd) % 1920 + 1920) % 1920;
    const mx = m.x0 + Math.sin(t * m.freq + m.phase) * 24;
    el("circle", {cx: mx, cy: my, r: m.r, fill: haloCol, opacity: 0.46}, fgLayer);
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
    leap_t = timing["leap_t"]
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
                round(scenes[1]["scene_end"] - 1.2, 2),
                round(scenes[2]["scene_start"] + 1.4, 2),
                round(scenes[3]["scene_start"] + 1.5, 2),
                round(scenes[3]["scene_end"] - 1.0, 2),
                round(leap_t + 0.02, 2),
                round(leap_t + 0.22, 2),
                round(scenes[4]["scene_start"] + 2.2, 2),
                round(scenes[4]["scene_end"] - 0.8, 2),
                round(scenes[5]["scene_start"] + 1.5, 2),
                round(scenes[5]["scene_end"] - 0.8, 2),
            ]
            tmp_frames = []
            for idx, qt in enumerate(qa_times):
                fidx = min(len(rms_arr) - 1, max(0, int(round(qt * fps))))
                sc, chunk, c_start = get_chunk_for_time(scenes, qt)
                page.evaluate(
                    "(s) => window.renderFrame(s)",
                    {
                        "t": qt, "leap_t": leap_t, "rms": rms_arr[fidx],
                        "sceneRole": sc["role"], "activeSpeaker": sc["speaker"],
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
                {"t": leap_t + 2.0, "leap_t": leap_t, "rms": 0.5, "sceneRole": "finale", "captionWords": [], "chunkStart": 0, "isCover": True},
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
                        "t": t, "leap_t": leap_t, "rms": rms,
                        "sceneRole": sc["role"], "activeSpeaker": sc["speaker"],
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
