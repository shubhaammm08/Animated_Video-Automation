"""
Studio v2 Glitch-Free PNG-Pipe Playwright Renderer for Project 24 (Krishna & Shishupala):
- Uses all 29 skills:
  * speaker-lip-sync-director: closed mouths on Female Narrator beats, activeSpeaker-only RMS
  * character-detailing-pro: Mor Pankh Mukuta, Urdhva Pundra, Vaijayanti mala, 10 o'clock catchlights
  * action-vfx-particles: spinning 12-blade Sudarshan Chakra, 2-frame hit-flash, shockwave, sparks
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
FINAL_MP4 = os.path.join(RENDERS_DIR, "krishna-shishupala-v2-9x16.mp4")
PRE_QA_PNG = os.path.join(RENDERS_DIR, "pre_render_12frame_qa.png")
POST_QA_PNG = os.path.join(RENDERS_DIR, "krishna_12frame_qa.png")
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
  .hud-text {
    font-family: 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 900;
    font-size: 36px;
    text-anchor: middle;
    fill: #FFF6D6;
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
      <stop id="skyTop" offset="0%" stop-color="#08071A"/>
      <stop id="skyMid" offset="55%" stop-color="#19163B"/>
      <stop id="skyBot" offset="100%" stop-color="#090816"/>
    </linearGradient>
    <radialGradient id="haloGrad" cx="50%" cy="44%" r="50%">
      <stop id="haloIn" offset="0%" stop-color="#38F2FF" stop-opacity="0.48"/>
      <stop id="haloMid" offset="48%" stop-color="#FFD23F" stop-opacity="0.20"/>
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
    <linearGradient id="krishSkin" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#66C2FF"/>
      <stop offset="55%" stop-color="#2876C9"/>
      <stop offset="100%" stop-color="#123D78"/>
    </linearGradient>
    <linearGradient id="shishSkin" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#B84B3C"/>
      <stop offset="55%" stop-color="#7D2620"/>
      <stop offset="100%" stop-color="#471110"/>
    </linearGradient>
    <radialGradient id="beadGrad" cx="35%" cy="30%" r="70%">
      <stop offset="0%" stop-color="#FFFDF0"/>
      <stop offset="65%" stop-color="#D4AF37"/>
      <stop offset="100%" stop-color="#6E4E0A"/>
    </radialGradient>
    <radialGradient id="irisCyan" cx="45%" cy="45%" r="55%">
      <stop offset="0%" stop-color="#7DF9FF"/>
      <stop offset="70%" stop-color="#1A6B9E"/>
      <stop offset="100%" stop-color="#08243D"/>
    </radialGradient>
    <radialGradient id="irisRed" cx="45%" cy="45%" r="55%">
      <stop offset="0%" stop-color="#FF5E3A"/>
      <stop offset="70%" stop-color="#8A140B"/>
      <stop offset="100%" stop-color="#2B0302"/>
    </radialGradient>
  </defs>

  <g id="bgSky">
    <rect width="1080" height="1920" fill="url(#skyGrad)"/>
    <path d="M-120,560 Q540,460 1200,560 L1200,1920 L-120,1920 Z" fill="#131632" opacity="0.55"/>
    <path d="M-120,980 Q540,900 1200,980 L1200,1920 L-120,1920 Z" fill="#0B0C1E" opacity="0.72"/>
  </g>

  <g id="bgHalo">
    <circle id="haloCircle" cx="540" cy="780" r="560" fill="url(#haloGrad)"/>
    <g id="concentricRings" opacity="0.35"></g>
  </g>

  <g id="camWorld">
    <g id="archwayGroup" opacity="0">
      <path d="M160,1620 L160,600 A380,380 0 0,1 920,600 L920,1620 Z" fill="#0D0A1A" fill-opacity="0.74" stroke="url(#gold4)" stroke-width="8"/>
      <polygon points="540,185 568,228 540,265 512,228" fill="url(#gold4)" stroke="#FFF6C4" stroke-width="2"/>
    </g>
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

const rng = mulberry32(9191);
const SPARKS = Array.from({length: 18}, (_, i) => ({
  ang: (rng() - 0.5) * Math.PI * 1.6,
  spd: 340 + rng() * 640,
  spin: (rng() - 0.5) * 14,
  sz: 10 + rng() * 18,
  col: i % 2 === 0 ? "#FFD86B" : "#38F2FF"
}));

const MOTES = Array.from({length: 30}, () => ({
  x0: rng() * 1080,
  y0: rng() * 1920,
  r: 2.2 + rng() * 4.8,
  spd: 60 + rng() * 125,
  freq: 1.2 + rng() * 2.2,
  phase: rng() * 6.28
}));

function drawMala(parent, cx, cy, count) {
  for (let i = 0; i < count; i++) {
    const t = i / (count - 1) - 0.5;
    el("circle", {cx: cx + t * 136, cy: cy + (1 - 4 * t * t) * 42, r: 7.2, fill: "url(#beadGrad)", stroke: "#3A2806", "stroke-width": 1.2}, parent);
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

function drawSudarshanChakra(parent, cx, cy, r, rotDeg) {
  const g = el("g", {transform: `translate(${cx},${cy}) rotate(${rotDeg})`}, parent);
  el("circle", {cx: 0, cy: 0, r: r + 14, fill: "#FFD23F", opacity: 0.25}, g);
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2;
    const x1 = Math.cos(a - 0.14) * (r * 0.72), y1 = Math.sin(a - 0.14) * (r * 0.72);
    const x2 = Math.cos(a) * (r + 18), y2 = Math.sin(a) * (r + 18);
    const x3 = Math.cos(a + 0.14) * (r * 0.72), y3 = Math.sin(a + 0.14) * (r * 0.72);
    el("polygon", {points: `${x1},${y1} ${x2},${y2} ${x3},${y3}`, fill: "url(#gold4)", stroke: "#FFF6C4", "stroke-width": 1.5}, g);
  }
  el("circle", {cx: 0, cy: 0, r: r * 0.74, fill: "none", stroke: "url(#gold4)", "stroke-width": 8}, g);
  el("circle", {cx: 0, cy: 0, r: r * 0.28, fill: "#38F2FF", stroke: "#FFF6C4", "stroke-width": 2}, g);
}

function buildKrishna(opts) {
  const g = el("g", {transform: `translate(${opts.x},${opts.y}) scale(${opts.scale})`});
  // Pitambara Robe + Blue Torso
  el("path", {d: "M-112,240 L-90,10 Q-85,-30 0,-30 Q85,-30 90,10 L112,240 Z", fill: "#E8AD38", stroke: "#FFF6C4", "stroke-width": 2.2}, g);
  el("path", {d: "M-86,10 Q-75,-28 0,-28 Q75,-28 86,10 L62,92 Q0,108 -62,92 Z", fill: "url(#krishSkin)"}, g);
  el("path", {d: "M-82,-12 L74,240 L110,240 L-44,-22 Z", fill: "#B8251E", stroke: "#FFD86B", "stroke-width": 1.6}, g);
  el("path", {d: "M-64,-22 Q10,95 62,195", fill: "none", stroke: "#FFF6D6", "stroke-width": 3}, g);
  drawMala(g, 0, 22, 9);

  // Right Hand (for raising Sudarshan Chakra or Abhaya Mudra)
  const armG = el("g", {transform: `translate(90, 12) rotate(${opts.armAngle || 0})`}, g);
  el("path", {d: "M-12,0 L28,96 L12,104 L-22,12 Z", fill: "url(#krishSkin)", stroke: "#7DF9FF", "stroke-width": 1.5}, armG);
  el("rect", {x: -16, y: 26, width: 36, height: 14, rx: 4, fill: "url(#gold4)"}, armG);
  el("circle", {cx: 22, cy: 108, r: 20, fill: "url(#krishSkin)", stroke: "#7DF9FF", "stroke-width": 1.5}, armG);

  // Neck + Head
  el("rect", {x: -26, y: -74, width: 52, height: 54, rx: 12, fill: "url(#krishSkin)"}, g);
  el("path", {d: "M-62,-175 Q-64,-242 0,-242 Q64,-242 62,-175 L56,-110 Q52,-68 0,-64 Q-52,-68 -56,-110 Z", fill: "url(#krishSkin)", stroke: "#7DF9FF", "stroke-width": 2}, g);
  // Kundal Earrings + Mukuta + Mor Pankh (Peacock Feather)
  el("circle", {cx: -65, cy: -132, r: 13, fill: "none", stroke: "url(#gold4)", "stroke-width": 5.5}, g);
  el("circle", {cx: 65, cy: -132, r: 13, fill: "none", stroke: "url(#gold4)", "stroke-width": 5.5}, g);
  // Mor Pankh behind Mukuta
  el("ellipse", {cx: 26, cy: -348, rx: 22, ry: 38, transform: "rotate(18 26 -348)", fill: "#10B981", stroke: "#FFD23F", "stroke-width": 2}, g);
  el("circle", {cx: 28, cy: -354, r: 10, fill: "#1D4ED8", stroke: "#38F2FF", "stroke-width": 1.5}, g);
  el("polygon", {points: "-52,-225 -34,-276 0,-328 34,-276 52,-225", fill: "url(#gold4)", stroke: "#FFF6C4", "stroke-width": 2}, g);
  el("rect", {x: -56, y: -232, width: 112, height: 18, rx: 5, fill: "url(#gold4)"}, g);
  el("polygon", {points: "0,-288 10,-266 0,-246 -10,-266", fill: "#38F2FF", stroke: "#FFF6C4", "stroke-width": 1.5}, g);

  // Urdhva Pundra Tilak
  el("path", {d: "M-8,-214 L-8,-182 Q0,-176 8,-182 L8,-214", fill: "none", stroke: "#FFF6E5", "stroke-width": 3.5, "stroke-linecap": "round"}, g);
  el("line", {x1: 0, y1: -206, x2: 0, y2: -182, stroke: "#FF3B30", "stroke-width": 3}, g);

  drawEye(g, -26, -152, "irisCyan", opts.blink, opts.browTilt || -3);
  drawEye(g, 26, -152, "irisCyan", opts.blink, -(opts.browTilt || -3));
  el("path", {d: "M0,-150 L-4,-118 L5,-116", fill: "none", stroke: "#FFF6D6", "stroke-width": 2, "stroke-opacity": 0.45}, g);

  const mh = 3 + opts.mouthOpen * 16;
  if (opts.smile && opts.mouthOpen < 0.05) {
    el("path", {d: "M-16,-96 Q0,-86 16,-96", fill: "none", stroke: "#180A14", "stroke-width": 3.2, "stroke-linecap": "round"}, g);
  } else {
    el("ellipse", {cx: 0, cy: -94, rx: 15, ry: mh * 0.65, fill: "#240812"}, g);
  }
  el("path", {d: "M0,-242 Q64,-242 62,-175 L56,-110 Q52,-68 0,-64 L0,-30 Q85,-30 90,10 L112,240 L0,240 Z", fill: "#090612", opacity: 0.34, "pointer-events": "none"}, g);
  return g;
}

function buildShishupala(opts) {
  const g = el("g", {transform: `translate(${opts.x},${opts.y}) scale(${opts.scale})`});
  el("path", {d: "M-112,240 L-90,10 Q-85,-30 0,-30 Q85,-30 90,10 L112,240 Z", fill: "#8A241E", stroke: "#FFD86B", "stroke-width": 2.2}, g);
  el("path", {d: "M-86,10 Q-75,-28 0,-28 Q75,-28 86,10 L62,92 Q0,108 -62,92 Z", fill: "url(#shishSkin)"}, g);
  el("path", {d: "M-82,-12 L74,240 L110,240 L-44,-22 Z", fill: "#D69429", stroke: "#FFF6C4", "stroke-width": 1.6}, g);
  const armG = el("g", {transform: `translate(-90, 12) rotate(${opts.armAngle || 0})`}, g);
  el("path", {d: "M12,0 L-28,96 L-12,104 L22,12 Z", fill: "url(#shishSkin)", stroke: "#FFD86B", "stroke-width": 1.5}, armG);
  el("circle", {cx: -22, cy: 108, r: 20, fill: "url(#gold4)", stroke: "#FFF6C4", "stroke-width": 1.5}, armG);

  el("rect", {x: -26, y: -74, width: 52, height: 54, rx: 12, fill: "url(#shishSkin)"}, g);
  el("path", {d: "M-62,-175 Q-64,-242 0,-242 Q64,-242 62,-175 L56,-110 Q52,-68 0,-64 Q-52,-68 -56,-110 Z", fill: "url(#shishSkin)", stroke: "#FFD86B", "stroke-width": 2}, g);
  el("polygon", {points: "-52,-225 -34,-276 0,-328 34,-276 52,-225", fill: "url(#gold4)", stroke: "#FFF6C4", "stroke-width": 2}, g);
  el("rect", {x: -56, y: -232, width: 112, height: 18, rx: 5, fill: "url(#gold4)"}, g);
  el("polygon", {points: "0,-288 10,-266 0,-246 -10,-266", fill: "#FF3B30"}, g);

  drawEye(g, -26, -152, "irisRed", opts.blink, 14);
  drawEye(g, 26, -152, "irisRed", opts.blink, -14);
  const mh = 3 + opts.mouthOpen * 20;
  if (opts.roar) {
    el("ellipse", {cx: 0, cy: -94, rx: 20, ry: Math.max(8, mh), fill: "#240608"}, g);
    el("polygon", {points: "-14,-100 -9,-86 -4,-100", fill: "#FFFDF5"}, g);
    el("polygon", {points: "14,-100 9,-86 4,-100", fill: "#FFFDF5"}, g);
  } else {
    el("ellipse", {cx: 0, cy: -94, rx: 15, ry: mh * 0.65, fill: "#2B080A"}, g);
  }
  el("path", {d: "M0,-242 Q64,-242 62,-175 L56,-110 Q52,-68 0,-64 L0,-30 Q85,-30 90,10 L112,240 L0,240 Z", fill: "#090612", opacity: 0.36, "pointer-events": "none"}, g);
  return g;
}

function drawSinHUD(parent, label) {
  el("rect", {x: 340, y: 230, width: 400, height: 58, rx: 16, fill: "#2B0910", stroke: "#FFD23F", "stroke-width": 3}, parent);
  const tx = el("text", {x: 540, y: 271, class: "hud-text"}, parent);
  tx.textContent = label;
}

window.renderFrame = function(state) {
  const t = state.t;
  const chakraT = state.chakra_t;
  const dtCh = t - chakraT;

  const skyTop = document.getElementById("skyTop");
  const skyMid = document.getElementById("skyMid");
  const haloIn = document.getElementById("haloIn");
  const haloMid = document.getElementById("haloMid");
  const arch = document.getElementById("archwayGroup");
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

  const bMod = t % 3.0;
  const blink = (bMod > 2.86) ? Math.max(0.08, Math.abs(bMod - 2.93) / 0.07) : 1.0;

  // Strict Active-Speaker Lip-Sync Gating (speaker-lip-sync-director)
  const krishMouth = (state.activeSpeaker === "krishna") ? state.rms : 0.0;
  const shishMouth = (state.activeSpeaker === "shishupala") ? state.rms : 0.0;
  const breath = Math.sin(t * 2.4) * 2.5;

  let camScale = 1.0, camX = 0, camY = 0, camRot = 0;
  let haloCol = "#38F2FF", haloSec = "#FFD23F";

  if (state.isCover) {
    skyTop.setAttribute("stop-color", "#08071C");
    skyMid.setAttribute("stop-color", "#26123B");
    arch.setAttribute("opacity", "1");
    charLayer.appendChild(buildKrishna({x: 540, y: 950, scale: 1.42, mouthOpen: 0.0, smile: true, blink: 1.0, armAngle: -135}));
    drawSudarshanChakra(vfxLayer, 735, 760, 105, 25);
    const t1 = el("text", {x: 540, y: 240, class: "cover-title", fill: "#FFD23F"}, capLayer);
    t1.textContent = "100TH";
    const t2 = el("text", {x: 540, y: 340, class: "cover-title", fill: "#FFF8F0"}, capLayer);
    t2.textContent = "SIN!";
  } else if (state.sceneRole === "hook") {
    const p = Math.min(1, t / 3.5);
    camScale = 1.24 + 0.14 * p;
    camRot = 1.5 - 0.8 * p;
    arch.setAttribute("opacity", "0");
    charLayer.appendChild(buildKrishna({x: 540, y: 960 + breath, scale: 1.28, mouthOpen: krishMouth, smile: true, blink, armAngle: -10}));
  } else if (state.sceneRole === "sabha_insult") {
    camScale = 1.02 + 0.05 * Math.sin(t * 0.8);
    camRot = -1.8;
    haloCol = "#FF5733"; haloSec = "#8A140B";
    arch.setAttribute("opacity", "1");
    drawSinHUD(vfxLayer, "SINS: 99 / 100");
    charLayer.appendChild(buildKrishna({x: 315, y: 990 + breath, scale: 0.94, mouthOpen: krishMouth, smile: true, blink, armAngle: 10}));
    charLayer.appendChild(buildShishupala({x: 755, y: 950 - breath, scale: 1.14, mouthOpen: shishMouth, roar: true, blink, armAngle: 115}));
  } else if (state.sceneRole === "mother_promise") {
    camScale = 1.16 + 0.06 * Math.sin(t * 0.7);
    haloCol = "#4CE0D2"; haloSec = "#1B3B8A";
    arch.setAttribute("opacity", "0");
    drawSinHUD(vfxLayer, "MOTHER'S PROMISE: 100");
    charLayer.appendChild(buildKrishna({x: 540, y: 960 + breath, scale: 1.22, mouthOpen: krishMouth, smile: true, blink, armAngle: -15}));
  } else if (state.sceneRole === "krishna_warning") {
    camScale = 1.10 + 0.08 * Math.sin(t * 0.8);
    haloCol = "#38F2FF"; haloSec = "#FFD23F";
    arch.setAttribute("opacity", "1");
    drawSinHUD(vfxLayer, "99 COMPLETE...");
    charLayer.appendChild(buildKrishna({x: 360, y: 960 + breath, scale: 1.14, mouthOpen: krishMouth, smile: false, blink, armAngle: -125, browTilt: 6}));
    charLayer.appendChild(buildShishupala({x: 770, y: 990 - breath, scale: 0.95, mouthOpen: shishMouth, roar: false, blink, armAngle: 20}));
  } else if (state.sceneRole === "chakra_climax") {
    const p = Math.min(1, Math.max(0, dtCh / 3.2));
    camScale = 1.16 - 0.14 * p;
    haloCol = "#FFD23F"; haloSec = "#FF5E1A";
    arch.setAttribute("opacity", "1");
    drawSinHUD(vfxLayer, "100 / 100 — SUDARSHAN!");
    charLayer.appendChild(buildKrishna({x: 340, y: 970 + breath, scale: 1.12, mouthOpen: krishMouth, smile: false, blink, armAngle: -140, browTilt: 8}));
    // Spinning Sudarshan Chakra flying across toward Shishupala!
    const chX = 500 + Math.min(280, Math.max(0, dtCh) * 180);
    const chY = 780 + Math.sin(dtCh * 4) * 18;
    drawSudarshanChakra(vfxLayer, chX, chY, 92, t * 720);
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
    haloCol = "#FFD86B"; haloSec = "#38F2FF";
    arch.setAttribute("opacity", "0");
    charLayer.appendChild(buildKrishna({x: 540, y: 920 + breath, scale: 1.28, mouthOpen: krishMouth, smile: true, blink, armAngle: -135}));
    drawSudarshanChakra(vfxLayer, 705, 750, 74, t * 360);
  }

  haloIn.setAttribute("stop-color", haloCol);
  haloMid.setAttribute("stop-color", haloSec);

  for (let r = 1; r <= 4; r++) {
    el("circle", {
      cx: 540, cy: 780, r: 160 + r * 95 + Math.sin(t * 2 + r) * 8,
      fill: "none", stroke: haloCol, "stroke-width": 2.0, "stroke-opacity": 0.42 - r * 0.08
    }, rings);
  }

  // Impact VFX at chakra_t (2-frame flash + shockwave + 18 sparks + damped screen shake)
  if (!state.isCover && dtCh >= 0 && dtCh < 1.35) {
    hitFlash.setAttribute("opacity", dtCh < 0.075 ? "0.66" : "0");
    const amp = 36 * Math.exp(-7.5 * dtCh);
    camX += amp * Math.sin(42 * dtCh);
    camY += amp * Math.cos(53 * dtCh) * 0.7;
    el("circle", {cx: 540, cy: 820, r: 24 + dtCh * 620, fill: "none", stroke: "#FFE885", "stroke-width": 8, "stroke-opacity": Math.max(0, 0.85 - dtCh * 1.3)}, vfxLayer);
    for (const d of SPARKS) {
      const dx = 540 + Math.cos(d.ang) * d.spd * dtCh;
      const dy = 820 + Math.sin(d.ang) * d.spd * dtCh + 420 * dtCh * dtCh;
      el("polygon", {
        points: `0,${-d.sz} ${d.sz * 0.7},${d.sz * 0.5} ${-d.sz * 0.8},${d.sz * 0.4}`,
        fill: d.col, opacity: Math.max(0, 1 - dtCh / 1.25),
        transform: `translate(${dx}, ${dy}) rotate(${d.spin * dtCh * 57.3})`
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
    chakra_t = timing["chakra_t"]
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
                round(scenes[2]["scene_start"] + 1.5, 2),
                round(scenes[3]["scene_start"] + 1.0, 2),
                round(scenes[3]["scene_end"] - 0.8, 2),
                round(chakra_t + 0.02, 2),
                round(chakra_t + 0.25, 2),
                round(scenes[4]["scene_start"] + 1.8, 2),
                round(scenes[4]["scene_end"] - 0.5, 2),
                round(scenes[5]["scene_start"] + 1.4, 2),
                round(scenes[5]["scene_end"] - 0.8, 2),
            ]
            tmp_frames = []
            for idx, qt in enumerate(qa_times):
                fidx = min(len(rms_arr) - 1, max(0, int(round(qt * fps))))
                sc, chunk, c_start = get_chunk_for_time(scenes, qt)
                page.evaluate(
                    "(s) => window.renderFrame(s)",
                    {
                        "t": qt, "chakra_t": chakra_t, "rms": rms_arr[fidx],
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
                {"t": chakra_t + 1.5, "chakra_t": chakra_t, "rms": 0.0, "sceneRole": "finale", "activeSpeaker": "narrator", "captionWords": [], "chunkStart": 0, "isCover": True},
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
                        "t": t, "chakra_t": chakra_t, "rms": rms,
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
