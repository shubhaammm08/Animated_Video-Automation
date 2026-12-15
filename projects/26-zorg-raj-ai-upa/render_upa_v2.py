"""
Mid-Century UPA / Pink Panther Flat Minimalism Renderer for Project 26 (Zorg-7 & Raj):
- Concept 3 from educational-character-bible:
  * 4-color retro paper-cutout palette (Warm Cream, Olive Green, Mustard Yellow, Charcoal)
  * Zorg-7: Mint-green alien, antennae poking through brown fedora, giant fake handlebar
    mustache, oversized trench coat, rigid triangle body, wooden clipboard
  * Raj: Tan skin, sharp geometric pompadour, leather jacket, steaming takeaway coffee cup,
    smug half-closed eyes
- Strict active-speaker lip-sync (speaker-lip-sync-director) + lossless PNG pipe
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
    font-family: 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 900;
    font-size: 62px;
    text-anchor: middle;
    paint-order: stroke fill;
    stroke: #1E2022;
    stroke-width: 14px;
    stroke-linejoin: round;
    letter-spacing: 1px;
  }
  .upa-title {
    font-family: 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 900;
    font-size: 36px;
    text-anchor: middle;
    fill: #1E2022;
  }
  .upa-body {
    font-family: 'Poppins', 'Segoe UI', Arial, sans-serif;
    font-weight: 800;
    font-size: 34px;
    text-anchor: middle;
    fill: #F4EDE0;
  }
  .cover-title {
    font-family: 'Poppins', 'Segoe UI', Arial, sans-serif;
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
  <defs>
    <filter id="paperShadow" x="-15%" y="-15%" width="130%" height="130%">
      <feDropShadow dx="10" dy="12" stdDeviation="0" flood-color="#1E2022" flood-opacity="0.18"/>
    </filter>
  </defs>

  <!-- Mid-Century UPA Paper Cutout Background -->
  <g id="bgLayer">
    <rect width="1080" height="1920" fill="#F4EDE0"/>
    <!-- Minimal Geometric Mid-Century Shapes -->
    <rect x="-40" y="210" width="520" height="1220" fill="#EAE0CC"/>
    <circle cx="820" cy="480" r="240" fill="#E0A526" opacity="0.24"/>
    <rect x="0" y="1380" width="1080" height="540" fill="#4E6E44" opacity="0.16"/>
    <rect x="0" y="1480" width="1080" height="440" fill="#1E2022"/>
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

function drawZorg(opts) {
  // Mint-green alien, brown fedora with 2 antennae poking through, fake mustache, trench coat, clipboard
  const g = el("g", {transform: `translate(${opts.x},${opts.y}) scale(${opts.scale})`});
  // Rigid Triangle Trench Coat
  el("polygon", {points: "-125,270 -55,-20 55,-20 125,270", fill: "#C4A77D"}, g);
  // Coat Lapels & Buttons
  el("polygon", {points: "-55,-20 0,68 55,-20 35,-20 0,32 -35,-20", fill: "#A3855C"}, g);
  el("circle", {cx: 0, cy: 105, r: 7, fill: "#4E6E44"}, g);
  el("circle", {cx: 0, cy: 155, r: 7, fill: "#4E6E44"}, g);

  // Wooden Clipboard on Left Hand
  const clipRot = opts.writing ? Math.sin((opts.t || 0) * 14) * 6 : 0;
  const clipG = el("g", {transform: `translate(96, 85) rotate(${clipRot})`}, g);
  el("rect", {x: -36, y: -55, width: 72, height: 96, rx: 6, fill: "#8D5B34"}, clipG);
  el("rect", {x: -28, y: -42, width: 56, height: 74, fill: "#F4EDE0"}, clipG);
  el("rect", {x: -14, y: -62, width: 28, height: 14, rx: 3, fill: "#1E2022"}, clipG);
  el("line", {x1: -18, y1: -22, x2: 18, y2: -22, stroke: "#4E6E44", "stroke-width": 4}, clipG);
  el("line", {x1: -18, y1: -4, x2: 12, y2: -4, stroke: "#1E2022", "stroke-width": 4}, clipG);

  // Mint-Green Alien Head (angular geometric)
  el("rect", {x: -22, y: -68, width: 44, height: 54, fill: "#74C69D"}, g);
  el("polygon", {points: "-54,-180 54,-180 42,-66 -42,-66", fill: "#74C69D"}, g);
  // Subtle Flat Paper Shadow on Right Half
  el("polygon", {points: "0,-180 54,-180 42,-66 0,-66", fill: "#1E2022", opacity: 0.14}, g);

  // Eyes (wide literal alien eyes)
  const b = opts.blink;
  el("ellipse", {cx: -22, cy: -136, rx: 14, ry: 14 * b, fill: "#F4EDE0"}, g);
  el("ellipse", {cx: 22, cy: -136, rx: 14, ry: 14 * b, fill: "#F4EDE0"}, g);
  el("circle", {cx: -20, cy: -136, r: 6 * b, fill: "#1E2022"}, g);
  el("circle", {cx: 20, cy: -136, r: 6 * b, fill: "#1E2022"}, g);

  // Giant Fake Handlebar Mustache
  el("path", {d: "M0,-104 Q-26,-116 -44,-92 Q-24,-84 0,-96 Q24,-84 44,-92 Q26,-116 0,-104 Z", fill: "#2B2118"}, g);

  // Mouth (below mustache)
  const mh = 3 + opts.mouthOpen * 16;
  el("ellipse", {cx: 0, cy: -80, rx: 14, ry: mh * 0.6, fill: "#1E2022"}, g);

  // 2 Antennae poking straight through Brown Detective Fedora!
  el("line", {x1: -22, y1: -225, x2: -32, y2: -285, stroke: "#74C69D", "stroke-width": 7, "stroke-linecap": "round"}, g);
  el("circle", {cx: -32, cy: -288, r: 10, fill: "#E0A526"}, g);
  el("line", {x1: 22, y1: -225, x2: 32, y2: -285, stroke: "#74C69D", "stroke-width": 7, "stroke-linecap": "round"}, g);
  el("circle", {cx: 32, cy: -288, r: 10, fill: "#E0A526"}, g);

  // Brown Detective Fedora
  el("polygon", {points: "-48,-178 -34,-236 34,-236 48,-178", fill: "#6B4423"}, g);
  el("rect", {x: -74, y: -182, width: 148, height: 14, rx: 6, fill: "#523218"}, g);
  el("rect", {x: -46, y: -194, width: 92, height: 12, fill: "#E0A526"}, g);

  return g;
}

function drawRaj(opts) {
  // Tan-skinned guy, sharp geometric pompadour, charcoal leather jacket over mustard tee, steaming coffee cup, smug eyes
  const g = el("g", {transform: `translate(${opts.x},${opts.y}) scale(${opts.scale})`});
  // Charcoal Leather Jacket + Mustard Graphic Tee
  el("polygon", {points: "-115,270 -88,-18 88,-18 115,270", fill: "#1E2022"}, g);
  el("polygon", {points: "-38,-18 38,-18 26,270 -26,270", fill: "#E0A526"}, g);
  // Graphic Tee Geometric Circle
  el("circle", {cx: 0, cy: 95, r: 22, fill: "#4E6E44"}, g);

  // Steaming Takeaway Coffee Cup in Left Hand
  const cupG = el("g", {transform: `translate(-105, 85) rotate(${opts.gestAngle || 0})`}, g);
  el("polygon", {points: "-24,-34 24,-34 18,36 -18,36", fill: "#F4EDE0"}, cupG);
  el("rect", {x: -22, y: -12, width: 44, height: 22, fill: "#4E6E44"}, cupG);
  el("rect", {x: -27, y: -42, width: 54, height: 10, rx: 4, fill: "#1E2022"}, cupG);
  const stY = Math.sin((opts.t || 0) * 3) * 6;
  el("path", {d: `M-8,-52 Q-14,-72 -6,-88 M8,-52 Q14,-72 6,-88`, fill: "none", stroke: "#4E6E44", "stroke-width": 4, "stroke-opacity": 0.45, transform: `translate(0,${stY})`}, cupG);

  // Tan Neck + Angular Face
  el("rect", {x: -22, y: -66, width: 44, height: 52, fill: "#C88A5E"}, g);
  el("polygon", {points: "-52,-182 52,-182 44,-64 -44,-64", fill: "#C88A5E"}, g);
  el("polygon", {points: "0,-182 52,-182 44,-64 0,-64", fill: "#1E2022", opacity: 0.14}, g);

  // Sharp Geometric Pompadour Hair
  el("polygon", {points: "-56,-172 -62,-248 48,-262 64,-186 48,-168 -48,-168", fill: "#1E2022"}, g);

  // Smug Half-Closed Eyes
  const b = opts.blink;
  el("rect", {x: -36, y: -140, width: 26, height: 12 * b, rx: 4, fill: "#F4EDE0"}, g);
  el("rect", {x: 10, y: -140, width: 26, height: 12 * b, rx: 4, fill: "#F4EDE0"}, g);
  el("circle", {cx: -23, cy: -134, r: 5 * b, fill: "#1E2022"}, g);
  el("circle", {cx: 23, cy: -134, r: 5 * b, fill: "#1E2022"}, g);
  // Half-closed smug eyelids
  el("rect", {x: -38, y: -145, width: 30, height: 9, fill: "#C88A5E"}, g);
  el("rect", {x: 8, y: -145, width: 30, height: 9, fill: "#C88A5E"}, g);

  // Smug Smirk or Active Mouth
  const mh = 3 + opts.mouthOpen * 16;
  if (opts.mouthOpen < 0.05) {
    el("path", {d: "M-16,-92 Q4,-84 22,-98", fill: "none", stroke: "#1E2022", "stroke-width": 4.5, "stroke-linecap": "round"}, g);
  } else {
    el("ellipse", {cx: 0, cy: -92, rx: 15, ry: mh * 0.6, fill: "#1E2022"}, g);
  }
  return g;
}

function drawUPABoard(parent, topLabel, mainTxt, accentCol) {
  const g = el("g", {}, parent);
  el("rect", {x: 140, y: 245, width: 800, height: 320, rx: 14, fill: "#E0A526"}, g);
  el("rect", {x: 162, y: 267, width: 756, height: 276, rx: 10, fill: "#1E2022"}, g);
  el("rect", {x: 220, y: 220, width: 640, height: 54, rx: 10, fill: accentCol}, g);
  const tt = el("text", {x: 540, y: 259, class: "upa-title"}, g);
  tt.textContent = topLabel;
  const mt = el("text", {x: 540, y: 420, class: "upa-body", style: "font-size:44px;"}, g);
  mt.textContent = mainTxt;
}

window.renderFrame = function(state) {
  const t = state.t;
  const revT = state.reveal_t;
  const dtRev = t - revT;

  const diagLayer = document.getElementById("diagramLayer");
  const charLayer = document.getElementById("charLayer");
  const vfxLayer = document.getElementById("vfxLayer");
  const capLayer = document.getElementById("captionLayer");
  const camWorld = document.getElementById("camWorld");
  const hitFlash = document.getElementById("hitFlash");

  diagLayer.innerHTML = "";
  charLayer.innerHTML = "";
  vfxLayer.innerHTML = "";
  capLayer.innerHTML = "";

  const bMod = t % 3.0;
  const blink = (bMod > 2.86) ? Math.max(0.10, Math.abs(bMod - 2.93) / 0.07) : 1.0;

  // Strict Active-Speaker Lip-Sync Gating (speaker-lip-sync-director)
  const zorgMouth = (state.activeSpeaker === "zorg") ? state.rms : 0.0;
  const rajMouth = (state.activeSpeaker === "raj") ? state.rms : 0.0;
  const breath = Math.sin(t * 2.4) * 2.5;

  let camScale = 1.0, camX = 0, camY = 0, camRot = 0;

  if (state.isCover) {
    drawUPABoard(diagLayer, "HOW AI WORKS?!", "TINY ENGINEERS? ☕", "#74C69D");
    charLayer.appendChild(drawZorg({x: 300, y: 1080, scale: 1.15, mouthOpen: 0.0, blink: 1.0, writing: false, t: 1}));
    charLayer.appendChild(drawRaj({x: 780, y: 1080, scale: 1.15, mouthOpen: 0.0, blink: 1.0, gestAngle: -10, t: 1}));
    const t1 = el("text", {x: 540, y: 160, class: "cover-title", fill: "#E0A526"}, capLayer);
    t1.textContent = "ALIEN VS RAJ!";
  } else if (state.sceneRole === "hook") {
    camScale = 1.04 + 0.05 * Math.min(1, t / 3.0);
    drawUPABoard(diagLayer, "EARTH REPORT #404", "HOW DOES AI WORK?", "#74C69D");
    charLayer.appendChild(drawZorg({x: 295, y: 1090 + breath, scale: 1.08, mouthOpen: zorgMouth, blink, writing: true, t}));
    charLayer.appendChild(drawRaj({x: 785, y: 1090 - breath, scale: 1.08, mouthOpen: rajMouth, blink, gestAngle: 0, t}));
  } else if (state.sceneRole === "raj_bluff") {
    camScale = 1.08;
    camRot = -1.2;
    drawUPABoard(diagLayer, "RAJ'S THEORY:", "1000 TINY ENGINEERS!", "#E0A526");
    charLayer.appendChild(drawZorg({x: 280, y: 1100 + breath, scale: 1.0, mouthOpen: zorgMouth, blink, writing: false, t}));
    charLayer.appendChild(drawRaj({x: 760, y: 1075 - breath, scale: 1.14, mouthOpen: rajMouth, blink, gestAngle: -18, t}));
  } else if (state.sceneRole === "zorg_literal") {
    camScale = 1.08;
    camRot = 1.2;
    drawUPABoard(diagLayer, "ALIEN SCANNER:", "[TOKENS] + [MATH]", "#74C69D");
    charLayer.appendChild(drawZorg({x: 320, y: 1075 + breath, scale: 1.14, mouthOpen: zorgMouth, blink, writing: true, t}));
    charLayer.appendChild(drawRaj({x: 790, y: 1100 - breath, scale: 1.0, mouthOpen: rajMouth, blink, gestAngle: 5, t}));
  } else if (state.sceneRole === "raj_confident") {
    camScale = 1.05;
    drawUPABoard(diagLayer, "NEXT-WORD PROBABILITY", "blue (78%) | clear (14%)", "#E0A526");
    charLayer.appendChild(drawZorg({x: 295, y: 1090 + breath, scale: 1.04, mouthOpen: zorgMouth, blink, writing: false, t}));
    charLayer.appendChild(drawRaj({x: 775, y: 1080 - breath, scale: 1.12, mouthOpen: rajMouth, blink, gestAngle: -15, t}));
  } else if (state.sceneRole === "climax_reveal") {
    const p = Math.min(1, Math.max(0, dtRev / 2.5));
    camScale = 1.12 - 0.08 * p;
    drawUPABoard(diagLayer, "THE TRUTH:", "NO BRAIN — JUST PATTERNS!", "#74C69D");
    charLayer.appendChild(drawZorg({x: 295, y: 1090 + breath, scale: 1.08, mouthOpen: zorgMouth, blink, writing: true, t}));
    charLayer.appendChild(drawRaj({x: 785, y: 1090 - breath, scale: 1.08, mouthOpen: rajMouth, blink, gestAngle: 0, t}));
  } else {
    camScale = 1.0;
    drawUPABoard(diagLayer, "EARTH LOGBOOK:", "CONFIDENCE: 100%!", "#E0A526");
    charLayer.appendChild(drawZorg({x: 295, y: 1090 + breath, scale: 1.10, mouthOpen: zorgMouth, blink, writing: true, t}));
    charLayer.appendChild(drawRaj({x: 785, y: 1090 - breath, scale: 1.06, mouthOpen: rajMouth, blink, gestAngle: -8, t}));
  }

  if (!state.isCover && dtRev >= 0 && dtRev < 0.70) {
    hitFlash.setAttribute("opacity", dtRev < 0.075 ? "0.58" : "0");
    const amp = 24 * Math.exp(-8.0 * dtRev);
    camX += amp * Math.sin(42 * dtRev);
    camY += amp * Math.cos(53 * dtRev) * 0.7;
  } else {
    hitFlash.setAttribute("opacity", "0");
  }

  camWorld.setAttribute("transform", `translate(540, 960) rotate(${camRot}) scale(${camScale}) translate(${-540 + camX}, ${-960 + camY})`);

  if (!state.isCover && state.captionWords && state.captionWords.length > 0) {
    const chunkAge = Math.max(0, t - state.chunkStart);
    const popScale = chunkAge < 0.12 ? (0.85 + 0.22 * Math.sin((chunkAge / 0.12) * Math.PI * 0.7)) : 1.0;
    const cg = el("g", {transform: `translate(540, 1650) scale(${popScale}) translate(-540, -1650)`}, capLayer);
    const txt = el("text", {x: 540, y: 1650, class: "cap-text"}, cg);
    state.captionWords.forEach((w, idx) => {
      const sp = el("tspan", {fill: w.is_power ? "#E0A526" : "#F4EDE0"}, txt);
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
                round(scenes[0]["scene_start"] + 1.0, 2),
                round(scenes[0]["scene_end"] - 0.8, 2),
                round(scenes[1]["scene_start"] + 1.2, 2),
                round(scenes[1]["scene_end"] - 0.8, 2),
                round(scenes[2]["scene_start"] + 1.2, 2),
                round(scenes[2]["scene_end"] - 0.8, 2),
                round(scenes[3]["scene_start"] + 1.2, 2),
                round(scenes[3]["scene_end"] - 0.8, 2),
                round(reveal_t + 0.02, 2),
                round(scenes[4]["scene_end"] - 0.8, 2),
                round(scenes[5]["scene_start"] + 1.2, 2),
                round(scenes[5]["scene_end"] - 1.0, 2),
            ]
            tmp_frames = []
            for idx, qt in enumerate(qa_times):
                fidx = min(len(rms_arr) - 1, max(0, int(round(qt * fps))))
                sc, chunk, c_start = get_chunk_for_time(scenes, qt)
                page.evaluate(
                    "(s) => window.renderFrame(s)",
                    {
                        "t": qt, "reveal_t": reveal_t, "rms": rms_arr[fidx],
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
                        "t": t, "reveal_t": reveal_t, "rms": rms,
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
