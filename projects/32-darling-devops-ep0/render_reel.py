"""
Playwright SVG -> FFmpeg 1080x1920 @ 60fps Renderer for Project 30:
"Darling in the DevOps" (Darling in the Franxx Chibi / Manga-Panel Comedy)
- 3 Chibi/Anime characters from characters.js: zero_two, hiro, strelizia
- Manga-panel framing, radial speedlines, anime sparkles, hard jump-cuts
- Hook (0:00-0:05): POV: "Vibe coding" a 1-line button fix in 2026
- B-roll: GitHub PR (+12,490 / -3), 19 failing CI checks + glowing green "Merge anyway", red strobe light + sparks (1:06-1:15)
- Speaker-styled captions above Y=1660:
  - zero_two: pink outline / bold white
  - hiro: cyan/blue outline / bold white
  - strelizia: yellow/black sticky-note glitch box
"""
import argparse
import json
import multiprocessing
import os
import shutil
import subprocess
from playwright.sync_api import sync_playwright

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TIMING_PATH = os.path.join(BASE_DIR, "assets", "audio", "timing.json")
SCRIPT_PATH = os.path.join(BASE_DIR, "script.json")
LORE_PATH = os.path.join(BASE_DIR, "lore.json")
MASTER_WAV_FALLBACK = os.path.join(BASE_DIR, "assets", "audio", "master_mix.wav")
STAGE_HTML = os.path.join(BASE_DIR, "stage.html")
RENDERS_DIR = os.path.join(BASE_DIR, "renders", "final")
FINAL_MP4 = os.path.join(RENDERS_DIR, "darling-devops-ep0-9x16.mp4")
QA_PNG = os.path.join(RENDERS_DIR, "qa_12frame.png")
COVER_PNG = os.path.join(RENDERS_DIR, "cover-9x16.png")
FFMPEG_LOG = os.path.join(RENDERS_DIR, "ffmpeg.log")

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body { width: 1080px; height: 1920px; overflow: hidden; background: #0B0F19; }
  svg { width: 1080px; height: 1920px; display: block; }
  .cap-text {
    font-family: 'Montserrat', 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 900;
    font-size: 56px;
    text-anchor: middle;
    paint-order: stroke fill;
    stroke-linejoin: round;
    letter-spacing: 0.5px;
  }
  .cap-zero-two {
    stroke: #DB2777;
    stroke-width: 15px;
  }
  .cap-hiro {
    stroke: #0284C7;
    stroke-width: 15px;
  }
  .cap-strelizia {
    font-family: 'Montserrat', 'Consolas', 'Segoe UI', Arial, sans-serif;
    font-weight: 900;
    font-size: 52px;
    text-anchor: middle;
    fill: #0F172A;
  }
  .hook-text {
    font-family: 'Montserrat', 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 900;
    font-size: 38px;
    text-anchor: middle;
    fill: #0F172A;
  }
  .ui-bold {
    font-family: 'Consolas', 'Segoe UI', Arial, sans-serif;
    font-weight: 800;
  }
  .ui-sans {
    font-family: 'Montserrat', 'Segoe UI', Arial, sans-serif;
    font-weight: 800;
  }
</style>
<script src="characters.js"></script>
<script src="outro_template.js"></script>
</head>
<body>
<svg id="stage" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <radialGradient id="cyanGlow" cx="50%" cy="45%" r="55%">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#0B0F19" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="warmLamp" cx="85%" cy="28%" r="48%">
      <stop offset="0%" stop-color="#F59E0B" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#0B0F19" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="rgbMagenta" cx="15%" cy="38%" r="52%">
      <stop offset="0%" stop-color="#EC4899" stop-opacity="0.30"/>
      <stop offset="100%" stop-color="#0B0F19" stop-opacity="0"/>
    </radialGradient>
    <filter id="cardShadow" x="-15%" y="-15%" width="130%" height="130%">
      <feDropShadow dx="0" dy="14" stdDeviation="14" flood-color="#000000" flood-opacity="0.65"/>
    </filter>
    <filter id="glowGreen" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="0" stdDeviation="18" flood-color="#22C55E" flood-opacity="0.95"/>
    </filter>
    <filter id="glowRed" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="0" stdDeviation="18" flood-color="#EF4444" flood-opacity="0.9"/>
    </filter>
  </defs>

  <!-- Dev Cave + Manga Background -->
  <g id="bgLayer">
    <rect width="1080" height="1920" fill="#0B0F19"/>
    <rect width="1080" height="1420" fill="url(#rgbMagenta)"/>
    <rect width="1080" height="1420" fill="url(#warmLamp)"/>
    <rect width="1080" height="1420" fill="url(#cyanGlow)"/>
    <!-- Back wall RGB strip -->
    <rect x="60" y="160" width="960" height="10" rx="5" fill="#EC4899" opacity="0.55"/>
    <rect x="60" y="160" width="960" height="4" rx="2" fill="#F9A8D4" opacity="0.85"/>
    <!-- Dual Monitor Silhouettes -->
    <rect x="130" y="420" width="380" height="230" rx="12" fill="#0F172A" stroke="#1E293B" stroke-width="6"/>
    <rect x="148" y="438" width="344" height="194" rx="6" fill="#020617"/>
    <rect x="570" y="420" width="380" height="230" rx="12" fill="#0F172A" stroke="#1E293B" stroke-width="6"/>
    <rect x="588" y="438" width="344" height="194" rx="6" fill="#020617"/>
    <line x1="170" y1="470" x2="340" y2="470" stroke="#38BDF8" stroke-width="6" opacity="0.5"/>
    <line x1="170" y1="495" x2="410" y2="495" stroke="#22C55E" stroke-width="6" opacity="0.45"/>
    <line x1="170" y1="520" x2="290" y2="520" stroke="#EC4899" stroke-width="6" opacity="0.5"/>
    <line x1="610" y1="470" x2="860" y2="470" stroke="#38BDF8" stroke-width="6" opacity="0.5"/>
    <line x1="610" y1="495" x2="770" y2="495" stroke="#F59E0B" stroke-width="6" opacity="0.45"/>
    <line x1="610" y1="520" x2="820" y2="520" stroke="#EF4444" stroke-width="6" opacity="0.45"/>
    <!-- Warm desk lamp -->
    <path d="M980,260 L910,330 L1020,330 Z" fill="#F59E0B" opacity="0.22"/>
    <circle cx="965" cy="285" r="22" fill="#FBBF24" opacity="0.85"/>
  </g>

  <g id="mangaFxLayer"></g>

  <g id="camWorld">
    <g id="ambientLayer"></g>
    <g id="deskLayer">
      <!-- Dev-cave desk surface & keyboard prop visible on wide desk shots -->
      <rect x="-120" y="1210" width="1320" height="240" rx="14" fill="#111827" stroke="#1E293B" stroke-width="5"/>
      <rect x="-120" y="1210" width="1320" height="10" fill="#38BDF8" opacity="0.28"/>
      <!-- Mechanical keyboard + RGB underglow -->
      <rect x="330" y="1244" width="420" height="72" rx="10" fill="#0F172A" stroke="#EC4899" stroke-width="3" opacity="0.9"/>
      <rect x="348" y="1256" width="384" height="48" rx="6" fill="#1E293B"/>
      <line x1="364" y1="1272" x2="716" y2="1272" stroke="#38BDF8" stroke-width="4" stroke-dasharray="18 10" opacity="0.6"/>
      <line x1="364" y1="1290" x2="716" y2="1290" stroke="#F472B6" stroke-width="4" stroke-dasharray="22 10" opacity="0.55"/>
    </g>
    <g id="charLayer"></g>
    <g id="brollLayer"></g>
  </g>

  <!-- Red strobe overlay & sparks (1:06 - 1:15) -->
  <rect id="sirenOverlay" width="1080" height="1920" fill="#DC2626" opacity="0" pointer-events="none"/>
  <g id="sparksLayer" pointer-events="none"></g>
  <rect id="hitFlash" width="1080" height="1920" fill="#FFFFFF" opacity="0" pointer-events="none"/>

  <!-- Manga Panel Frame around upper stage -->
  <rect x="24" y="24" width="1032" height="1352" rx="18" fill="none" stroke="#F8FAFC" stroke-width="8" opacity="0.88"/>
  <rect x="32" y="32" width="1016" height="1336" rx="14" fill="none" stroke="#0F172A" stroke-width="4" opacity="0.95"/>

  <!-- Bottom Desk & Safe Caption Stage -->
  <rect x="0" y="1380" width="1080" height="24" fill="#1E293B"/>
  <rect x="0" y="1404" width="1080" height="516" fill="#070A12"/>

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

function drawSceneBG(bgLayer, deskLayer, bgTheme, t) {
  bgLayer.innerHTML = "";
  deskLayer.innerHTML = "";
  if (bgTheme === "sunny_classroom") {
    el("rect", {width: 1080, height: 1920, fill: "#FFF7ED"}, bgLayer);
    el("rect", {x: 80, y: 180, width: 920, height: 620, rx: 16, fill: "#7DD3FC", stroke: "#B45309", "stroke-width": 12}, bgLayer);
    el("ellipse", {cx: 280, cy: 320, rx: 120, ry: 42, fill: "#FFFFFF", opacity: 0.85}, bgLayer);
    el("ellipse", {cx: 780, cy: 280, rx: 140, ry: 48, fill: "#FFFFFF", opacity: 0.8}, bgLayer);
    el("line", {x1: 540, y1: 180, x2: 540, y2: 800, stroke: "#B45309", "stroke-width": 10}, bgLayer);
    el("line", {x1: 80, y1: 490, x2: 1000, y2: 490, stroke: "#B45309", "stroke-width": 10}, bgLayer);
    // Drifting sakura petals
    for (let i = 0; i < 9; i++) {
      const px = (120 + i * 110 + t * 45) % 1040;
      const py = (200 + i * 75 + t * 65) % 1150;
      el("ellipse", {cx: px, cy: py, rx: 10, ry: 6, fill: "#F9A8D4", transform: `rotate(${(t * 60 + i * 35) % 360} ${px} ${py})`, opacity: 0.85}, bgLayer);
    }
    el("rect", {x: -120, y: 1210, width: 1320, height: 240, rx: 14, fill: "#D97706", stroke: "#92400E", "stroke-width": 6}, deskLayer);
    el("rect", {x: -120, y: 1210, width: 1320, height: 18, fill: "#FDE68A", opacity: 0.5}, deskLayer);
  } else if (bgTheme === "golden_cafe") {
    el("rect", {width: 1080, height: 1920, fill: "#451A03"}, bgLayer);
    el("rect", {x: 110, y: 190, width: 860, height: 560, rx: 18, fill: "#F59E0B", opacity: 0.35, stroke: "#FDE68A", "stroke-width": 6}, bgLayer);
    el("circle", {cx: 260, cy: 240, r: 28, fill: "#FDE047", opacity: 0.9}, bgLayer);
    el("circle", {cx: 540, cy: 200, r: 28, fill: "#FDE047", opacity: 0.9}, bgLayer);
    el("circle", {cx: 820, cy: 240, r: 28, fill: "#FDE047", opacity: 0.9}, bgLayer);
    el("rect", {x: -120, y: 1210, width: 1320, height: 240, rx: 14, fill: "#78350F", stroke: "#F59E0B", "stroke-width": 5}, deskLayer);
  } else if (bgTheme === "typing_pov") {
    // Over-the-shoulder desk & keyboard perspective background
    el("rect", {width: 1080, height: 1920, fill: "#1E1B4B"}, bgLayer);
    el("polygon", {points: "0,820 1080,820 1200,1450 -120,1450", fill: "#78350F", stroke: "#F59E0B", "stroke-width": 5}, deskLayer);
  } else {
    // franxx_cockpit: white & crimson mecha HUD
    el("rect", {width: 1080, height: 1920, fill: "#F8FAFC"}, bgLayer);
    el("polygon", {points: "0,0 260,0 140,1400 0,1400", fill: "#E11D48", opacity: 0.9}, bgLayer);
    el("polygon", {points: "1080,0 820,0 940,1400 1080,1400", fill: "#E11D48", opacity: 0.9}, bgLayer);
    el("circle", {cx: 540, cy: 700, r: 360, fill: "none", stroke: "#22D3EE", "stroke-width": 6, "stroke-dasharray": "28 16", opacity: 0.65}, bgLayer);
    el("rect", {x: -120, y: 1210, width: 1320, height: 240, rx: 14, fill: "#E2E8F0", stroke: "#E11D48", "stroke-width": 6}, deskLayer);
  }
}

function drawTypingAction(parent, codeStr, prog, t, isHovering) {
  const hoverY = isHovering ? (-38 + Math.sin(t * 42) * 14) : 0;
  const hoverRot = isHovering ? (Math.sin(t * 31) * 3.5) : 0;
  const g = el("g", {transform: `translate(540, ${760 + hoverY}) rotate(${hoverRot})`, filter: "url(#cardShadow)"}, parent);

  // Air-blast lines beneath hovering laptop
  if (isHovering) {
    for (let i = -3; i <= 3; i++) {
      const bx = i * 105;
      const by = 275 + ((t * 420 + Math.abs(i) * 35) % 90);
      el("line", {x1: bx, y1: by, x2: bx, y2: by + 48, stroke: "#38BDF8", "stroke-width": 5, "stroke-linecap": "round", opacity: 0.8}, g);
    }
  }

  // Laptop screen + keyboard base
  el("rect", {x: -410, y: -260, width: 820, height: 420, rx: 18, fill: "#0F172A", stroke: "#EC4899", "stroke-width": 6}, g);
  el("rect", {x: -384, y: -234, width: 768, height: 368, rx: 10, fill: "#020617"}, g);
  // Terminal dots
  el("circle", {cx: -350, cy: -206, r: 9, fill: "#EF4444"}, g);
  el("circle", {cx: -322, cy: -206, r: 9, fill: "#FACC15"}, g);
  el("circle", {cx: -294, cy: -206, r: 9, fill: "#22C55E"}, g);

  // Live character-by-character typing text
  const nChars = Math.max(1, Math.floor(codeStr.length * Math.min(1.0, prog)));
  const visible = codeStr.slice(0, nChars) + ((Math.floor(t * 4) % 2 === 0) ? "|" : "");
  const lines = visible.split("\n");
  lines.forEach((ln, idx) => {
    const txt = el("text", {x: -345, y: -115 + idx * 62, class: "ui-bold", "font-size": "38", fill: idx === 0 ? "#38BDF8" : "#F472B6"}, g);
    txt.textContent = ln;
  });

  // Keyboard deck & animated typing hands (when not hovering)
  el("polygon", {points: "-410,160 410,160 470,290 -470,290", fill: "#334155", stroke: "#64748B", "stroke-width": 4}, g);
  el("rect", {x: -340, y: 180, width: 680, height: 82, rx: 8, fill: "#1E293B"}, g);
  if (!isHovering && prog < 1.0) {
    const lBob = Math.sin(t * 28) * 14;
    const rBob = Math.cos(t * 28) * 14;
    // Left & right anime hands tapping keys
    el("ellipse", {cx: -140, cy: 235 + lBob, rx: 52, ry: 34, fill: "#FDE8D7", stroke: "#1E293B", "stroke-width": 4}, g);
    el("ellipse", {cx: 140, cy: 235 + rBob, rx: 52, ry: 34, fill: "#FDE8D7", stroke: "#1E293B", "stroke-width": 4}, g);
  }
}

function drawMangaSpeedlines(parent, t, color, intensity) {
  const cx = 540, cy = 760;
  const count = 28;
  for (let i = 0; i < count; i++) {
    const ang = (i / count) * Math.PI * 2 + Math.sin(t * 14 + i) * 0.03;
    const rIn = 340 + ((i * 53 + Math.floor(t * 24) * 37) % 140);
    const rOut = 920;
    const x1 = cx + Math.cos(ang) * rIn;
    const y1 = cy + Math.sin(ang) * rIn;
    const x2 = cx + Math.cos(ang) * rOut;
    const y2 = cy + Math.sin(ang) * rOut;
    el("line", {
      x1: x1.toFixed(1), y1: y1.toFixed(1),
      x2: x2.toFixed(1), y2: y2.toFixed(1),
      stroke: color,
      "stroke-width": (2 + (i % 4) * 1.5).toFixed(1),
      opacity: (intensity * (0.35 + (i % 3) * 0.18)).toFixed(2)
    }, parent);
  }
}

function drawAnimeSparkles(parent, t, color) {
  const spots = [[155, 310], [890, 290], [180, 690], [900, 640], [280, 460], [810, 470]];
  spots.forEach(([sx, sy], i) => {
    const pulse = 0.45 + 0.55 * Math.abs(Math.sin(t * 5.5 + i * 1.3));
    const sz = 14 + pulse * 14;
    const g = el("g", {transform: `translate(${sx}, ${sy}) scale(${(0.7 + pulse * 0.45).toFixed(2)})`, opacity: (0.45 + pulse * 0.5).toFixed(2)}, parent);
    el("path", {
      d: `M0,${-sz} Q4,-4 ${sz},0 Q4,4 0,${sz} Q-4,4 ${-sz},0 Q-4,-4 0,${-sz} Z`,
      fill: color
    }, g);
  });
}

function drawRedSparks(parent, t) {
  for (let i = 0; i < 18; i++) {
    const px = (i * 173 + t * (260 + (i % 4) * 80)) % 1080;
    const py = (i * 211 + t * (340 + (i % 3) * 90)) % 1360;
    const len = 26 + (i % 4) * 14;
    const ang = -0.5 + (i % 5) * 0.25;
    el("line", {
      x1: px.toFixed(1), y1: py.toFixed(1),
      x2: (px + Math.cos(ang) * len).toFixed(1),
      y2: (py + Math.sin(ang) * len).toFixed(1),
      stroke: i % 2 === 0 ? "#FDE047" : "#FB7185",
      "stroke-width": 4.5,
      "stroke-linecap": "round",
      opacity: 0.9
    }, parent);
  }
}

function drawAmbientParticles(parent, t) {
  const seeds = [[160, 560, 0.7], [340, 420, 1.0], [540, 660, 0.8], [760, 510, 1.2], [900, 640, 0.9]];
  seeds.forEach(([bx, by, spd], i) => {
    const px = bx + Math.sin(t * spd + i) * 16;
    const py = by - ((t * 14 * spd + i * 35) % 160);
    el("circle", {cx: px, cy: py, r: 3.5 + (i % 2), fill: i % 2 === 0 ? "#EC4899" : "#38BDF8", opacity: 0.30}, parent);
  });
}

function drawHookBanner(parent, text) {
  const g = el("g", {filter: "url(#cardShadow)"}, parent);
  el("rect", {x: 80, y: 120, width: 920, height: 124, rx: 22, fill: "#FFFFFF", stroke: "#EC4899", "stroke-width": 5}, g);
  el("rect", {x: 92, y: 132, width: 896, height: 100, rx: 16, fill: "#FDE047"}, g);
  const words = text.split(" ");
  const mid = Math.ceil(words.length / 2);
  const l1 = words.slice(0, mid).join(" ");
  const l2 = words.slice(mid).join(" ");
  const t1 = el("text", {x: 540, y: 176, class: "hook-text"}, g);
  t1.textContent = l1;
  const t2 = el("text", {x: 540, y: 218, class: "hook-text"}, g);
  t2.textContent = l2;
}

function drawGithubPRCard(parent, prog) {
  const s = Math.max(0.01, easeOutBack(Math.min(1.0, prog * 3.2)));
  const g = el("g", {transform: `translate(540, 390) scale(${s})`, filter: "url(#cardShadow)"}, parent);
  el("rect", {x: -430, y: -150, width: 860, height: 300, rx: 20, fill: "#0D1117", stroke: "#30363D", "stroke-width": 4}, g);
  el("rect", {x: -430, y: -150, width: 860, height: 64, rx: 20, fill: "#161B22"}, g);
  el("rect", {x: -395, y: -132, width: 140, height: 34, rx: 17, fill: "#238636"}, g);
  const openTxt = el("text", {x: -325, y: -109, class: "ui-sans", "font-size": "20", "text-anchor": "middle", fill: "#FFFFFF"}, g);
  openTxt.textContent = "PYTHON 101";
  const titleTxt = el("text", {x: -230, y: -108, class: "ui-sans", "font-size": "26", fill: "#F0F6FC"}, g);
  titleTxt.textContent = "print(\"Hello World\")";
  const fTxt = el("text", {x: 0, y: -18, class: "ui-bold", "font-size": "38", "text-anchor": "middle", fill: "#E6EDF3"}, g);
  fTxt.textContent = "Terminal != WhatsApp";
  const addTxt = el("text", {x: -165, y: 55, class: "ui-bold", "font-size": "34", "text-anchor": "middle", fill: "#38BDF8"}, g);
  addTxt.textContent = "Replies: 0";
  const delTxt = el("text", {x: 220, y: 55, class: "ui-bold", "font-size": "34", "text-anchor": "middle", fill: "#F85149"}, g);
  delTxt.textContent = "STATUS: LOCAL ONLY";
  for (let i = 0; i < 9; i++) {
    el("rect", {x: -320 + i * 72, y: 92, width: 58, height: 22, rx: 4, fill: i < 8 ? "#238636" : "#DA3633"}, g);
  }
}

function drawCIFailingCard(parent, t, prog) {
  const s = Math.max(0.01, easeOutBack(Math.min(1.0, prog * 3.0)));
  const g = el("g", {transform: `translate(540, 395) scale(${s})`, filter: "url(#cardShadow)"}, parent);
  el("rect", {x: -430, y: -175, width: 860, height: 350, rx: 20, fill: "#0D1117", stroke: "#F85149", "stroke-width": 4}, g);
  el("circle", {cx: -365, cy: -112, r: 24, fill: "#F85149"}, g);
  const xMark = el("text", {x: -365, y: -102, class: "ui-sans", "font-size": "30", "text-anchor": "middle", fill: "#FFFFFF"}, g);
  xMark.textContent = "✕";
  const hTxt = el("text", {x: -320, y: -101, class: "ui-sans", "font-size": "34", fill: "#FACC15"}, g);
  hTxt.textContent = "while True: print('Darling')";
  const sub1 = el("text", {x: -385, y: -38, class: "ui-bold", "font-size": "25", fill: "#CBD5E1"}, g);
  sub1.textContent = "🌀 Laptop Fan: 9,800 RPM (FLOATING!)";
  const sub2 = el("text", {x: -385, y: 6, class: "ui-bold", "font-size": "25", fill: "#CBD5E1"}, g);
  sub2.textContent = "🔥 Infinite Love Loop Detected";
  const pulse = 0.78 + 0.22 * Math.sin(t * 14);
  el("rect", {x: -220, y: 55, width: 440, height: 82, rx: 14, fill: "#EF4444", opacity: pulse, filter: "url(#glowRed)", stroke: "#FCA5A5", "stroke-width": 3}, g);
  const btnTxt = el("text", {x: 0, y: 108, class: "ui-sans", "font-size": "32", "text-anchor": "middle", fill: "#FFFFFF"}, g);
  btnTxt.textContent = "⚠ CTRL+C NOT FOUND";
}

function drawFinaleSirenCard(parent, t, isHotfix) {
  const g = el("g", {transform: "translate(540, 345)", filter: "url(#cardShadow)"}, parent);
  const flash = Math.sin(t * 22) > 0;
  el("circle", {cx: 0, cy: -145, r: 34, fill: flash ? "#EF4444" : "#7F1D1D", filter: "url(#glowRed)"}, g);
  el("rect", {x: -410, y: -85, width: 820, height: 185, rx: 18, fill: "#111827", stroke: flash ? "#EF4444" : "#F59E0B", "stroke-width": 5}, g);
  const topTxt = el("text", {x: 0, y: -20, class: "ui-sans", "font-size": "34", "text-anchor": "middle", fill: "#FACC15"}, g);
  topTxt.textContent = "🌡️ STRELIZIA THERMAL HUD";
  const botTxt = el("text", {x: 0, y: 48, class: "ui-bold", "font-size": "34", "text-anchor": "middle", fill: flash ? "#FCA5A5" : "#FFFFFF"}, g);
  botTxt.textContent = "CPU: 104°C  |  LOVE: MAXIMUM";
}

function drawLoopFixCard(parent, prog) {
  const s = Math.max(0.01, easeOutBack(Math.min(1.0, prog * 3.0)));
  const g = el("g", {transform: `translate(540, 390) scale(${s})`, filter: "url(#cardShadow)"}, parent);
  el("rect", {x: -440, y: -185, width: 880, height: 370, rx: 22, fill: "#0D1117", stroke: "#38BDF8", "stroke-width": 4}, g);
  el("rect", {x: -440, y: -185, width: 880, height: 62, rx: 22, fill: "#161B22"}, g);
  const hdr = el("text", {x: 0, y: -144, class: "ui-sans", "font-size": "28", "text-anchor": "middle", fill: "#FACC15"}, g);
  hdr.textContent = "💡 WHAT WENT WRONG (INFINITE LOOP)";

  // Wrong box
  el("rect", {x: -405, y: -100, width: 810, height: 92, rx: 14, fill: "#2A1215", stroke: "#F85149", "stroke-width": 3}, g);
  const w1 = el("text", {x: -380, y: -62, class: "ui-bold", "font-size": "26", fill: "#FCA5A5"}, g);
  w1.textContent = "✕  while True: print('Darling')";
  const w2 = el("text", {x: -380, y: -26, class: "ui-sans", "font-size": "21", fill: "#F87171"}, g);
  w2.textContent = "NO STOP CONDITION → RUNS FOREVER (104°C)";

  // Right box
  el("rect", {x: -405, y: 12, width: 810, height: 92, rx: 14, fill: "#0F291E", stroke: "#22C55E", "stroke-width": 3}, g);
  const r1 = el("text", {x: -380, y: 50, class: "ui-bold", "font-size": "26", fill: "#86EFAC"}, g);
  r1.textContent = "✓  for i in range(5): print('Darling')";
  const r2 = el("text", {x: -380, y: 86, class: "ui-sans", "font-size": "21", fill: "#4ADE80"}, g);
  r2.textContent = "BOUNDED LOOP (OR ADD break) → STOPS SAFELY";

  // Bottom tip pill
  el("rect", {x: -250, y: 120, width: 500, height: 44, rx: 22, fill: "#1E293B", stroke: "#38BDF8", "stroke-width": 2.5}, g);
  const tip = el("text", {x: 0, y: 149, class: "ui-sans", "font-size": "22", "text-anchor": "middle", fill: "#38BDF8"}, g);
  tip.textContent = "RULE: EVERY LOOP NEEDS A LIMIT";
}

function drawCaptions(parent, words, activeWordIdx, speaker, t) {
  if (!words || words.length === 0) return;
  const lines = [];
  let cur = [];
  words.forEach((w, idx) => {
    cur.push({text: w, isActive: idx === activeWordIdx});
    const joined = cur.map(x => x.text).join(" ");
    if (joined.length >= 16 && idx < words.length - 1) {
      lines.push(cur);
      cur = [];
    }
  });
  if (cur.length > 0) lines.push(cur);

  // Safe zone: above Y=1660 (centered around Y=1495..1605)
  const startY = lines.length === 1 ? 1545 : 1500;

  if (speaker === "strelizia") {
    // Yellow/black sticky-note glitch box
    const boxH = lines.length === 1 ? 104 : 176;
    const boxY = startY - 62;
    const gx = Math.sin(t * 47) > 0.78 ? (Math.sin(t * 91) * 7) : 0;
    const g = el("g", {transform: `translate(${gx.toFixed(1)}, 0) rotate(-1.2 540 ${boxY + boxH / 2})`}, parent);
    // Glitch shadow offsets
    if (Math.abs(gx) > 0.5) {
      el("rect", {x: 118, y: boxY - 4, width: 844, height: boxH, rx: 10, fill: "#22D3EE", opacity: 0.55}, g);
      el("rect", {x: 110, y: boxY + 4, width: 844, height: boxH, rx: 10, fill: "#EC4899", opacity: 0.55}, g);
    }
    el("rect", {x: 114, y: boxY, width: 852, height: boxH, rx: 10, fill: "#FDE047", stroke: "#0F172A", "stroke-width": 7}, g);
    // Tape accent at top center
    el("rect", {x: 470, y: boxY - 14, width: 140, height: 24, rx: 3, fill: "#E2E8F0", opacity: 0.9, stroke: "#0F172A", "stroke-width": 2.5}, g);
    lines.forEach((lineArr, li) => {
      const tEl = el("text", {x: 540, y: startY + li * 70, class: "cap-strelizia"}, g);
      lineArr.forEach((wObj, wi) => {
        const sp = el("tspan", {
          fill: wObj.isActive ? "#DC2626" : "#0F172A"
        }, tEl);
        sp.textContent = (wi > 0 ? " " : "") + wObj.text;
      });
    });
    return;
  }

  const cls = speaker === "hiro" ? "cap-text cap-hiro" : "cap-text cap-zero-two";
  const activeColor = speaker === "hiro" ? "#38BDF8" : "#FDE047";
  lines.forEach((lineArr, li) => {
    const tEl = el("text", {x: 540, y: startY + li * 74, class: cls}, parent);
    lineArr.forEach((wObj, wi) => {
      const sp = el("tspan", {
        fill: wObj.isActive ? activeColor : "#FFFFFF"
      }, tEl);
      sp.textContent = (wi > 0 ? " " : "") + wObj.text;
    });
  });
}

let _charMount = null;
let _assetsReadyPromise = null;

window.ensureAssetsReady = function() {
  if (_assetsReadyPromise) return _assetsReadyPromise;
  const charLayer = document.getElementById("charLayer");
  if (!_charMount && window.CHAR_REGISTRY && window.CHAR_REGISTRY._mountPersistent) {
    _charMount = window.CHAR_REGISTRY._mountPersistent(charLayer, el);
  }
  const paths = window.CHAR_SPRITE_PATHS || [];
  _assetsReadyPromise = Promise.all(paths.map((src) => new Promise((resolve) => {
    const img = new Image();
    img.onload = () => {
      if (img.decode) img.decode().then(resolve, resolve);
      else resolve();
    };
    img.onerror = resolve;
    img.src = src;
  }))).then(() => (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()));
  return _assetsReadyPromise;
};

window.renderFrame = async function(s) {
  await window.ensureAssetsReady();
  const t = s.t || 0;
  const bgLayer = document.getElementById("bgLayer");
  const deskLayer = document.getElementById("deskLayer");
  const mangaFxLayer = document.getElementById("mangaFxLayer");
  const ambientLayer = document.getElementById("ambientLayer");
  const charLayer = document.getElementById("charLayer");
  const brollLayer = document.getElementById("brollLayer");
  const hudLayer = document.getElementById("hudLayer");
  const captionLayer = document.getElementById("captionLayer");
  const sparksLayer = document.getElementById("sparksLayer");
  const camWorld = document.getElementById("camWorld");
  const sirenOverlay = document.getElementById("sirenOverlay");
  const hitFlash = document.getElementById("hitFlash");

  mangaFxLayer.innerHTML = "";
  ambientLayer.innerHTML = "";
  brollLayer.innerHTML = "";
  hudLayer.innerHTML = "";
  captionLayer.innerHTML = "";
  sparksLayer.innerHTML = "";

  drawSceneBG(bgLayer, deskLayer, s.bgTheme || "sunny_classroom", t);
  drawAmbientParticles(ambientLayer, t);

  const spk = s.activeSpeaker || "zero_two";
  if (s.speedlines) {
    const slColor = spk === "zero_two" ? "#F472B6" : (spk === "strelizia" ? "#22D3EE" : "#38BDF8");
    drawMangaSpeedlines(mangaFxLayer, t, slColor, 0.55);
  }
  if (s.sparkles) {
    drawAnimeSparkles(mangaFxLayer, t, spk === "zero_two" ? "#F9A8D4" : "#FDE047");
  }

  // Subtle handheld drift (tight & crisp for manga comedy)
  const driftX = Math.sin(t * 2.1) * 5;
  const driftY = Math.cos(t * 1.7) * 4;
  const driftRot = Math.sin(t * 1.4) * 0.35;

  let camZoom = s.camZoom || 1.08;
  let camFocusX = s.camFocusX || 540;
  let camFocusY = s.camFocusY || 920;
  let camTilt = s.camTilt || 0;

  // Red strobe light + sparks (disabled during calm outro)
  let shakeX = 0, shakeY = 0;
  if (s.brollCard === "hotfix_siren") {
    const strobe = Math.max(0, Math.sin(t * 18)) * 0.28;
    sirenOverlay.setAttribute("opacity", strobe.toFixed(3));
    drawRedSparks(sparksLayer, t);
    shakeX = Math.sin(t * 42) * 8;
    shakeY = Math.cos(t * 36) * 6;
  } else {
    sirenOverlay.setAttribute("opacity", "0");
  }

  // Screen-flash white hit on hard comedic reveals
  let flashOp = 0;
  [8.0, 29.0, 42.0, 55.0, 69.0].forEach(ft => {
    const dt = t - ft;
    if (dt >= 0 && dt < 0.14) flashOp = Math.max(flashOp, 0.48 * (1 - dt / 0.14));
  });
  hitFlash.setAttribute("opacity", flashOp.toFixed(3));

  const tx = 540 - camFocusX * camZoom + driftX + shakeX;
  const ty = 920 - camFocusY * camZoom + driftY + shakeY;
  const totalRot = driftRot + camTilt;
  camWorld.setAttribute("transform", `translate(${tx.toFixed(2)}, ${ty.toFixed(2)}) scale(${camZoom.toFixed(3)}) rotate(${totalRot.toFixed(2)} ${camFocusX} ${camFocusY})`);

  // Lip sync mouth state from RMS
  const rms = s.rms || 0;
  let mouthState = 0;
  if (rms > 0.13) mouthState = 2;
  else if (rms > 0.04) mouthState = 1;

  // Natural 100ms blink every ~3.2s
  const blinkCycle = t % 3.2;
  const blink = (blinkCycle > 3.08) ? 0.12 : 1.0;

  // Render active speaker character (persistent pre-decoded layers for zero_two/hiro)
  const headTilt = Math.sin(t * 5.2) * (mouthState > 0 ? 3.5 : 0.8);
  const charX = spk === "zero_two" ? 510 : (spk === "hiro" ? 570 : 540);
  const charY = 1040;
  const charScale = 2.05;
  const charOpts = {
    x: charX,
    y: charY,
    scale: charScale,
    mouthState: mouthState,
    blink: blink,
    headTilt: headTilt,
    eyeTwitch: Boolean(s.eyeTwitch),
    microTremor: Boolean(s.microTremor),
    slump: Boolean(s.slump),
    glitchMode: Boolean(s.glitchMode),
    sunglassesPushedDown: Boolean(s.sunglassesPushedDown),
    blankStare: Boolean(s.blankStare),
    t: t
  };

  if (_charMount) {
    if (spk === "zero_two") {
      _charMount.hiroRig.root.setAttribute("display", "none");
      _charMount.streliziaSlot.setAttribute("display", "none");
      _charMount.zeroTwoRig.root.setAttribute("display", "inline");
      _charMount.applyZeroTwo(_charMount.zeroTwoRig, charOpts);
    } else if (spk === "hiro") {
      _charMount.zeroTwoRig.root.setAttribute("display", "none");
      _charMount.streliziaSlot.setAttribute("display", "none");
      _charMount.hiroRig.root.setAttribute("display", "inline");
      _charMount.applyHiro(_charMount.hiroRig, charOpts);
    } else {
      _charMount.zeroTwoRig.root.setAttribute("display", "none");
      _charMount.hiroRig.root.setAttribute("display", "none");
      _charMount.streliziaSlot.setAttribute("display", "inline");
      _charMount.streliziaSlot.innerHTML = "";
      _charMount.streliziaSlot.appendChild(window.CHAR_REGISTRY.strelizia(el, charOpts));
    }
  } else {
    charLayer.innerHTML = "";
    const charFn = window.CHAR_REGISTRY[spk] || window.CHAR_REGISTRY.zero_two;
    charLayer.appendChild(charFn(el, charOpts));
  }

  // B-roll cards & live typing POV
  if (s.typingCode) {
    charLayer.setAttribute("opacity", s.isHovering ? "0.28" : "0.18");
    drawTypingAction(brollLayer, s.typingCode, s.typingProg || 1.0, t, Boolean(s.isHovering));
  } else {
    charLayer.setAttribute("opacity", "1.0");
  }
  if (s.brollCard === "github_pr") {
    drawGithubPRCard(brollLayer, s.brollProg || 1.0);
  } else if (s.brollCard === "ci_failing") {
    drawCIFailingCard(brollLayer, t, s.brollProg || 1.0);
  } else if (s.brollCard === "friday_lgtm") {
    drawFinaleSirenCard(brollLayer, t, false);
  } else if (s.brollCard === "hotfix_siren") {
    drawFinaleSirenCard(brollLayer, t, true);
  } else if (s.brollCard === "loop_fix") {
    drawLoopFixCard(brollLayer, s.brollProg || 1.0);
  } else if (s.brollCard === "outro_follow") {
    window.drawZero2AgentOutro(el, brollLayer, t, "NEXT: EP. 1 — AI AGENTS!", 69.5);
  }

  // On-screen hook (0:00 - 0:05)
  if (t <= 5.0 && s.hookText) {
    drawHookBanner(hudLayer, s.hookText);
  }

  // Speaker-styled captions above Y=1660
  drawCaptions(captionLayer, s.captionWords || [], s.activeWordIdx ?? -1, spk, t);

  await new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve)));
};
</script>
</body>
</html>
"""


def load_data():
    with open(TIMING_PATH, "r", encoding="utf-8") as f:
        timing = json.load(f)
    with open(SCRIPT_PATH, "r", encoding="utf-8") as f:
        script = json.load(f)
    return timing, script


def get_scene_and_caption(timing, script, t):
    """Find active scene, caption chunk words, and active word index at time t."""
    scenes = timing.get("scenes") or script.get("scenes", [])
    active_sc = scenes[-1] if scenes else {}
    for sc in scenes:
        st = sc.get("scene_start", sc.get("start_sec", 0.0))
        en = sc.get("scene_end", sc.get("end_sec", 999.0))
        if st <= t < en:
            active_sc = sc
            break

    caption_words = []
    active_word_idx = -1
    phrases = active_sc.get("phrases", [])
    for ph in phrases:
        pst = ph.get("vo_start", ph.get("start_sec", 0.0))
        pdur = ph.get("vo_dur")
        pen = (pst + pdur) if pdur is not None else ph.get("end_sec", pst + 1.0)
        if pst <= t <= pen + 0.25:
            chunks = ph.get("caption_chunks", [])
            w_objs = ph.get("words", [])
            if chunks:
                w_cursor = 0
                chunk_spans = []
                for ch in chunks:
                    ch_words = ch.split()
                    n_w = len(ch_words)
                    if w_objs and w_cursor < len(w_objs) and isinstance(w_objs[w_cursor], dict):
                        c_st = w_objs[w_cursor]["start"]
                        c_en = w_objs[min(len(w_objs) - 1, w_cursor + n_w - 1)]["end"]
                    else:
                        dur = max(0.2, pen - pst)
                        c_st = pst + (len(chunk_spans) / len(chunks)) * dur
                        c_en = pst + ((len(chunk_spans) + 1) / len(chunks)) * dur
                    chunk_spans.append((ch_words, c_st, c_en, w_cursor))
                    w_cursor += n_w

                chosen = chunk_spans[-1]
                for cs in chunk_spans:
                    if t <= cs[2] + 0.08:
                        chosen = cs
                        break
                caption_words = chosen[0]
                base_idx = chosen[3]
                if w_objs and isinstance(w_objs[0], dict):
                    for wi in range(len(caption_words)):
                        gi = base_idx + wi
                        if gi < len(w_objs) and w_objs[gi]["start"] <= t <= w_objs[gi]["end"] + 0.05:
                            active_word_idx = wi
                            break
                if active_word_idx == -1 and caption_words:
                    c_dur = max(0.1, chosen[2] - chosen[1])
                    w_prog = max(0.0, min(0.999, (t - chosen[1]) / c_dur))
                    active_word_idx = int(w_prog * len(caption_words))
            elif w_objs:
                caption_words = [w["word"] if isinstance(w, dict) else w for w in w_objs[:4]]
                active_word_idx = 0
            break

    return active_sc, caption_words, active_word_idx


def compute_camera_and_broll(active_sc, t):
    """66-second Episode 0 comedy choreography with live typing POV, hovering laptop & multi-angle cuts."""
    speaker = active_sc.get("speaker", "zero_two")
    bg_theme = "golden_cafe" if (21.0 <= t < 43.0) else ("typing_pov" if (43.0 <= t < 48.0) else ("golden_cafe" if (48.0 <= t < 55.0) else ("franxx_cockpit" if (55.0 <= t < 61.0) else "sunny_classroom")))
    sc_start = active_sc.get("scene_start", active_sc.get("start_sec", 0.0))
    sc_elapsed = max(0.0, t - sc_start)

    # Frequent camera angle changes every 1.8s
    cut_idx = int(sc_elapsed / 1.8)
    shot_cycle = [
        (0.90, 945, 0.0),    # Wide scene establishing
        (1.38, 795, 0.0),    # Tight face reaction
        (1.22, 835, -5.5),   # Dutch angle left
        (1.10, 875, 4.5),    # Medium angle right
    ]
    cam_zoom, cam_focus_y, cam_tilt = shot_cycle[cut_idx % len(shot_cycle)]
    cam_focus_x = 510 if speaker == "zero_two" else (570 if speaker == "hiro" else 540)

    eye_twitch = False
    micro_tremor = False
    slump = (speaker == "hiro" and t >= 61.0)
    glitch_mode = (speaker == "strelizia")
    sunglasses_pushed_down = t < 6.0
    blank_stare = False
    speedlines = (43.0 <= t < 61.0)
    sparkles = (speaker == "zero_two" and t < 21.0) or (speaker == "strelizia")
    broll_card = ""
    broll_prog = 1.0
    typing_code = ""
    typing_prog = 1.0
    is_hovering = False

    if t < 2.2:
        bg_theme = "typing_pov"
        typing_code = ">>> print('Hello World')\nHello World"
        typing_prog = t / 1.6
        cam_zoom, cam_focus_x, cam_focus_y, cam_tilt = 1.02, 540, 860, -2.0
    elif t < 10.0:
        cam_zoom, cam_focus_y, cam_tilt = (0.90, 950, 0.0) if t < 5.5 else (1.36, 795, 4.0)
    elif 10.0 <= t < 21.0:
        broll_card = "github_pr" if (12.5 <= t < 18.0) else ""
        broll_prog = (t - 12.5) / 0.8
        if t < 12.5:
            cam_zoom, cam_focus_y, cam_tilt = 1.38, 800, -3.5
        elif t < 18.0:
            cam_zoom, cam_focus_y, cam_tilt = 0.96, 900, 0.0
        else:
            cam_zoom, cam_focus_y, cam_tilt = 1.44, 790, 4.5
    elif 21.0 <= t < 32.0:
        cam_zoom, cam_focus_y, cam_tilt = shot_cycle[int((t - 21.0) / 2.2) % len(shot_cycle)]
    elif 32.0 <= t < 43.0:
        cam_zoom, cam_focus_y, cam_tilt = shot_cycle[(int((t - 32.0) / 2.2) + 1) % len(shot_cycle)]
    elif 43.0 <= t < 48.0:
        bg_theme = "typing_pov"
        typing_code = "while True:\n    print('Darling ♥')"
        typing_prog = (t - 43.0) / 2.2
        is_hovering = t >= 46.0
        micro_tremor = is_hovering
        cam_zoom, cam_focus_x, cam_focus_y, cam_tilt = (1.04, 540, 850, -3.0 if is_hovering else 2.0)
    elif 48.0 <= t < 55.0:
        broll_card = "ci_failing"
        broll_prog = (t - 48.0) / 0.8
        micro_tremor = True
        cam_zoom, cam_focus_y, cam_tilt = 0.98, 900, -3.5
    elif 55.0 <= t < 61.0:
        broll_card = "hotfix_siren"
        cam_zoom, cam_focus_x, cam_focus_y, cam_tilt = 1.16, 540, 860, 0.0
    elif 61.0 <= t < 69.5:
        broll_card = "loop_fix"
        broll_prog = (t - 61.0) / 0.7
        cam_zoom, cam_focus_x, cam_focus_y, cam_tilt = 0.96, 540, 910, 0.0
    elif t >= 69.5:
        broll_card = "outro_follow"
        bg_theme = "sunny_classroom"
        cam_zoom = 0.98 - 0.03 * min(1.0, (t - 69.5) / 6.0)
        cam_focus_x, cam_focus_y, cam_tilt = 510, 910, 0.0
        sparkles = True
        speedlines = False

    return (
        cam_zoom, cam_focus_x, cam_focus_y, cam_tilt,
        eye_twitch, micro_tremor, slump, glitch_mode,
        sunglasses_pushed_down, blank_stare, speedlines, sparkles,
        broll_card, broll_prog, bg_theme, typing_code, typing_prog, is_hovering,
    )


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


def _render_worker(worker_args):
    start_f, end_f, frames_dir, total_dur, fps = worker_args
    timing, script = load_data()
    rms_arr = timing.get("lip_sync_rms", [0.0] * int(total_dur * fps))
    hook_text = script.get("hook_overlay", {}).get("text", 'POV: "Vibe coding" a 1-line button fix in 2026')
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1920})
        page.goto(f"file:///{STAGE_HTML.replace(os.sep, '/')}")
        page.evaluate("async () => await window.ensureAssetsReady()")
        for fidx in range(start_f, end_f):
            t = fidx / fps
            rms = rms_arr[min(len(rms_arr) - 1, max(0, fidx))] if rms_arr else 0.0
            sc, cap_words, active_w = get_scene_and_caption(timing, script, t)
            cz, cfx, cfy, ctilt, twitch, tremor, slump, glitch, sg_down, blank, sl, spkls, bcard, bprog, bg_theme, tcode, tprog, thover = compute_camera_and_broll(sc, t)
            page.evaluate(
                "async (s) => await window.renderFrame(s)",
                {
                    "t": t,
                    "rms": rms,
                    "activeSpeaker": sc.get("speaker", "zero_two"),
                    "bgTheme": bg_theme,
                    "typingCode": tcode,
                    "typingProg": tprog,
                    "isHovering": thover,
                    "camZoom": cz,
                    "camFocusX": cfx,
                    "camFocusY": cfy,
                    "camTilt": ctilt,
                    "eyeTwitch": twitch,
                    "microTremor": tremor,
                    "slump": slump,
                    "glitchMode": glitch,
                    "sunglassesPushedDown": sg_down,
                    "blankStare": blank,
                    "speedlines": sl,
                    "sparkles": spkls,
                    "brollCard": bcard,
                    "brollProg": bprog,
                    "hookText": hook_text,
                    "captionWords": cap_words,
                    "activeWordIdx": active_w,
                },
            )
            page.screenshot(path=os.path.join(frames_dir, f"f_{fidx:05d}.jpg"), type="jpeg", quality=95)
        browser.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--qa-only", action="store_true")
    args = parser.parse_args()

    os.makedirs(RENDERS_DIR, exist_ok=True)
    timing, script = load_data()

    with open(STAGE_HTML, "w", encoding="utf-8") as f:
        f.write(HTML_TEMPLATE)

    total_dur = float(timing.get("total_duration", script.get("target_duration_sec", 75.0)))
    fps = int(timing.get("fps", script.get("fps", 60)))
    rms_arr = timing.get("lip_sync_rms", [0.0] * int(total_dur * fps))
    hook_text = script.get("hook_overlay", {}).get("text", 'POV: "Vibe coding" a 1-line button fix in 2026')
    master_wav = timing.get("master_wav", MASTER_WAV_FALLBACK)
    if not os.path.isabs(master_wav):
        master_wav = os.path.join(BASE_DIR, master_wav)
    n_frames = int(round(total_dur * fps))

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1920})
        page.goto(f"file:///{STAGE_HTML.replace(os.sep, '/')}")
        page.evaluate("async () => await window.ensureAssetsReady()")

        def render_at(t, fidx):
            rms = rms_arr[min(len(rms_arr) - 1, max(0, fidx))] if rms_arr else 0.0
            sc, cap_words, active_w = get_scene_and_caption(timing, script, t)
            cz, cfx, cfy, ctilt, twitch, tremor, slump, glitch, sg_down, blank, sl, spkls, bcard, bprog, bg_theme, tcode, tprog, thover = compute_camera_and_broll(sc, t)
            page.evaluate(
                "async (s) => await window.renderFrame(s)",
                {
                    "t": t,
                    "rms": rms,
                    "activeSpeaker": sc.get("speaker", "zero_two"),
                    "bgTheme": bg_theme,
                    "typingCode": tcode,
                    "typingProg": tprog,
                    "isHovering": thover,
                    "camZoom": cz,
                    "camFocusX": cfx,
                    "camFocusY": cfy,
                    "camTilt": ctilt,
                    "eyeTwitch": twitch,
                    "microTremor": tremor,
                    "slump": slump,
                    "glitchMode": glitch,
                    "sunglassesPushedDown": sg_down,
                    "blankStare": blank,
                    "speedlines": sl,
                    "sparkles": spkls,
                    "brollCard": bcard,
                    "brollProg": bprog,
                    "hookText": hook_text,
                    "captionWords": cap_words,
                    "activeWordIdx": active_w,
                },
            )

        # Always generate 12-frame QA sheet & cover
        qa_times = [round(total_dur * (i + 0.5) / 12.0, 2) for i in range(12)]
        tmp_frames = []
        for idx, qt in enumerate(qa_times):
            fidx = int(round(qt * fps))
            render_at(qt, fidx)
            fp = os.path.join(RENDERS_DIR, f"_qa_{idx:02d}.png")
            page.screenshot(path=fp)
            tmp_frames.append(fp)

        stitch_qa_sheet(tmp_frames, QA_PNG)
        for fp in tmp_frames:
            os.remove(fp)

        render_at(9.5, int(9.5 * fps))
        page.screenshot(path=COVER_PNG)

        if args.qa_only:
            browser.close()
            print(f"Pre-render QA saved: {QA_PNG}")
            print(f"Cover saved: {COVER_PNG}")
            return

        browser.close()

        frames_dir = os.path.join(RENDERS_DIR, "_frames")
        if os.path.exists(frames_dir):
            shutil.rmtree(frames_dir)
        os.makedirs(frames_dir, exist_ok=True)

        n_workers = 4
        chunk = (n_frames + n_workers - 1) // n_workers
        tasks = [
            (i * chunk, min(n_frames, (i + 1) * chunk), frames_dir, total_dur, fps)
            for i in range(n_workers)
            if i * chunk < n_frames
        ]
        with multiprocessing.Pool(processes=len(tasks)) as pool:
            pool.map(_render_worker, tasks)

        tmp_mp4 = os.path.join(RENDERS_DIR, "_tmp_out.mp4")
        ff_cmd = [
            "ffmpeg", "-y",
            "-framerate", str(fps),
            "-i", os.path.join(frames_dir, "f_%05d.jpg"),
            "-i", master_wav,
            "-c:v", "libx264", "-profile:v", "high", "-level", "4.1",
            "-pix_fmt", "yuv420p", "-g", "30", "-bf", "0", "-preset", "medium", "-crf", "16",
            "-c:a", "aac", "-b:a", "192k", "-ac", "2",
            "-movflags", "+faststart", "-shortest",
            tmp_mp4,
        ]
        with open(FFMPEG_LOG, "w", encoding="utf-8") as logf:
            ret = subprocess.call(ff_cmd, stdout=subprocess.DEVNULL, stderr=logf)
            if ret != 0:
                raise RuntimeError(f"FFmpeg failed ({ret}); see {FFMPEG_LOG}")

        # Atomic ffmpeg -v error decode check before replacing final MP4
        chk = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", tmp_mp4, "-f", "null", "-"],
            capture_output=True, text=True,
        )
        if chk.returncode != 0 or chk.stderr.strip():
            raise RuntimeError(f"MP4 decode verification failed: {chk.stderr[:500]}")
        os.replace(tmp_mp4, FINAL_MP4)

        shutil.rmtree(frames_dir, ignore_errors=True)
        print(f"Rendered & verified {n_frames} frames -> {FINAL_MP4}")
        print(f"QA sheet saved -> {QA_PNG}")


if __name__ == "__main__":
    main()
