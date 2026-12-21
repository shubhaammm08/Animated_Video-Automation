"""
Playwright SVG -> FFmpeg 1080x1920 @ 30fps Renderer for Project 29:
"The AI Code Review Bottleneck" (Vibe Coding vs. Reviewing 10,000 Lines)
- Dim "dev cave" lighting (dual monitor cyan glow + warm desk lamp + purple RGB backlight)
- 3 distinct 4-layer procedural characters from characters.js: vibe_coder, senior_dev, ai_agent
- Handheld smartphone micro-drift, jump cuts every 2-4s, tight close-ups (incl. 0:42 eye-twitch)
- On-screen hook (0:00-0:05): "POV: 'Vibe coding' a 1-line button fix in 2026"
- Screen-flash B-roll cards: GitHub PR (+12,490 / -3), 19 failing CI checks + "Merge anyway", red siren room (1:06-1:15)
- Bold synced captions in bottom safe zone (above Y=1660)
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
FINAL_MP4 = os.path.join(RENDERS_DIR, "ai-code-review-bottleneck-9x16.mp4")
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
    font-size: 58px;
    text-anchor: middle;
    paint-order: stroke fill;
    stroke: #000000;
    stroke-width: 14px;
    stroke-linejoin: round;
    letter-spacing: 0.5px;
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
</head>
<body>
<svg id="stage" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <radialGradient id="cyanGlow" cx="50%" cy="45%" r="55%">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#0B0F19" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="warmLamp" cx="85%" cy="28%" r="48%">
      <stop offset="0%" stop-color="#F59E0B" stop-opacity="0.26"/>
      <stop offset="100%" stop-color="#0B0F19" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="rgbPurple" cx="15%" cy="38%" r="50%">
      <stop offset="0%" stop-color="#9333EA" stop-opacity="0.30"/>
      <stop offset="100%" stop-color="#0B0F19" stop-opacity="0"/>
    </radialGradient>
    <filter id="cardShadow" x="-15%" y="-15%" width="130%" height="130%">
      <feDropShadow dx="0" dy="14" stdDeviation="14" flood-color="#000000" flood-opacity="0.65"/>
    </filter>
    <filter id="glowRed" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="0" stdDeviation="18" flood-color="#EF4444" flood-opacity="0.9"/>
    </filter>
  </defs>

  <!-- Dev Cave Background -->
  <g id="bgLayer">
    <rect width="1080" height="1920" fill="#0B0F19"/>
    <rect width="1080" height="1420" fill="url(#rgbPurple)"/>
    <rect width="1080" height="1420" fill="url(#warmLamp)"/>
    <rect width="1080" height="1420" fill="url(#cyanGlow)"/>
    <!-- Back wall acoustic panels / RGB strip -->
    <rect x="60" y="160" width="960" height="10" rx="5" fill="#9333EA" opacity="0.55"/>
    <rect x="60" y="160" width="960" height="4" rx="2" fill="#E879F9" opacity="0.8"/>
    <!-- Dual Monitor Silhouettes in Background -->
    <rect x="130" y="420" width="380" height="230" rx="12" fill="#0F172A" stroke="#1E293B" stroke-width="6"/>
    <rect x="148" y="438" width="344" height="194" rx="6" fill="#020617"/>
    <rect x="570" y="420" width="380" height="230" rx="12" fill="#0F172A" stroke="#1E293B" stroke-width="6"/>
    <rect x="588" y="438" width="344" height="194" rx="6" fill="#020617"/>
    <!-- Code lines on monitors -->
    <line x1="170" y1="470" x2="340" y2="470" stroke="#38BDF8" stroke-width="6" opacity="0.5"/>
    <line x1="170" y1="495" x2="410" y2="495" stroke="#22C55E" stroke-width="6" opacity="0.45"/>
    <line x1="170" y1="520" x2="290" y2="520" stroke="#A855F7" stroke-width="6" opacity="0.45"/>
    <line x1="610" y1="470" x2="860" y2="470" stroke="#38BDF8" stroke-width="6" opacity="0.5"/>
    <line x1="610" y1="495" x2="770" y2="495" stroke="#F59E0B" stroke-width="6" opacity="0.45"/>
    <line x1="610" y1="520" x2="820" y2="520" stroke="#EF4444" stroke-width="6" opacity="0.45"/>
    <!-- Warm desk lamp on right -->
    <path d="M980,260 L910,330 L1020,330 Z" fill="#F59E0B" opacity="0.22"/>
    <circle cx="965" cy="285" r="22" fill="#FBBF24" opacity="0.85"/>
  </g>

  <g id="camWorld">
    <g id="ambientLayer"></g>
    <g id="charLayer"></g>
    <g id="brollLayer"></g>
  </g>

  <!-- Siren red room overlay (1:06 - 1:15) -->
  <rect id="sirenOverlay" width="1080" height="1920" fill="#DC2626" opacity="0" pointer-events="none"/>
  <rect id="hitFlash" width="1080" height="1920" fill="#FFFFFF" opacity="0" pointer-events="none"/>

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

function drawAmbientParticles(parent, t) {
  const seeds = [[160, 560, 0.7], [340, 420, 1.0], [540, 660, 0.8], [760, 510, 1.2], [900, 640, 0.9]];
  seeds.forEach(([bx, by, spd], i) => {
    const px = bx + Math.sin(t * spd + i) * 16;
    const py = by - ((t * 14 * spd + i * 35) % 160);
    el("circle", {cx: px, cy: py, r: 3.5 + (i % 2), fill: i % 2 === 0 ? "#38BDF8" : "#A855F7", opacity: 0.28}, parent);
  });
}

function drawHookBanner(parent, text) {
  const g = el("g", {filter: "url(#cardShadow)"}, parent);
  el("rect", {x: 80, y: 140, width: 920, height: 120, rx: 22, fill: "#FFFFFF"}, g);
  el("rect", {x: 92, y: 150, width: 896, height: 100, rx: 16, fill: "#FACC15"}, g);
  const words = text.split(" ");
  const mid = Math.ceil(words.length / 2);
  const l1 = words.slice(0, mid).join(" ");
  const l2 = words.slice(mid).join(" ");
  const t1 = el("text", {x: 540, y: 194, class: "hook-text"}, g);
  t1.textContent = l1;
  const t2 = el("text", {x: 540, y: 236, class: "hook-text"}, g);
  t2.textContent = l2;
}

function drawGithubPRCard(parent, prog) {
  const s = Math.max(0.01, easeOutBack(Math.min(1.0, prog * 3.2)));
  const g = el("g", {transform: `translate(540, 420) scale(${s})`, filter: "url(#cardShadow)"}, parent);
  el("rect", {x: -430, y: -150, width: 860, height: 300, rx: 20, fill: "#0D1117", stroke: "#30363D", "stroke-width": 4}, g);
  // Header bar
  el("rect", {x: -430, y: -150, width: 860, height: 64, rx: 20, fill: "#161B22"}, g);
  el("rect", {x: -395, y: -132, width: 140, height: 34, rx: 17, fill: "#238636"}, g);
  const openTxt = el("text", {x: -325, y: -109, class: "ui-sans", "font-size": "20", "text-anchor": "middle", fill: "#FFFFFF"}, g);
  openTxt.textContent = "PR #404";
  const titleTxt = el("text", {x: -230, y: -108, class: "ui-sans", "font-size": "26", fill: "#F0F6FC"}, g);
  titleTxt.textContent = "fix: center submit button (1-line)";
  // Stats
  const fTxt = el("text", {x: 0, y: -18, class: "ui-bold", "font-size": "40", "text-anchor": "middle", fill: "#E6EDF3"}, g);
  fTxt.textContent = "Files changed: 84";
  const addTxt = el("text", {x: -165, y: 55, class: "ui-bold", "font-size": "38", "text-anchor": "middle", fill: "#3FB950"}, g);
  addTxt.textContent = "+12,490 additions";
  const delTxt = el("text", {x: 220, y: 55, class: "ui-bold", "font-size": "38", "text-anchor": "middle", fill: "#F85149"}, g);
  delTxt.textContent = "-3 deletions";
  // Diff blocks
  for (let i = 0; i < 9; i++) {
    el("rect", {x: -320 + i * 72, y: 92, width: 58, height: 22, rx: 4, fill: i < 8 ? "#238636" : "#DA3633"}, g);
  }
}

function drawCIFailingCard(parent, t, prog) {
  const s = Math.max(0.01, easeOutBack(Math.min(1.0, prog * 3.0)));
  const g = el("g", {transform: `translate(540, 425) scale(${s})`, filter: "url(#cardShadow)"}, parent);
  el("rect", {x: -430, y: -175, width: 860, height: 350, rx: 20, fill: "#0D1117", stroke: "#F85149", "stroke-width": 4}, g);
  el("circle", {cx: -365, cy: -112, r: 24, fill: "#F85149"}, g);
  const xMark = el("text", {x: -365, y: -102, class: "ui-sans", "font-size": "30", "text-anchor": "middle", fill: "#FFFFFF"}, g);
  xMark.textContent = "✕";
  const hTxt = el("text", {x: -320, y: -101, class: "ui-sans", "font-size": "34", fill: "#F85149"}, g);
  hTxt.textContent = "19 failing CI checks";
  const sub1 = el("text", {x: -385, y: -38, class: "ui-bold", "font-size": "25", fill: "#CBD5E1"}, g);
  sub1.textContent = "✕ unit-tests-core     FAILED (exit 1)";
  const sub2 = el("text", {x: -385, y: 6, class: "ui-bold", "font-size": "25", fill: "#CBD5E1"}, g);
  sub2.textContent = "✕ staging-deploy      ON FIRE";
  // Glowing Merge Anyway button
  const pulse = 0.75 + 0.25 * Math.sin(t * 14);
  el("rect", {x: -220, y: 55, width: 440, height: 82, rx: 14, fill: "#DC2626", opacity: pulse, filter: "url(#glowRed)"}, g);
  const btnTxt = el("text", {x: 0, y: 108, class: "ui-sans", "font-size": "34", "text-anchor": "middle", fill: "#FFFFFF"}, g);
  btnTxt.textContent = "⚠ MERGE ANYWAY";
}

function drawGreenDeletedTestsCard(parent, prog) {
  const s = Math.max(0.01, easeOutBack(Math.min(1.0, prog * 3.0)));
  const g = el("g", {transform: `translate(540, 390) scale(${s})`, filter: "url(#cardShadow)"}, parent);
  el("rect", {x: -410, y: -115, width: 820, height: 230, rx: 20, fill: "#0D1117", stroke: "#22C55E", "stroke-width": 4}, g);
  el("circle", {cx: -340, cy: -30, r: 26, fill: "#22C55E"}, g);
  const chk = el("text", {x: -340, y: -20, class: "ui-sans", "font-size": "30", "text-anchor": "middle", fill: "#FFFFFF"}, g);
  chk.textContent = "✓";
  const t1 = el("text", {x: -290, y: -18, class: "ui-sans", "font-size": "36", fill: "#4ADE80"}, g);
  t1.textContent = "All 0 checks passed!";
  const t2 = el("text", {x: 0, y: 56, class: "ui-bold", "font-size": "28", "text-anchor": "middle", fill: "#94A3B8"}, g);
  t2.textContent = "rm -rf tests/  ->  100% green pipeline";
}

function drawFinaleSirenCard(parent, t, isHotfix) {
  const g = el("g", {transform: "translate(540, 355)", filter: "url(#cardShadow)"}, parent);
  const flash = Math.sin(t * 20) > 0;
  // Rotating siren beacon
  el("circle", {cx: 0, cy: -145, r: 34, fill: flash ? "#EF4444" : "#7F1D1D", filter: "url(#glowRed)"}, g);
  el("rect", {x: -400, y: -85, width: 800, height: 185, rx: 18, fill: "#111827", stroke: flash ? "#EF4444" : "#F59E0B", "stroke-width": 5}, g);
  const topTxt = el("text", {x: 0, y: -20, class: "ui-sans", "font-size": "34", "text-anchor": "middle", fill: "#FACC15"}, g);
  topTxt.textContent = isHotfix ? "🚨 PRODUCTION DOWN 🚨" : "🕒 FRIDAY 4:55 PM";
  const botTxt = el("text", {x: 0, y: 48, class: "ui-bold", "font-size": "38", "text-anchor": "middle", fill: flash ? "#FCA5A5" : "#FFFFFF"}, g);
  botTxt.textContent = isHotfix ? "HOTFIX PR: +20,000 lines" : "LGTM. MERGE IT.";
}

function drawCaptions(parent, words, activeWordIdx) {
  if (!words || words.length === 0) return;
  // Split into max 2 lines so it stays bold & never clips horizontally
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

  // Safe zone: above Y=1660 (centered around Y=1515..1595)
  const startY = lines.length === 1 ? 1540 : 1505;
  lines.forEach((lineArr, li) => {
    const tEl = el("text", {x: 540, y: startY + li * 74, class: "cap-text"}, parent);
    lineArr.forEach((wObj, wi) => {
      const sp = el("tspan", {
        fill: wObj.isActive ? "#FACC15" : "#FFFFFF"
      }, tEl);
      sp.textContent = (wi > 0 ? " " : "") + wObj.text;
    });
  });
}

window.renderFrame = function(s) {
  const t = s.t || 0;
  const ambientLayer = document.getElementById("ambientLayer");
  const charLayer = document.getElementById("charLayer");
  const brollLayer = document.getElementById("brollLayer");
  const hudLayer = document.getElementById("hudLayer");
  const captionLayer = document.getElementById("captionLayer");
  const camWorld = document.getElementById("camWorld");
  const sirenOverlay = document.getElementById("sirenOverlay");
  const hitFlash = document.getElementById("hitFlash");

  ambientLayer.innerHTML = "";
  charLayer.innerHTML = "";
  brollLayer.innerHTML = "";
  hudLayer.innerHTML = "";
  captionLayer.innerHTML = "";

  drawAmbientParticles(ambientLayer, t);

  // Handheld smartphone micro-drift
  const driftX = Math.sin(t * 2.1) * 7 + Math.cos(t * 3.7) * 4;
  const driftY = Math.cos(t * 1.7) * 6 + Math.sin(t * 4.3) * 3;
  const driftRot = Math.sin(t * 1.4) * 0.45;

  // Jump cuts every 2-4s + tight close-ups for comedic beats
  let camZoom = s.camZoom || 1.08;
  let camFocusX = s.camFocusX || 540;
  let camFocusY = s.camFocusY || 920;

  // Red flashing siren room shake (1:06 - 1:15)
  let shakeX = 0, shakeY = 0;
  if (t >= 66.0) {
    const sirenPulse = Math.max(0, Math.sin(t * 12)) * 0.28;
    sirenOverlay.setAttribute("opacity", sirenPulse.toFixed(3));
    if (t >= 70.5) {
      shakeX = Math.sin(t * 48) * 10;
      shakeY = Math.cos(t * 42) * 8;
    }
  } else {
    sirenOverlay.setAttribute("opacity", "0");
  }

  // Screen-flash white hit on key comedic reveals (0:09, 0:36, 0:58, 1:12)
  let flashOp = 0;
  [9.0, 36.0, 58.0, 72.0].forEach(ft => {
    const dt = t - ft;
    if (dt >= 0 && dt < 0.16) flashOp = Math.max(flashOp, 0.45 * (1 - dt / 0.16));
  });
  hitFlash.setAttribute("opacity", flashOp.toFixed(3));

  const tx = 540 - camFocusX * camZoom + driftX + shakeX;
  const ty = 920 - camFocusY * camZoom + driftY + shakeY;
  camWorld.setAttribute("transform", `translate(${tx.toFixed(2)}, ${ty.toFixed(2)}) scale(${camZoom.toFixed(3)}) rotate(${driftRot.toFixed(2)} ${camFocusX} ${camFocusY})`);

  // Lip sync mouth state from RMS
  const rms = s.rms || 0;
  let mouthState = 0;
  if (rms > 0.14) mouthState = 2;
  else if (rms > 0.045) mouthState = 1;

  // Natural 100ms blink every ~3.2s
  const blinkCycle = t % 3.2;
  const blink = (blinkCycle > 3.08) ? 0.12 : 1.0;

  // Render active speaker character
  const spk = s.activeSpeaker || "vibe_coder";
  const charFn = window.CHAR_REGISTRY[spk] || window.CHAR_REGISTRY.vibe_coder;
  const headTilt = Math.sin(t * 5.2) * (mouthState > 0 ? 3.5 : 0.8);
  const charX = spk === "vibe_coder" ? 510 : (spk === "senior_dev" ? 570 : 540);
  const charY = 1040;
  const charScale = 2.05;

  const charNode = charFn(el, {
    x: charX,
    y: charY,
    scale: charScale,
    mouthState: mouthState,
    blink: blink,
    headTilt: headTilt,
    eyeTwitch: Boolean(s.eyeTwitch),
    t: t
  });
  charLayer.appendChild(charNode);

  // B-roll cards
  if (s.brollCard === "github_pr") {
    drawGithubPRCard(brollLayer, s.brollProg || 1.0);
  } else if (s.brollCard === "ci_failing") {
    drawCIFailingCard(brollLayer, t, s.brollProg || 1.0);
  } else if (s.brollCard === "green_deleted") {
    drawGreenDeletedTestsCard(brollLayer, s.brollProg || 1.0);
  } else if (s.brollCard === "friday_lgtm") {
    drawFinaleSirenCard(brollLayer, t, false);
  } else if (s.brollCard === "hotfix_siren") {
    drawFinaleSirenCard(brollLayer, t, true);
  }

  // On-screen hook (0:00 - 0:05)
  if (t <= 5.0 && s.hookText) {
    drawHookBanner(hudLayer, s.hookText);
  }

  // Captions in bottom safe zone (above Y=1660)
  drawCaptions(captionLayer, s.captionWords || [], s.activeWordIdx ?? -1);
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

    # Find active phrase / caption chunk using vo_start & vo_dur from timing.json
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
                # Map each chunk to its word slice in w_objs for exact timing
                w_cursor = 0
                chunk_spans = []
                for ch in chunks:
                    ch_words = ch.split()
                    n_w = len(ch_words)
                    if w_objs and w_cursor < len(w_objs):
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
                if w_objs:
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
    """Compute jump cuts every 2-4s, tight close-ups (incl. 0:42 eye-twitch), and B-roll cards."""
    role = active_sc.get("role", "")
    speaker = active_sc.get("speaker", "vibe_coder")
    sc_start = active_sc.get("scene_start", active_sc.get("start_sec", 0.0))
    sc_elapsed = max(0.0, t - sc_start)

    # Jump cut bucket every 2.5 seconds
    cut_idx = int(sc_elapsed / 2.5)
    zoom_cycle = [1.06, 1.28, 1.14, 1.36]
    cam_zoom = zoom_cycle[cut_idx % len(zoom_cycle)]
    cam_focus_x = 510 if speaker == "vibe_coder" else (570 if speaker == "senior_dev" else 540)
    cam_focus_y = 900 if (cut_idx % 2 == 0) else 800

    eye_twitch = False
    broll_card = ""
    broll_prog = 1.0

    # 0:09 - 0:15 GitHub PR B-roll
    if 9.0 <= t < 15.0:
        broll_card = "github_pr"
        broll_prog = (t - 9.0) / 1.0
        cam_zoom = 1.05
        cam_focus_y = 860

    # 0:27 - 0:38 AI Agent dead-center push-in every 2s
    elif speaker == "ai_agent" and role == "ai_agent_unhinged":
        step = int(sc_elapsed / 2.0)
        cam_zoom = min(1.48, 1.12 + step * 0.08)
        cam_focus_x = 540
        cam_focus_y = 770

    # 0:41 - 0:44.5 Senior Dev tight eye-twitch close-up!
    elif 41.0 <= t <= 44.5:
        eye_twitch = True
        cam_zoom = 1.62
        cam_focus_x = 560
        cam_focus_y = 775

    # 0:55 - 1:00 19 failing CI checks + "Merge anyway"
    elif 55.0 <= t < 60.0:
        broll_card = "ci_failing"
        broll_prog = (t - 55.0) / 1.0
        cam_zoom = 1.06
        cam_focus_y = 860

    # 1:00 - 1:06 AI Agent deleted all failing tests
    elif 60.5 <= t < 66.0:
        broll_card = "green_deleted"
        broll_prog = (t - 60.5) / 1.0
        cam_zoom = 1.18
        cam_focus_y = 820

    # 1:06 - 1:15 Friday 4:55 PM LGTM -> Red siren + 20k hotfix PR
    elif 66.0 <= t < 70.5:
        broll_card = "friday_lgtm"
        cam_zoom = 1.12
        cam_focus_y = 840
    elif t >= 70.5:
        broll_card = "hotfix_siren"
        cam_zoom = 1.24
        cam_focus_y = 800

    return cam_zoom, cam_focus_x, cam_focus_y, eye_twitch, broll_card, broll_prog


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
    hook_text = script.get("hook_overlay", {}).get("text", "POV: 'Vibe coding' a 1-line button fix in 2026")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1920})
        page.goto(f"file:///{STAGE_HTML.replace(os.sep, '/')}")
        for fidx in range(start_f, end_f):
            t = fidx / fps
            rms = rms_arr[min(len(rms_arr) - 1, max(0, fidx))] if rms_arr else 0.0
            sc, cap_words, active_w = get_scene_and_caption(timing, script, t)
            cz, cfx, cfy, twitch, bcard, bprog = compute_camera_and_broll(sc, t)
            page.evaluate(
                "(s) => window.renderFrame(s)",
                {
                    "t": t,
                    "rms": rms,
                    "activeSpeaker": sc.get("speaker", "vibe_coder"),
                    "camZoom": cz,
                    "camFocusX": cfx,
                    "camFocusY": cfy,
                    "eyeTwitch": twitch,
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
    fps = int(timing.get("fps", script.get("fps", 30)))
    rms_arr = timing.get("lip_sync_rms", [0.0] * int(total_dur * fps))
    hook_text = script.get("hook_overlay", {}).get("text", "POV: 'Vibe coding' a 1-line button fix in 2026")
    master_wav = timing.get("master_wav", MASTER_WAV_FALLBACK)
    if not os.path.isabs(master_wav):
        master_wav = os.path.join(BASE_DIR, master_wav)
    n_frames = int(round(total_dur * fps))

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1920})
        page.goto(f"file:///{STAGE_HTML.replace(os.sep, '/')}")

        def render_at(t, fidx):
            rms = rms_arr[min(len(rms_arr) - 1, max(0, fidx))] if rms_arr else 0.0
            sc, cap_words, active_w = get_scene_and_caption(timing, script, t)
            cz, cfx, cfy, twitch, bcard, bprog = compute_camera_and_broll(sc, t)
            page.evaluate(
                "(s) => window.renderFrame(s)",
                {
                    "t": t,
                    "rms": rms,
                    "activeSpeaker": sc.get("speaker", "vibe_coder"),
                    "camZoom": cz,
                    "camFocusX": cfx,
                    "camFocusY": cfy,
                    "eyeTwitch": twitch,
                    "brollCard": bcard,
                    "brollProg": bprog,
                    "hookText": hook_text,
                    "captionWords": cap_words,
                    "activeWordIdx": active_w,
                },
            )

        if args.qa_only:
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
            browser.close()
            print(f"Pre-render QA saved: {QA_PNG}")
            print(f"Cover saved: {COVER_PNG}")
            return

        browser.close()

        frames_dir = os.path.join(RENDERS_DIR, "_frames")
        if os.path.exists(frames_dir):
            shutil.rmtree(frames_dir)
        os.makedirs(frames_dir, exist_ok=True)

        n_workers = min(6, os.cpu_count() or 4)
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
            "-pix_fmt", "yuv420p", "-g", "15", "-bf", "0", "-preset", "medium", "-crf", "16",
            "-c:a", "aac", "-b:a", "192k", "-ac", "2",
            "-movflags", "+faststart", "-shortest",
            tmp_mp4,
        ]
        with open(FFMPEG_LOG, "w", encoding="utf-8") as logf:
            ret = subprocess.call(ff_cmd, stdout=subprocess.DEVNULL, stderr=logf)
            if ret != 0:
                raise RuntimeError(f"FFmpeg failed ({ret}); see {FFMPEG_LOG}")

        # Verify zero decode errors before replacing final MP4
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
